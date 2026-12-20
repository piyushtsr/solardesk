# Embedded Agent Architecture

SolarDesk uses a browser-agent fallback engine, not the native Freefall desktop application.

## Components
- React observation adapter captures the visible DOM, assigns observation-relative element IDs, and excludes the agent overlay and sensitive fields.
- The browser executor resolves IDs against the current DOM and only performs approved click, type, select, check, keyboard, scroll, focus, wait, highlight, and internal navigation actions.
- FastAPI exposes `/api/agent/health`, `/api/agent/status`, and `WS /api/agent/session`.
- The agent engine maintains step limits, timeout, cancellation, validation, and confirmation state.
- Gemini uses Google's official `google-genai` Python SDK with structured JSON output. OpenRouter uses its OpenAI-compatible Chat Completions API and strict JSON Schema output.
- `AGENT_PROVIDER` selects the Gemini, OpenRouter, or deterministic test adapter behind the same provider interface.
- Freefall is retained behind `adapters/freefall.py`. Freefall protocol v1 was inspected locally at commit `67d375713405aab12cea4bc5eadab121d822af71`; its license is MIT. No native dependencies or native application are built.

The selected provider's API key is read from the backend's root `.env` file and is not included in frontend bundles or WebSocket messages. OpenRouter's `openrouter/free` router chooses an available free model that supports the request's structured-output requirement; availability and rate limits may change.

## Loop
`instruction -> observe DOM -> provider decision -> Pydantic/safety validation -> optional confirmation -> execute -> fresh observation -> repeat`.

The overlay remains mounted inside the React layout, so routes do not remove it.
