# SolarDesk

A local full-stack solar installation management dashboard built with React, FastAPI, SQLAlchemy, and SQLite.

## Setup

Prerequisites: Python 3.12+, uv, and Node.js 20+.

```bash
cd backend
uv sync
cd ../frontend
npm install
```

## Development

```bash
./scripts/start-dev.sh
```

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Swagger: http://localhost:8000/docs

## Free client demo deployment (Render)

The root `render.yaml` defines a public frontend and API on Render's free plans. Push the SolarDesk repository to GitHub, create a Render account, choose **New → Blueprint**, and connect the repository containing `render.yaml`. During setup, enter the OpenRouter key when Render prompts for `OPENROUTER_API_KEY`; do not commit it or put it in frontend environment variables.

The Blueprint uses fixed Render service names. If Render reports either name is already taken, rename the two services in `render.yaml` and update the API origin, WebSocket URL, and CORS origin to match Render's assigned `onrender.com` URLs.

**Demo-only limitations:** SolarDesk currently has no authentication or access control, so anyone with the public URL can view and modify demo records and can trigger agent requests. Use only a restricted provider key and disposable fictional data. Render's free web service sleeps after inactivity, and its filesystem is ephemeral; the SQLite demo records are reseeded after a restart/spin-down or redeploy, so changes are not durable. Do not use this deployment for real customer data or production.

## Seed data

```bash
./scripts/seed.sh
```

Seeding is idempotent and loads 15 customers, 6 technicians, 25 jobs, checklist items, and activity records.

## Tests

```bash
cd backend
uv run pytest -q
```

## Frontend build

```bash
cd frontend
npm run build
```

## Embedded AI agent

SolarDesk includes an embedded browser agent with a floating overlay. The backend supports Gemini and OpenRouter providers; OpenRouter's free-model router can be selected with `AGENT_PROVIDER=openrouter`. Native Freefall was not built. Freefall protocol and MIT-licensed source at commit `67d375713405aab12cea4bc5eadab121d822af71` were inspected, and an adapter boundary is retained.

See [Agent architecture](docs/agent-architecture.md), [Agent setup](docs/agent-setup.md), and [Agent testing](docs/agent-testing.md).
For a beginner-friendly explanation of the AI loop, see [AI Agent Guide for New Engineers](AI_AGENT_GUIDE_FOR_NEW_ENGINEERS.md).

## API

The REST API is under `/api`. It includes customer, technician, job, checklist, dashboard, activity, and report endpoints, plus `/health`.

## Routes

`/`, `/customers`, `/customers/:id`, `/jobs`, `/jobs/:id`, `/technicians`, `/reports`
