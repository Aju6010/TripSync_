"""Transactional Outbox, CDC relay, Kafka producer adapter, and live SSE/async event bus."""
from __future__ import annotations

import asyncio
import json
import os
import threading
import uuid
from collections import Counter, deque
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from .models import OutboxEvent, utcnow
from .nosql import NoSQLStore, nosql_store


class EventStreamer:
    """Publishes transactional outbox CDC events to Kafka (if configured) and local SSE subscribers."""

    def __init__(self, kafka_servers: str | None = None, store: NoSQLStore | None = None) -> None:
        self._kafka_servers = (kafka_servers if kafka_servers is not None else os.getenv("KAFKA_BOOTSTRAP_SERVERS", "")).strip()
        self._producer = None
        self._kafka_checked = False
        self._store = store or nosql_store
        self._lock = threading.RLock()
        self._subscribers: set[tuple[asyncio.AbstractEventLoop, asyncio.Queue]] = set()
        self._recent_memory: deque[dict[str, Any]] = deque(maxlen=100)
        self._topic_counts: Counter[str] = Counter()
        self.published_count = 0

    def _get_kafka_producer(self):
        if self._kafka_checked:
            return self._producer
        self._kafka_checked = True
        if not self._kafka_servers:
            return None
        try:
            from confluent_kafka import Producer  # type: ignore

            producer = Producer({"bootstrap.servers": self._kafka_servers, "socket.timeout.ms": 500, "message.timeout.ms": 1000})
            self._producer = producer
        except Exception:
            self._producer = None
        return self._producer

    @property
    def backend_name(self) -> str:
        return "kafka+outbox-cdc" if self._get_kafka_producer() is not None else "in-process-outbox-cdc"

    def emit_in_tx(
        self,
        db: Session,
        *,
        topic: str,
        event_type: str,
        aggregate_type: str,
        aggregate_id: str | int,
        actor_id: int | None = None,
        payload: dict[str, Any] | None = None,
    ) -> OutboxEvent:
        """Record an outbox event inside the active SQL transaction."""
        row = OutboxEvent(
            event_id=f"evt_{uuid.uuid4().hex[:16]}",
            topic=topic,
            event_type=event_type,
            aggregate_type=aggregate_type,
            aggregate_id=str(aggregate_id),
            actor_id=actor_id,
            schema_version="1.0",
            payload=payload or {},
            status="pending",
        )
        db.add(row)
        return row

    def flush_outbox(self, db: Session, limit: int = 50) -> list[dict[str, Any]]:
        """Relay pending outbox rows to Kafka / live subscribers and mark them published."""
        pending = (
            db.query(OutboxEvent)
            .filter(OutboxEvent.status == "pending")
            .order_by(OutboxEvent.id.asc())
            .limit(limit)
            .all()
        )
        if not pending:
            return []

        producer = self._get_kafka_producer()
        dispatched: list[dict[str, Any]] = []
        now = utcnow()
        for row in pending:
            envelope = {
                "event_id": row.event_id,
                "topic": row.topic,
                "event_type": row.event_type,
                "aggregate_type": row.aggregate_type,
                "aggregate_id": row.aggregate_id,
                "actor_id": row.actor_id,
                "schema_version": row.schema_version,
                "occurred_at": (row.created_at or now).isoformat(),
                "published_at": now.isoformat(),
                "payload": row.payload or {},
                "transport": "kafka" if producer is not None else "local-cdc-bus",
            }
            if producer is not None:
                try:
                    producer.produce(row.topic, key=row.aggregate_id.encode("utf-8"), value=json.dumps(envelope, default=str).encode("utf-8"))
                    producer.poll(0)
                except Exception:
                    envelope["transport"] = "local-cdc-bus"
            row.status = "published"
            row.published_at = now
            self._store.insert_one("cdc_archive", envelope)
            with self._lock:
                self._recent_memory.appendleft(envelope)
                self._topic_counts[row.topic] += 1
                self.published_count += 1
            self._fanout(envelope)
            dispatched.append(envelope)

        if producer is not None:
            try:
                producer.flush(0.5)
            except Exception:
                pass
        db.commit()
        return dispatched

    def emit_and_flush(
        self,
        db: Session,
        *,
        topic: str,
        event_type: str,
        aggregate_type: str,
        aggregate_id: str | int,
        actor_id: int | None = None,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        self.emit_in_tx(
            db,
            topic=topic,
            event_type=event_type,
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            actor_id=actor_id,
            payload=payload,
        )
        db.commit()
        events = self.flush_outbox(db)
        return events[-1] if events else None

    def _fanout(self, envelope: dict[str, Any]) -> None:
        with self._lock:
            subs = list(self._subscribers)
        for loop, queue in subs:
            try:
                loop.call_soon_threadsafe(self._safe_put, queue, envelope)
            except Exception:
                pass

    @staticmethod
    def _safe_put(queue: asyncio.Queue, item: dict[str, Any]) -> None:
        if queue.full():
            try:
                queue.get_nowait()
            except asyncio.QueueEmpty:
                pass
        try:
            queue.put_nowait(item)
        except asyncio.QueueFull:
            pass

    def subscribe(self) -> tuple[asyncio.AbstractEventLoop, asyncio.Queue]:
        loop = asyncio.get_running_loop()
        queue: asyncio.Queue = asyncio.Queue(maxsize=100)
        entry = (loop, queue)
        with self._lock:
            self._subscribers.add(entry)
        return entry

    def unsubscribe(self, entry: tuple[asyncio.AbstractEventLoop, asyncio.Queue]) -> None:
        with self._lock:
            self._subscribers.discard(entry)

    def recent(self, db: Session | None = None, limit: int = 30) -> list[dict[str, Any]]:
        if db is not None:
            rows = db.query(OutboxEvent).order_by(OutboxEvent.id.desc()).limit(limit).all()
            if rows:
                return [
                    {
                        "event_id": r.event_id,
                        "topic": r.topic,
                        "event_type": r.event_type,
                        "aggregate_type": r.aggregate_type,
                        "aggregate_id": r.aggregate_id,
                        "actor_id": r.actor_id,
                        "schema_version": r.schema_version,
                        "status": r.status,
                        "payload": r.payload or {},
                        "occurred_at": r.created_at.isoformat() if r.created_at else datetime.now(timezone.utc).isoformat(),
                        "published_at": r.published_at.isoformat() if r.published_at else None,
                    }
                    for r in rows
                ]
        with self._lock:
            return list(self._recent_memory)[:limit]

    def stats(self, db: Session | None = None) -> dict[str, Any]:
        pending = 0
        published = self.published_count
        if db is not None:
            pending = db.query(OutboxEvent).filter(OutboxEvent.status == "pending").count()
            published_db = db.query(OutboxEvent).filter(OutboxEvent.status == "published").count()
            published = max(published, published_db)
        with self._lock:
            return {
                "backend": self.backend_name,
                "kafka_configured": bool(self._kafka_servers),
                "published_total": published,
                "pending_outbox": pending,
                "active_subscribers": len(self._subscribers),
                "topics": dict(self._topic_counts),
            }


event_streamer = EventStreamer()
