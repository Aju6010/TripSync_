# Deployment & Scaling Strategy (Theoretical Blueprint)

## 1. Multi-Region High-Availability Topology

```mermaid
flowchart TB
  Clients[Web MFE + Expo Mobile Clients] --> Edge[Global CDN & WAF / Rate Limiter]
  Edge --> DNS[Geo-DNS / Health-Aware Traffic Router]
  DNS --> LB_A[Region A: Primary Ingress & ALB]
  DNS --> LB_B[Region B: Warm-Standby / Read Ingress]
  LB_A --> BFF_A[Stateless FastAPI BFF Pods + HPA]
  LB_B --> BFF_B[Stateless FastAPI BFF Pods + HPA]
  BFF_A --> PG_Primary[(Managed PostgreSQL Primary - Multi-AZ)]
  PG_Primary -->|Streaming Replication| PG_Replica[(Region B Read Replica)]
  BFF_B --> PG_Replica
  BFF_A --> Redis_A[(Regional Redis Cluster)]
  BFF_B --> Redis_B[(Regional Redis Cluster)]
  BFF_A --> Mongo[(MongoDB Atlas / Replica Set)]
  PG_Primary -->|WAL CDC Debezium| Kafka[Managed Kafka Cluster]
  Kafka --> Workers[Autoscaled AI & Notification Workers]
```

## 2. Peak-Hour Auto-Scaling Approach
- **Stateless BFF Tier (Kubernetes HPA + KEDA)**:
  - Baseline: 3 replicas per region across 3 Availability Zones.
  - Scale-out trigger: CPU > 65% or p95 request latency > 400 ms or RPS > 250/pod.
  - Max burst: 30 replicas with pre-warmed container images and readiness probes on `/health`.
- **Event Consumer & AI Worker Tier (KEDA Queue-Lag Scaling)**:
  - Scales independently from the BFF based on Kafka consumer group lag (`ai-agent-events`, `trip-events`, `notification-events`).
  - Long-running LLM/OpenTripMap enrichment runs asynchronously when queued, protecting BFF event-loop responsiveness.
- **Database & Cache Scaling**:
  - Read-heavy discovery endpoints (`/api/v1/destinations`, `/api/v1/properties`, `/graphql`) are served from **Regional Redis** first (`X-Cache: HIT`), then **PostgreSQL Read Replicas**, reserving the Primary for transactional writes and authorization checks.

## 3. Max-Load Handling & Resilience Controls
- **Edge & BFF Rate Limiting**: Distributed Redis token-bucket throttling per IP and user ID to absorb traffic spikes and prevent brute-force/scraping abuse.
- **Circuit Breakers & Graceful Degradation**:
  - If OpenAI/Gemini or OpenTripMap times out or rate-limits, `GroundedCriticAgent` and `PlaceDiscoveryAgent` automatically fall back to deterministic local scoring and cached SQL/NoSQL records without failing user requests.
- **Connection Pooling & Backpressure**:
  - PgBouncer transaction pooling in front of PostgreSQL; bounded timeouts (`< 5s` external APIs, `< 500ms` cache).
- **RPO / RTO Targets**:
  - **RPO <= 1 minute** via synchronous multi-AZ PostgreSQL WAL + cross-region async replication.
  - **RTO <= 5 minutes** via automated Geo-DNS health failover and stateless container promotion.
