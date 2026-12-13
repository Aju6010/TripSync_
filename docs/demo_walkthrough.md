# TripSync Hackathon Presentation & Video Demo Walkthrough

Use the 19-slide **[TripSync project presentation](TripSync_Project_Presentation.pptx)** for the deck walkthrough, then continue with the live application demo below. Its editable visual interface views are product representations, not captured browser screenshots.

## Presentation coverage

1. Cover and project overview.
2. Project Brief #09 problem statement and TripSync solution.
3. Product tour: overview, shared itinerary and group split-decision workflow.
4. Expenses and the private/shared/offline document vault.
5. Five-agent AI concierge, recommendation scoring and explanation methods.
6. Web/mobile architecture, data stores, REST/GraphQL APIs and event flow.
7. Security, privacy, observability and operational controls.
8. Technologies and implementation methods mapped to all ten technical areas, with implemented, adapter-ready and proposed capabilities labeled separately.
9. Scaling and legacy integration methods, clearly identified as future-state designs.
10. Closing and live-demo transition.

The deck includes presenter notes on all slides. The enterprise scaling and legacy-integration slides describe methods, not deployed production systems. Refer to `README.md` for the current implementation boundaries.

## Live Application Demo Script

1. Start the server: `cd backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`
2. Open `http://127.0.0.1:8000` and sign in using the local development account documented in `README.md`.
3. Show **Trips & Split-Decision Planner**: open *Monsoon in Munnar* → Itinerary → Resolve a split. Schedule an item reminder, then check Notifications once due. Push requires a configured Expo project, a native build, and device opt-in.
4. Show **Expense Splitter**: add a sample USD receipt, fetch a dated reference quote, and demonstrate how the reference can be replaced by the rate on the receipt. Balances and greedy settle-up suggestions are in INR; TripSync never sends payments.
5. Show **Trip Document Vault** with a non-sensitive test PDF: upload privately, then upload a separate sample to the trip with the explicit sharing confirmation. Sign in as an accepted participant to show shared download access, then as an invited-only user to show access is denied. Pin the document offline on each device with a passphrase and open `/offline.html`. Explain that copies cannot be remotely recalled and real passport files should not be used in this local demo.
6. Open **AI place agents**:
   - Run `Find a private pool villa in Munnar for 6 people under ₹8,000 per night` (or `Recommend nature and coffee places in Coorg for 4 friends in November`).
   - Point out the **5-Agent Pipeline Visualizer** (timings per agent, Cache MISS -> run again to show Cache HIT!), **0–99 Match Score breakdowns**, **NoSQL Curated Hidden Gems**, and **Synthesized Day-by-Day Plan**.
7. Open **System & MFE**:
   - Show live Cache hit rate, Polyglot NoSQL document counts, MFE registry, and SLO Alerts.
   - Click **Connect Live SSE** to demonstrate real-time CDC event streaming.
   - Click **Test Legacy Java Adapter** to show the ACL contract response.
   - Open `/graphql` in a new tab and run a GraphQL query (`destinations` + `systemHealth`).
   - Open `/metrics` and `/docs` to show Prometheus metrics and OpenAPI specification.
