# Embedded Agent Architecture

SolarDesk uses a browser-agent fallback engine, not the native Freefall desktop application.

## Components
- React observation adapter captures the visible DOM, assigns observation-relative element IDs, and excludes the agent overlay and sensitive fields.
- The browser executor resolves IDs against the current DOM and only performs approved click, type, select, check, keyboard, scroll, focus, wait, highlight, and internal navigation actions.
- FastAPI exposes `/api/agent/health`, `/api/agent/status`, and `WS /api/agent/session`.
- The agent engine maintains step limits, timeout, cancellation, validation, and confirmation state.
- Gemini uses the official `google-genai` Python SDK with structured JSON output.
- Freefall is retained behind `adapters/freefall.py`. Freefall protocol v1 was inspected locally at commit `67d375713405aab12cea4bc5eadab121d822af71`; its license is MIT. No native dependencies or native application are built.

## Loop
`instruction -> observe DOM -> provider decision -> Pydantic/safety validation -> optional confirmation -> execute -> fresh observation -> repeat`.

The overlay remains mounted inside the React layout, so routes do not remove it.
