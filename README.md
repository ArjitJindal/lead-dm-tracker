# Lead DM Tracker

Lead DM Tracker is a lightweight CRM built for indie creators and solo founders who close deals in their Twitter and LinkedIn inboxes. It consolidates DM conversations, follow-up reminders, and lightweight pipeline management in a single secure API.

## Features

- **DM ingestion** – Capture Twitter, LinkedIn, or manual DM threads with encrypted storage and timeline views.
- **Lead management** – Organise leads with custom tags, pipeline statuses, and free-form notes.
- **Follow-up automation** – Schedule reminders, review daily tasks, and trigger browser/email notifications.
- **Activity intelligence** – Monitor DM events, tag changes, notes, and reminders in a unified feed.
- **Dashboard snapshots** – Kanban-friendly data including status counts, platform breakdown, and due reminders.
- **Account & billing** – OAuth-ready login endpoints, notification preferences, and Stripe-ready subscription hooks.

## Tech Stack

- **FastAPI** application layer with modular routers.
- **SQLModel + SQLite** for persistence (easily swappable for PostgreSQL/MySQL).
- **Fernet encryption** for DM bodies, notes, and reminders at rest.
- **APScheduler** for 5–10 minute background DM syncs.
- **Authlib** integration hooks for OAuth providers (Google enabled by default).

## Getting Started

1. **Install dependencies**

   ```bash
   pip install poetry
   poetry install
   ```

2. **Run the API**

   ```bash
   poetry run uvicorn backend.app.main:app --reload
   ```

3. **Apply the database schema**

   ```bash
   poetry run alembic -c backend/alembic.ini upgrade head
   ```

   This runs the generated Alembic migration to create tables for users, leads, DMs, tags, reminders, activities, and subscriptions.

4. **Environment variables** (optional but recommended)

   Create a `.env` file with:

   ```env
   ENCRYPTION_KEY=<32-byte base64 key>
   GOOGLE_CLIENT_ID=<oauth-client-id>
   GOOGLE_CLIENT_SECRET=<oauth-client-secret>
   STRIPE_SECRET_KEY=<stripe-key>
   ```

5. **Explore the docs**

   Once running, open [http://localhost:8000/docs](http://localhost:8000/docs) to try the interactive OpenAPI explorer.

## Architecture Overview

```
backend/
  app/
    api/                # FastAPI routers grouped by domain
    core/               # App configuration & encryption helpers
    db/                 # SQLModel engine and session helpers
    models/             # Database models and enums
    schemas/            # Pydantic schemas for request/response
    services/           # Domain services (leads, reminders, sync, billing)
    main.py             # FastAPI entrypoint & background scheduler
```

### Data Model Highlights

- `Lead` captures contact metadata, platform, status, snippet, and relations.
- `DMMessage` stores encrypted DM bodies with direction, timestamps, and external IDs.
- `Tag`, `Note`, and `Reminder` implement pipeline labelling, knowledge capture, and follow-ups.
- `Activity` logs DM, tag, status, note, and reminder events for FR4 visibility.
- `Subscription` persists Stripe session/state (mock service provided).

### Security & Compliance

- OAuth 2.0 login endpoints via Authlib (Google config included; extend for Twitter/LinkedIn).
- Fernet-encrypted DM bodies, notes, and reminders to satisfy E2E storage requirements.
- `NotificationService` centralises browser/email notification dispatch.
- Database session helpers ready for GDPR-compliant export/delete workflows.

### Extensibility

- `SyncService` uses plug-and-play adapters to add new DM providers (Instagram, email, etc.).
- Background jobs, services, and routers are decoupled for microservice-friendly extraction.

## Frontend workspace

A React + Vite dashboard lives under `frontend/` to visualise the CRM data:

```bash
cd frontend
npm install
npm run dev
```

Configure `VITE_API_BASE_URL` (defaults to `http://localhost:8000/api`) to point at your running FastAPI instance. The UI includes a kanban pipeline, DM timeline, reminder list, and activity feed backed by the new API surface.

## Testing

The project ships with service-level business logic ready for unit tests. Add tests under `backend/tests/` and run with:

```bash
poetry run pytest
```

## Stripe & OAuth Notes

- Stripe integration is mocked through `BillingService`. Replace with the official SDK before production.
- OAuth login currently wires Google by default; register Twitter/LinkedIn adapters by providing credentials and calling `oauth.register(...)` in `services/oauth.py`.

## Roadmap

- Frontend Kanban/Timeline UI (React/Next.js or mobile-friendly web app).
- Native Twitter & LinkedIn adapters once API access is provisioned.
- Granular GDPR data export and deletion workflows.
- Push notification integrations (FCM, APNs) for mobile users.
