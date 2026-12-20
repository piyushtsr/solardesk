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

SolarDesk includes an embedded browser agent with a floating overlay. The implementation uses the Gemini fallback browser engine; native Freefall was not built. Freefall protocol and MIT-licensed source at commit `67d375713405aab12cea4bc5eadab121d822af71` were inspected, and an adapter boundary is retained.

See [Agent architecture](docs/agent-architecture.md), [Agent setup](docs/agent-setup.md), and [Agent testing](docs/agent-testing.md).

## API

The REST API is under `/api`. It includes customer, technician, job, checklist, dashboard, activity, and report endpoints, plus `/health`.

## Routes

`/`, `/customers`, `/customers/:id`, `/jobs`, `/jobs/:id`, `/technicians`, `/reports`
