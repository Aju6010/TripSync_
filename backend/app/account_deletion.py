"""Remove sign-in and personal data while preserving other travellers' shared records."""
from datetime import timedelta
import logging
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from .auth_db import AuthUser
from .document_storage import DocumentStorage
from .models import (
    DELETED_ROLE, AccountCleanup, Activity, AuthToken, Conversation, Document, GroupChatMessage,
    GroupMember, ItineraryItem, Notification, OutboxEvent, Partner, Poll, PushDevice,
    Reminder, Report, Review, Settlement, TravelGroup, Trip, TripMember, User,
    UserSession, participating, utcnow,
)
from .nosql import NoSQLStore

log = logging.getLogger(__name__)
DELETED_NAME = "Deleted traveller"
TOMBSTONE_DOMAIN = "@deleted.tripsync.invalid"


def _transfer_owned_plans(db: Session, user_id: int) -> None:
    active_user = User.role.notin_(("suspended", DELETED_ROLE))
    groups = db.query(TravelGroup).filter_by(owner_id=user_id).order_by(TravelGroup.id).with_for_update().all()
    for group in groups:
        candidates = (
            db.query(GroupMember).join(User, User.id == GroupMember.user_id)
            .filter(GroupMember.group_id == group.id, GroupMember.status == "active",
                    GroupMember.user_id != user_id, active_user)
            .order_by((GroupMember.role == "admin").desc(), GroupMember.id)
        )
        successor = candidates.first()
        if successor:
            group.owner_id = successor.user_id
            successor.role = "admin"
        else:
            db.delete(group)

    trips = db.query(Trip).filter_by(owner_id=user_id).order_by(Trip.id).with_for_update().all()
    for trip in trips:
        candidates = (
            db.query(TripMember).join(User, User.id == TripMember.user_id)
            .filter(TripMember.trip_id == trip.id, TripMember.user_id != user_id, active_user)
            .order_by((TripMember.interest == "interested").desc(), TripMember.id)
        )
        successor = next((member for member in candidates if participating(trip, member)), None)
        if successor:
            trip.owner_id = successor.user_id
            successor.role = "organizer"
            successor.interest = "organizer"
        else:
            db.delete(trip)
    db.flush()


def stage_account_deletion(db: Session, user: User, *, preserve_demo_address: bool = False) -> int:
    """Atomically disable the profile and stage cleanup in the other stores."""
    user_id, email = user.id, user.email
    if user.role == "admin":
        admin_ids = [
            uid for (uid,) in db.query(User.id).filter_by(role="admin").order_by(User.id).with_for_update()
        ]
        if user_id not in admin_ids or len(admin_ids) == 1:
            raise HTTPException(409, "Assign another administrator before deleting this account.")
    claimed = db.query(User).filter_by(id=user_id, email=email, role=user.role).update({
        "name": DELETED_NAME, "role": DELETED_ROLE, "email_verified": False, "preferences": {},
        "email": email if preserve_demo_address else f"{uuid4().hex}{TOMBSTONE_DOMAIN}",
        "legacy_password_hash": "",
    })
    if not claimed:
        raise HTTPException(409, "The account changed. Refresh Settings before trying again.")

    storage_keys = [
        key for (key,) in db.query(Document.storage_key).filter(
            Document.owner_id == user_id, Document.storage_key.isnot(None),
        )
    ]
    # The identity row remains only as an anonymous reference for shared finances and plans.
    db.add(AccountCleanup(user_id=user_id, email=email, storage_keys=storage_keys))
    _transfer_owned_plans(db, user_id)

    trip_ids = db.query(TripMember.trip_id).filter(
        or_(TripMember.user_id == user_id, TripMember.email == email),
    )
    for item in db.query(ItineraryItem).filter(ItineraryItem.trip_id.in_(trip_ids)):
        if user_id in item.votes:
            item.votes = [vote for vote in item.votes if vote != user_id]
    for poll in db.query(Poll).filter(Poll.trip_id.in_(trip_ids)):
        if str(user_id) in poll.votes:
            poll.votes = {key: value for key, value in poll.votes.items() if key != str(user_id)}
    db.query(TripMember).filter(or_(TripMember.user_id == user_id, TripMember.email == email)).delete()
    db.query(GroupMember).filter(or_(GroupMember.user_id == user_id, GroupMember.email == email)).delete()
    db.query(GroupChatMessage).filter_by(author_id=user_id).delete()
    db.query(Document).filter_by(owner_id=user_id).delete()
    for owned in (UserSession, AuthToken, Notification, Conversation, Review, Report, Partner, PushDevice):
        db.query(owned).filter_by(user_id=user_id).delete()
    db.query(Reminder).filter(or_(Reminder.user_id == user_id, Reminder.created_by == user_id)).delete()
    db.query(Settlement).filter_by(created_by=user_id).update({"note": ""})
    db.query(Settlement).filter(Settlement.status == "proposed",
                                or_(Settlement.from_user_id == user_id, Settlement.to_user_id == user_id)).update({
        "status": "dismissed",
    })
    db.query(Activity).filter_by(user_id=user_id, action="discussion.comment").delete()
    db.query(Activity).filter_by(user_id=user_id).update({"user_id": None, "details": {}})
    db.query(Activity).filter(
        Activity.action == "group.invitation_created", Activity.details["email"].as_string() == email,
    ).update({"details": {}}, synchronize_session=False)
    db.query(OutboxEvent).filter_by(actor_id=user_id).update({"actor_id": None, "payload": {}})
    db.add(Activity(entity="user", action="account.deleted"))
    db.commit()
    return user_id


def finish_account_cleanup(
    db: Session, auth_db: Session, user_id: int, storage: DocumentStorage, nosql: NoSQLStore,
) -> bool:
    """Idempotently purge credentials and external data; the job survives failures."""
    try:
        now = utcnow()
        # Hold a write lock on the job until cleanup finishes; a second worker cannot
        # delete credentials for an address that has already signed up again.
        claimed = db.query(AccountCleanup).filter(
            AccountCleanup.user_id == user_id, AccountCleanup.next_attempt_at <= now,
        ).update({"next_attempt_at": now + timedelta(minutes=1)}, synchronize_session=False)
        if not claimed:
            return db.get(AccountCleanup, user_id) is None
        job = db.get(AccountCleanup, user_id)
        if job is None:
            return True
        for key in job.storage_keys:
            storage.delete(key)
        nosql.delete_matching("agent_runs", {"user_id": user_id})
        nosql.delete_matching("cdc_archive", {"actor_id": user_id})
        auth_db.query(AuthUser).filter_by(email=job.email).delete()
        auth_db.commit()
        db.delete(job)
        db.commit()
        return True
    except Exception:
        auth_db.rollback()
        # Persist the retry delay when the claim succeeded; the job is still pending.
        try:
            db.rollback()
            db.query(AccountCleanup).filter_by(user_id=user_id).update({
                "next_attempt_at": utcnow() + timedelta(minutes=1),
            })
            db.commit()
        except Exception:
            db.rollback()
        log.warning("Account cleanup is pending; it will be retried.")
        return False
