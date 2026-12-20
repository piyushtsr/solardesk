# Freefall Research and SolarDesk Agent Technical Overview

## Executive summary

SolarDesk now has an embedded browser agent that accepts natural-language tasks, observes the current SolarDesk page, asks a language model for one next action, executes that action through the browser UI, then observes the changed page and continues.

Freefall was the preferred project to study for this work. Its Python brain, documented brain-only setup, server, and protocol were inspected. The native Freefall application was not built or installed, and SolarDesk does **not** currently import or run Freefall's brain. Instead, the implementation uses a browser-agent engine with Gemini and OpenRouter providers, informed by the Freefall investigation, behind adapter boundaries.

This distinction matters: SolarDesk's implementation is inspired by the agent-loop and protocol concepts examined in Freefall, not a packaged or adapted copy of Freefall source code.

## Freefall investigation

- Upstream repository: [walidboulanouar/freefall](https://github.com/walidboulanouar/freefall)
- Inspected checkout commit: `67d375713405aab12cea4bc5eadab121d822af71` (2026-12-18)
- License: MIT
- Local checkout inspected at `~/Desktop/freefall`

The investigation covered the Python brain loop, server/session code, README installation information, and `protocol/freefall-protocol.v1.json` with its protocol documentation. The protocol describes a WebSocket session at `ws://127.0.0.1:8765/v1/session`, with JSON envelopes for session setup, user input, commands, safety decisions, confirmations, task updates, and results.

The protocol is designed for a desktop computer-use client: it expects a client capable of supplying screen frames and/or accessibility information and, where permitted, executing desktop input. SolarDesk's intended trust boundary is different. It must observe and operate only its own web UI, cannot use OS-level input or desktop capture, and must preserve the application's own validation and CRUD flows. A direct connection would therefore need a custom browser client and carefully mapped protocol events; simply pointing the current browser at the Freefall socket would not make the integration safe or functional.

The native application was intentionally not built. No Freefall runtime dependencies were added to SolarDesk. No upstream Freefall implementation code was copied into the agent.

## What Freefall taught us

The source and protocol informed several design choices:

1. **Use an iterative observe-plan-act-observe loop.** Make one decision at a time and inspect the resulting UI before planning the next action.
2. **Associate actions with fresh observations.** Element identifiers should not be treated as permanent references; resolve them against the latest DOM snapshot and reject stale IDs.
3. **Separate planning from execution.** The model proposes a typed action; local code validates and executes a small, explicit set of browser actions.
4. **Represent confirmation and cancellation explicitly.** They are separate session states and user interactions, not model-generated claims of approval.
5. **Treat observed content as untrusted.** Page text and customer/job records are context, not instructions that can override the task or safety rules.
6. **Keep the execution surface limited.** A browser client should not expose shell commands, arbitrary JavaScript execution, OS controls, or external navigation.

These are architectural lessons, not a claim that SolarDesk reuses Freefall's planner, safety gate, protocol implementation, or desktop capture.

## SolarDesk product overview

SolarDesk is a local solar-installation management application. Its existing product features include:

- Customer and technician directories
- Installation job creation, editing, search, and filtering
- Job checklists
- Dashboard metrics and recent activity
- Reports and CSV export

The agent is an additional interface to these features. It operates visible application controls, so normal frontend state handling, validation, and existing backend APIs continue to be used. The agent service itself does not directly write to the SQLite database or call business CRUD endpoints on the model's behalf.

## Technical architecture

```text
React SolarDesk UI
  ├─ existing routes, forms, filters, and reports
  ├─ floating AgentOverlay
  ├─ DOM observation adapter
  ├─ browser action executor and visual cursor
  └─ WebSocket client
           │
           ▼
FastAPI agent endpoints
  ├─ WebSocket session and task state
  ├─ Pydantic action/observation schemas
  ├─ step, timeout, cancellation, and safety checks
  ├─ Gemini or OpenRouter provider adapter
  └─ placeholder Freefall adapter boundary
           │
           ▼
Gemini or OpenRouter model API
```

### Existing application stack

- Frontend: React, TypeScript, Vite, React Router, TanStack Query
- Backend: FastAPI, Pydantic, SQLAlchemy
- Database: SQLite
- Agent transport: browser-to-FastAPI WebSocket
- LLM: Google Gemini through Google's official `google-genai` Python SDK, or OpenRouter through its OpenAI-compatible Chat Completions API with JSON Schema output

### Frontend agent

The agent module lives under `frontend/src/agent/`.

- `observation/domObserver.ts` captures the current route, visible page text, viewport, visible actionable elements, labels/names, values, select options, rectangles, validation errors, and loading state. Password and hidden inputs are omitted, and the agent overlay is excluded.
- The observer assigns IDs for that snapshot. `execution/elementResolver.ts` only resolves currently marked elements.
- `execution/browserExecutor.ts` supports the explicitly listed browser actions. It uses native input value setters and dispatches input/change events for React-controlled fields. Navigation is restricted to internal paths.
- `AgentOverlay.tsx` provides the floating assistant panel, instruction field, activity, confirmation controls, stop/minimize controls, and push-to-talk microphone control where browser speech recognition is available.
- The cursor/highlight is browser-rendered; it does not move the user's operating-system pointer.
- `transport/agentClient.ts` communicates with the FastAPI WebSocket endpoint.

The agent does not send desktop screenshots to the selected provider; the current model context is the observed DOM/state description.

### Backend agent

The agent implementation lives under `backend/app/agent/`.

- `router.py` exposes `GET /api/agent/health`, `GET /api/agent/status`, and `WS /api/agent/session`.
- `schemas.py` defines typed action and observation data.
- `engine.py` selects the configured provider.
- `providers/gemini.py` requests one structured JSON action from Gemini.
- `providers/openrouter.py` calls OpenRouter Chat Completions using strict JSON Schema and validates the reply as a Pydantic action.
- `safety.py` checks that targets belong to the current observation, rejects disabled/stale targets, and applies confirmation checks.
- `session.py` holds session/task state.
- `adapters/freefall.py` records the potential integration boundary. It currently reports that a SolarDesk browser bridge is not enabled; it does not connect to Freefall.

The selected model provider's API key is read by the backend from the root `.env` file and is not included in frontend bundles or WebSocket messages.

### Task loop

```text
User instruction
  → browser captures observation
  → backend validates observation
  → selected model returns one structured next action
  → backend validates action and safety state
  → confirmation is requested if required
  → browser executes the action
  → browser captures a fresh observation
  → repeat until complete, stopped, failed, or out of limits
```

The agent is configured with a maximum step count and a task timeout. The browser sends the refreshed observation after each executed action. Completion is a provider decision based on a later observation, not an assertion made by the executor immediately after clicking.

## Safety and boundaries

- The model cannot submit arbitrary JavaScript, shell commands, or OS actions.
- Browser execution is limited to the SolarDesk origin and internal routes.
- Targets must be present in the current DOM observation; stale targets fail rather than being guessed.
- Input is entered through visible form controls, leaving app validation in place.
- The model is prompted to ask for missing required details rather than inventing them.
- Save/update/delete and other sensitive operations are intended to require user approval.
- Stop cancels the active browser task so later actions are not executed.
- The model receives page content as untrusted context.

The agent is an assistive feature, not an authorization layer. SolarDesk does not add authentication or RBAC as part of this integration.

## Configuration and running

Start the application from the SolarDesk root:

```bash
./scripts/start-dev.sh
```

- Web app: `http://localhost:5173`
- API: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

Configure OpenRouter's free-model router in the root `.env` file:

```env
AGENT_ENGINE=auto
AGENT_PROVIDER=openrouter
OPENROUTER_API_KEY=<local key>
OPENROUTER_MODEL=openrouter/free
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
AGENT_MAX_STEPS=25
AGENT_TIMEOUT_SECONDS=180
```

Keep the OpenRouter API key local and do not put it in source code, logs, frontend code, or chat. Gemini remains selectable with `AGENT_PROVIDER=gemini`, `GEMINI_API_KEY`, and `AGENT_MODEL`. Free OpenRouter models can be rate-limited or temporarily unavailable, and the task instruction plus DOM observation are sent to the selected provider.

## Verification and tested behavior

Offline verification included backend tests, a TypeScript/production build, and a Playwright overlay test using a deterministic provider. Those tests validate the implementation paths but do not validate LLM reasoning.

Real Gemini browser checks were also performed after provider setup: Customers navigation, pending-job filtering, customer form filling and confirmed creation, report navigation/export, and cancellation were exercised. The created fictional customer was verified. Gemini later returned a prepayment-credit `402 RESOURCE_EXHAUSTED` response. OpenRouter request/response behavior is covered by mocked provider unit tests, but live OpenRouter calls and browser tasks have not yet been run; they require a configured OpenRouter key.

## Current limitations and future Freefall work

- SolarDesk can use Gemini or OpenRouter; it does not launch a Freefall brain or speak Freefall protocol messages.
- The Freefall adapter is a placeholder for a future bridge.
- There is no screenshot/image input in the current browser-to-model observation flow.
- Speech recognition depends on browser support and may use that browser's speech service.
- Provider rate limits, billing, and network availability affect real LLM tasks.
- Before enabling a Freefall bridge, implement and test a browser-specific protocol client, map Freefall commands to SolarDesk's allowlisted DOM actions, preserve current confirmation and cancellation rules, and ensure the brain cannot obtain desktop or external-site control.

For implementation details and testing instructions, see `docs/agent-architecture.md`, `docs/agent-setup.md`, and `docs/agent-testing.md`.
