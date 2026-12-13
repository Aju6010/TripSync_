# TripSync

**Plan Together. Explore Better. Travel Smarter.**

TripSync is a collaborative travel-planning platform designed to make
group trips easier to organise from the first idea to the final
itinerary. Instead of coordinating plans across separate chats,
spreadsheets, expense apps, and document folders, TripSync brings the
main parts of group travel planning into one shared workspace.

A group can create a trip, invite participants, discuss and vote on
plans, build an itinerary together, compare options against a target
budget, track shared expenses, discover destinations, and securely store
trip-related documents. Travellers, property partners, and
administrators have dedicated workspaces for their respective
activities.

TripSync includes a responsive web application, a FastAPI
backend-for-frontend (BFF), and an Expo-based mobile client. It is built
as a functional development product, with optional integrations and a
documented path for future scaling.

> **Project status:** This repository contains a functional development
> build. Some integrations and production capabilities are optional,
> planned, or not yet verified. Review [Development Status and
> Limitations](#development-status-and-limitations) before using it in a
> production environment.

------------------------------------------------------------------------

## Table of Contents

-   [Why TripSync?](#why-tripsync)
-   [How TripSync Works](#how-tripsync-works)
-   [Core Features](#core-features)
-   [Application Modules](#application-modules)
-   [AI-Powered Place
    Recommendations](#ai-powered-place-recommendations)
-   [Technology Stack](#technology-stack)
-   [Application Architecture](#application-architecture)
-   [Getting Started](#getting-started)
-   [Configuration](#configuration)
-   [Security and Data Handling](#security-and-data-handling)
-   [Mobile Application and Optional
    Integrations](#mobile-application-and-optional-integrations)
-   [Testing](#testing)
-   [Scalability and Deployment
    Direction](#scalability-and-deployment-direction)
-   [Development Status and
    Limitations](#development-status-and-limitations)
-   [Attribution](#attribution)

## Why TripSync?

Planning a trip with multiple people often involves more than choosing a
destination. Participants need to agree on dates, understand the
expected cost, decide where to stay, organise activities, divide
expenses, and keep everyone updated when plans change.

These decisions can become difficult to coordinate when information is
spread across messaging platforms, spreadsheets, booking websites, and
individual notes. TripSync addresses this coordination problem by
providing a shared space where trip members can participate in planning
and access the information relevant to their group.

The goal is to make group travel planning more organised and
transparent:

-   **One shared plan:** Keep trip details, discussions, polls, and
    itinerary suggestions together.
-   **Collaborative decisions:** Let participants express interest,
    suggest activities, and vote on options.
-   **Budget awareness:** Compare estimated options and track shared
    expenses.
-   **Destination discovery:** Explore places and receive
    recommendations based on a group's request.
-   **Organised trip information:** Keep relevant documents accessible
    to authorised members.
-   **Clear participation:** Use invitations, membership roles, and trip
    lifecycle updates to manage access and changes.

## How TripSync Works

A typical TripSync planning flow looks like this:

1.  **Create a group:** A traveller creates a reusable group and invites
    other people through email invitations or share links.
2.  **Start a trip plan:** The organiser creates a trip for the group
    and adds the initial planning details.
3.  **Collect interest:** Invited participants respond to the plan. The
    organiser can monitor participation against the minimum-participant
    requirement and manage deadlines.
4.  **Explore options:** The group can discover destinations, compare
    suitable options against an estimated budget, and use polls to make
    decisions.
5.  **Build the itinerary:** Members suggest activities and vote on
    itinerary ideas. Group discussions and polls help coordinate
    decisions.
6.  **Manage expenses:** Members record shared expenses, choose equal or
    custom splits, and review balances and suggested settlements.
7.  **Keep information together:** Authorised members can access trip
    documents and shared planning information.
8.  **Handle changes:** Organisers can update the trip lifecycle, extend
    deadlines, record drop reasons, or manage cancellation of the
    TripSync plan.

This workflow describes the capabilities available in the current
development build. A TripSync plan cancellation does not cancel any
independent hotel, transport, or activity booking.

## Core Features

### 1. Group and trip management

TripSync separates reusable groups from individual trip plans. This
allows a group to plan multiple trips without recreating its membership
each time.

-   Create and manage reusable groups.
-   Invite members manually by email or through expiring share links.
-   Support membership roles and trip plans created from groups.
-   Collect participant interest responses.
-   Configure minimum-participant requirements and manage deadlines.
-   Extend deadlines and record explicit drop reasons.
-   Manage trip lifecycle transitions and duplicate plans.
-   Send background group reminders, with optional Expo push
    integration.

### 2. Collaborative itinerary planning

Trip planning is treated as a shared activity rather than a task handled
only by the organiser.

-   Members can suggest itinerary activities.
-   Participants can vote on suggestions.
-   Group discussions help members coordinate details.
-   Polls support decisions where the group needs to choose between
    alternatives.
-   A split-decision planner compares destination options against
    estimated per-person budget and outing time, then creates a poll
    with feasible choices.

The split-decision planner uses manually entered estimates. It does not
provide live map calculations or provider quotations.

### 3. Destination discovery and partner listings

TripSync includes destination discovery and a partner-listing
experience.

-   Search and filter partner listings.
-   View destination information and moderated reviews.
-   Submit content reports for moderation.
-   Support partner offer management.
-   Record enquiry clicks.
-   Provide administrative decision queues for relevant partner and
    content workflows.

Partner listings and prices currently use local sample data. They should
not be interpreted as live property inventory, confirmed availability,
or date-specific quotations.

### 4. AI-assisted place suggestions

The concierge module helps interpret a travel request and identify
relevant places from the available catalogue.

-   Apply hard filters to stay options before ranking.
-   Use a local MiniLM sentence-transformer model for semantic matching
    when installed.
-   Explain catalogue matches through an optional configured LLM
    provider.
-   Optionally import nearby points of interest from OpenTripMap.
-   Build a day-by-day sequence using known place IDs when an LLM
    integration is configured.
-   Identify when catalogue-rule fallback is used instead of the local
    ranking model.

The semantic ranking score is a measure of fit against the request, not
a user rating, live availability indicator, or booking confirmation.

### 5. Shared expense management

Group expenses can be recorded and reviewed in one place.

-   Record expenses in INR, USD, EUR, or GBP.
-   Split an expense equally or assign custom amounts.
-   Calculate INR-normalised balances.
-   Generate greedy settle-up suggestions.
-   Record settlement proposals and acknowledgements manually.

A receipt conversion rate can be entered, or a dated Frankfurter
reference rate can be used. The rate is stored with the expense.
Reference rates do not include bank or card fees, and the suggested
settlement sequence is not guaranteed to be globally minimal. TripSync
does not initiate payments or transfer money.

### 6. Trip document vault

TripSync provides document storage for information that group members
may need during a trip.

-   Upload, download, and delete PDF and image documents.
-   Keep documents private to a trip or shared with authorised trip
    members.
-   Validate file size, MIME type, and file signature.
-   Apply accepted-member access checks.
-   Encrypt documents at rest.
-   Support passphrase-encrypted offline copies on individual devices.
-   Optionally integrate ClamAV malware scanning and private
    S3-compatible storage.

Each member saves and controls their own offline copy. Once a file has
been downloaded or exported, the application cannot remotely recall that
copy.

### 7. Role-based workspaces

The application includes separate experiences for different platform
roles:

-   **Traveller workspace:** Group management, trip planning, itinerary
    collaboration, destination discovery, expenses, and documents.
-   **Property-partner workspace:** Partner listing and offer
    management, with enquiry-related functionality.
-   **Administrator workspace:** Administrative review queues,
    operations dashboard, and event-stream access.

The operations dashboard and event stream require an active
administrator session.

## Application Modules

  -----------------------------------------------------------------------
  Module                              Responsibility
  ----------------------------------- -----------------------------------
  Authentication and profiles         Account registration, sign-in,
                                      sessions, profile preferences, and
                                      password-reset token workflow

  Groups and invitations              Reusable groups, membership roles,
                                      invitations, and share links

  Trip lifecycle                      Trip creation, interest responses,
                                      participant thresholds, deadlines,
                                      and lifecycle updates

  Discussions and polls               Group communication, polls, and
                                      collaborative decisions

  Itinerary                           Activity suggestions, voting, and
                                      collaborative planning

  Budget and expenses                 Expense recording, splits,
                                      balances, and settlement
                                      suggestions

  Destination discovery               Destination catalogue, reviews,
                                      reports, and partner listing search

  AI concierge                        Stay filtering, semantic place
                                      ranking, recommendation
                                      explanations, and itinerary
                                      sequencing

  Document vault                      Protected document uploads,
                                      downloads, encryption, and offline
                                      copies

  Partner tools                       Listing search, enquiry logging,
                                      offers, and partner workflows

  Administration                      Review queues, operations
                                      dashboard, and event-stream access

  Mobile client                       Mobile-oriented access to selected
                                      BFF features and offline document
                                      vault
  -----------------------------------------------------------------------

## AI-Powered Place Recommendations

TripSync can use the `all-MiniLM-L6-v2` sentence-transformer model to
compare a travel request with descriptions and other published
information about places in the server-side catalogue.

### Set up the local model

After installing the backend dependencies, run this command from the
project root:

``` bash
python scripts/setup_place_model.py
```

The script verifies and saves the pinned model under:

``` text
backend/data/place-model
```

No API key is required for local semantic ranking.

Restart the API, open **Plan with AI**, and try a request such as:

> Recommend places for a coffee tasting and plantation walk in Coorg.

The results identify whether MiniLM or catalogue rules produced the
ranking.

### How the recommendation process works

1.  The request is compared with available place descriptions and
    published place facts.
2.  Stay eligibility filters are applied before ranking.
3.  MiniLM ranks eligible catalogue matches by semantic fit when the
    local model is available.
4.  If the model is unavailable or disabled, the application labels and
    uses the catalogue-rule fallback.
5.  An optional LLM integration can explain matches or arrange a
    day-by-day sequence using known place IDs.

The LLM does not assign the displayed MiniLM ranking scores. These
scores are fit indicators only; they are not ratings, live availability,
or provider quotations.

Set `PLACE_MODEL_ENABLED=false` to use catalogue rules only. For
deployments outside the local environment, model files can be
provisioned through `PLACE_MODEL_DIR`. When using Docker Compose, run
the model setup command on the host before starting the stack.

## Technology Stack

  -----------------------------------------------------------------------
  Area                                Technologies and tools
  ----------------------------------- -----------------------------------
  Backend API                         Python, FastAPI

  Data access                         SQLAlchemy

  Local databases                     SQLite

  Configurable relational database    PostgreSQL

  Web frontend                        JavaScript, responsive web
                                      application

  Mobile application                  Expo

  Authentication                      Signed expiring sessions, Argon2id
                                      when installed, PBKDF2-HMAC-SHA256
                                      fallback

  Semantic recommendations            Sentence Transformers,
                                      `all-MiniLM-L6-v2`

  Optional LLM providers              OpenRouter, Groq-compatible APIs,
                                      local OpenAI-compatible servers,
                                      Gemini, and legacy OpenAI settings

  Optional points of interest         OpenTripMap

  Optional messaging and event        Kafka, Expo push
  infrastructure                      

  Optional caching and data services  Redis, MongoDB

  Optional file security and storage  ClamAV, Fernet encryption,
                                      S3-compatible object storage
  -----------------------------------------------------------------------

## Application Architecture

TripSync uses a FastAPI backend-for-frontend (BFF) to provide
application APIs to the web and mobile clients.

At a high level:

``` text
                 ┌──────────────────────────┐
                 │       Travellers         │
                 │   Partners / Admins      │
                 └────────────┬─────────────┘
                              │
                 ┌────────────┴─────────────┐
                 │                          │
          ┌──────▼──────┐            ┌──────▼──────┐
          │  Web Client │            │ Expo Client │
          └──────┬──────┘            └──────┬──────┘
                 │                          │
                 └────────────┬─────────────┘
                              │
                    ┌─────────▼─────────┐
                    │   FastAPI BFF     │
                    │  Application API  │
                    └─────────┬─────────┘
                              │
          ┌───────────────────┼────────────────────┐
          │                   │                    │
   ┌──────▼──────┐    ┌───────▼──────┐     ┌───────▼──────┐
   │ Trip/Profile│    │ Authentication│     │ AI & External│
   │    Data     │    │     Data      │     │ Integrations │
   └─────────────┘    └──────────────┘     └──────────────┘
```

The diagram represents the main logical components, not a claim that
every optional infrastructure service is active in a default local
setup.

### Data storage

On first run, TripSync creates two local SQLite databases:

-   `backend/data/tripsync.db` stores trip and profile data.
-   `backend/data/auth.sqlite3` stores account emails and password
    hashes.

Keeping authentication data separate allows trip records to reference
profile records without storing password hashes in the trip database.

SQLite is the local default. SQLAlchemy supports a configured PostgreSQL
connection through `DATABASE_URL`; the authentication database is
configured separately through `AUTH_DATABASE_URL`.

### Event processing and future infrastructure

The scalability direction retains one FastAPI codebase and separates
Kafka outbox processing into a worker that can be scaled independently.
The intended integration stack can use PostgreSQL for transactions,
Redis for shared caching, and optional MongoDB for document-oriented
collections.

The current event implementation uses application-level transactional
outbox changes. It does not capture arbitrary PostgreSQL writes through
Debezium. Production infrastructure and throughput require verification
in the target deployment environment.

## Getting Started

### Prerequisites

-   Python 3.12 or later
-   pip
-   Git

The current development environment has also run the application with
Python 3.13.

### 1. Clone the repository

``` bash
git clone https://github.com/Aju6010/TripSync_.git
cd TripSync_
```

### 2. Install backend dependencies

``` powershell
cd backend
python -m pip install -r requirements.txt
```

### 3. Start the API server

``` powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 --no-access-log
```

### 4. Open TripSync

Visit the following addresses:

  -----------------------------------------------------------------------
  Resource                            URL
  ----------------------------------- -----------------------------------
  Application                         <http://127.0.0.1:8000>

  Interactive API documentation       <http://127.0.0.1:8000/docs>

  Health check                        <http://127.0.0.1:8000/health>

  Local request metrics               <http://127.0.0.1:8000/metrics>
  -----------------------------------------------------------------------

On first run, the application creates its local databases. To create a
personal local traveller account, select **Create an account** on the
sign-in page.

## Configuration

Copy `.env.example` to `.env` in the project root.

On Windows PowerShell:

``` powershell
Copy-Item .env.example .env
```

On macOS/Linux:

``` bash
cp .env.example .env
```

Configure the values required by the features you intend to use:

  -----------------------------------------------------------------------
  Variable                            Purpose
  ----------------------------------- -----------------------------------
  `APP_SECRET`                        Application signing and
                                      local-development key material

  `DATABASE_URL`                      Trip and profile database
                                      connection

  `AUTH_DATABASE_URL`                 Separate authentication database
                                      connection

  `DOCUMENT_ENCRYPTION_KEY`           Stable Fernet key for document
                                      encryption; required in production

  `DOCUMENT_ENCRYPTION_KEYS`          Previous and current keys for
                                      document key rotation

  `OPENTRIPMAP_API_KEY`               Enables cached points-of-interest
                                      imports

  `LLM_API_KEY`                       API key for the selected
                                      OpenAI-compatible LLM provider

  `LLM_BASE_URL`                      Base URL for the selected provider

  `LLM_MODEL`                         Model identifier for the selected
                                      provider

  `GEMINI_API_KEY`                    Supported Gemini fallback
                                      configuration

  `OPENAI_API_KEY`                    Supported legacy OpenAI
                                      configuration
  -----------------------------------------------------------------------

For OpenRouter, configure `LLM_API_KEY` with your OpenRouter key,
`LLM_BASE_URL=https://openrouter.ai/api/v1`, and
`LLM_MODEL=openrouter/free`. Other OpenAI-compatible providers can use
their own API key, base URL, and model name. A local OpenAI-compatible
server can use a localhost base URL and may not require a key.

The application loads the root `.env` file at startup. **Never commit
`.env` or expose API keys, database credentials, or encryption keys in a
public repository.**

### Generate a document encryption key

``` bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Store the generated key securely and back it up separately from the
database. In local development, a key can be derived from `APP_SECRET`;
changing that secret without configuring a stable document key can make
existing documents unreadable.

For production, use strong unique secrets, install Argon2 support,
restrict `CORS_ORIGINS`, terminate HTTPS, enable malware scanning, and
use managed database and storage services.

## Security and Data Handling

TripSync includes several access-control and data-protection measures:

-   Public trip previews expose only basic planning information.
-   Posting interest does not grant access to the shared itinerary,
    discussion, expenses, or document vault.
-   The organiser must invite a participant, who must then respond as
    interested or maybe, before receiving the relevant member access.
-   The operations dashboard and event stream require an active
    administrator session.
-   Browser sessions are tab-scoped. Users upgrading from the previous
    browser session-storage approach must sign in again.
-   Document access is restricted to authorised trip members and applies
    file validation and encryption controls.

There is no production account deletion/retention workflow, MFA, real
email delivery, or independent security review in the current build. Use
synthetic documents for demonstrations until production controls have
been reviewed.

See the [Security and Operations Runbook](docs/security_operations.md)
for administrator bootstrap, deployment gates, backups, recovery, and
release checks. The local Compose configuration is intended for
development and binds published ports to loopback.

## Mobile Application and Optional Integrations

### Expo mobile client

The Expo client uses the same REST and GraphQL BFF and provides selected
application features, including itinerary additions and voting, group
reminders, equal expense splits and balances, document uploads and
downloads, and a native encrypted offline vault. The interface adapts
between bottom tabs and a side rail, with portrait and landscape layouts
enabled. The full browser workspace remains available.

From the `mobile` directory, install dependencies and run the checks:

``` bash
npm ci
npm run typecheck
npm run export:all
```

Run the web client with:

``` bash
npm run web
```

For physical devices, set `EXPO_PUBLIC_BFF_URL` in `mobile/.env.local`
to the BFF's HTTPS address and allow the Expo web origin in
`CORS_ORIGINS`.

### Push notifications

Push notifications require additional configuration:

1.  Set `EXPO_PUSH_ENABLED=true` on the BFF.
2.  Link the mobile application to an EAS project.
3.  Configure FCM/APNs credentials.
4.  Set `EXPO_PUBLIC_EAS_PROJECT_ID` in the Expo build environment.
5.  If Expo push security is enabled, add `EXPO_PUSH_ACCESS_TOKEN` to
    the BFF only.
6.  Use a native development build and opt in through **Reminders**.

A background worker can record due in-app reminders even when no client
is open. An Expo ticket acceptance is not proof that a notification
reached a device.

### Malware scanning and object storage

An internal, updated ClamAV `clamd` service can be configured through
`CLAMD_HOST` and `CLAMD_PORT`. The Compose `uploads` profile supports
the local container path.

Production mode requires ClamAV and `UPLOAD_STORAGE_BACKEND=s3` with
`OBJECT_STORAGE_BUCKET`. Use a private bucket with public access
blocked, least-privilege IAM or role credentials, and an appropriate
lifecycle policy. `OBJECT_STORAGE_ENDPOINT_URL` is optional for
compatible HTTPS storage; `OBJECT_STORAGE_KMS_KEY_ID` enables AWS KMS in
addition to application-level encryption.

Configured scanner or storage outages reject uploads rather than
bypassing checks. Existing encrypted SQL blobs remain readable; enabling
S3 storage writes new uploads to the configured object store.

### Encryption key rotation

1.  Back up the database and current encryption key.
2.  Set `DOCUMENT_ENCRYPTION_KEYS=new_key,previous_key` in a secure
    secret store.
3.  Stop writes during a maintenance window.
4.  Run `python scripts/rotate_document_keys.py` from the project root
    using the same environment and database paths as the application.
5.  Verify sample restores and retain previous keys for backups and
    older object versions.

Never replace the only available key before re-encrypting existing
documents. If the previous key was derived from `APP_SECRET`, rotate
using that exact derived key.

## Testing

Install the backend requirements and test dependencies:

``` powershell
python -m pip install -r backend/requirements.txt
python -m pip install pytest httpx
```

Run the test suite and checks from the project root:

``` powershell
python -m pytest -q
node --test tests/test_keyboard_submit.cjs
node --check frontend/app.js
node --check frontend/offline-vault.js
node --check frontend/offline-page.js
node --check frontend/service-worker.js
node --check frontend/keyboard-submit.js
python -m compileall -q backend/app
```

Browser acceptance steps are available in
[docs/verification.md](docs/verification.md). Infrastructure
verification details are documented in
[docs/architecture.md](docs/architecture.md). Test results should be
interpreted as checks run in the current development environment.

## Scalability and Deployment Direction

The project includes a future deployment path that keeps one FastAPI
codebase and allows the Kafka outbox worker to scale separately.

The proposed infrastructure can include:

-   **PostgreSQL:** transactional application data.
-   **Redis:** shared cache.
-   **Kafka:** event transport for outbox processing.
-   **Separate worker:** asynchronous event processing independent of
    API instances.
-   **MongoDB:** optional document-oriented collections.

Clients receive member-authorised refresh hints and retrieve current
itinerary and expense information from the API. See the [Scalability
Guide](docs/scalability.md) for integration-stack setup, safe scaling,
monitoring, and rollback.

This is a deployment direction, not a claim that every service is active
in the default local configuration. Managed PostgreSQL, MongoDB, Redis,
production throughput, and multi-region operations need
environment-specific validation. The local `docker-compose.yml` is a
proposed infrastructure stack and was not run in the original
development environment because Docker was unavailable.

## Development Status and Limitations

TripSync is a functional local web product. It is not yet the complete
commercial, mobile, or enterprise product that a production launch would
require.

The following areas are not live, incomplete, or not verified in a
production environment:

-   Expo export targets web, Android, and iOS, but signed native
    installations, on-device push delivery, and a native contact picker
    have not been verified.
-   The web client is a single static JavaScript application served by
    the BFF. Independently deployable Module Federation frontends are
    not implemented.
-   SQLite is the default local database. Managed PostgreSQL deployment
    is not verified, and PostGIS queries are not implemented.
-   Kafka delivery across two live API processes and a separate worker
    was exercised with a local Kafka broker. Managed PostgreSQL,
    MongoDB, Redis, production throughput, and multi-region operations
    still require environment-specific verification.
-   Live weather, routing/geocoding, external property inventory, date
    availability, booking, email/SMS/WhatsApp delivery, and payments are
    not connected.
-   OpenTripMap and LLM providers are optional integrations.
-   Production account deletion/retention, MFA, real email delivery, and
    an independent security review are not implemented.
-   Production security review, accessibility audit, autoscaling, and a
    load-test baseline remain outstanding.

The destination catalogue and budget engine contain development samples.
Property prices are starting references only, not date-specific
quotations or confirmed availability. Cancelling a TripSync plan does
not cancel an independent booking with a third-party provider.

## Attribution

-   The public landing page takes visual inspiration from the [Triped
    travel agency landing page
    concept](https://dribbble.com/shots/20969759-Travel-Agency-website-landing-page).
-   The Munnar postcard uses [Midhun Subhash's CC0 photograph of the tea
    fields](https://commons.wikimedia.org/wiki/File:Tea_Fields_Of_Munnar,_Kerala,_India.jpg),
    resized for the application.
-   OpenTripMap provides a worldwide points-of-interest catalogue. See
    its [API documentation](https://dev.opentripmap.org/product) and
    [provider terms](https://dev.opentripmap.org/legal/short-offer).
-   OpenStreetMap-derived data requires attribution and follows the
    [Open Database License
    (ODbL)](https://www.openstreetmap.org/copyright).
-   OpenRouter documentation: [API
    documentation](https://openrouter.ai/developers), [first request
    guide](https://learn.openrouter.ai/courses/first-request/make-a-request),
    and [free model
    catalogue](https://openrouter.ai/collections/free-models). Free
    model availability and rate limits may change.
-   Groq documentation: [OpenAI-compatible API
    endpoint](https://console.groq.com/docs/openai).

------------------------------------------------------------------------

For bug reports, feature requests, or contributions, please use the
repository's GitHub issue and pull request workflows.
