# SolarDesk AI Agent: A Beginner-Friendly Engineering Guide

## What this guide is for

This guide explains the AI part of SolarDesk from the point of view of a new engineer. You do not need to know AI terminology first. We will follow a normal user request from the moment it is spoken or typed until the application changes on screen.

By the end, you should be able to explain:

- What the language model does, and what it does not do
- How a normal React application can be controlled through text or voice
- Why the agent repeatedly observes the page instead of making a fixed list of clicks
- How the browser, FastAPI backend, and LLM provider fit together
- What we learned by studying Freefall
- What is implemented, what was tested, and what still needs engineering work

## The one-minute explanation

SolarDesk is still the same React application with the same forms and backend. The AI does not reach into the database and create records directly. Instead:

1. The user gives SolarDesk a task in plain language.
2. The browser describes the current SolarDesk page to the backend.
3. The configured LLM provider reads the task and page description, then proposes one small action.
4. The backend checks that proposal.
5. The browser performs the action on the visible page, just as a user would.
6. The browser describes the changed page and the cycle repeats.

For example, “Open the Customers page” becomes: observe the dashboard, identify the visible Customers link, ask the configured model what to do, click that link, observe the Customers page, and report completion.

The short name for this pattern is:

> **Observe → Decide → Validate → Act → Observe again**

## A simple mental model

Think of the agent as a helpful intern sitting beside a user:

- **The user** explains the goal.
- **The browser** is the intern's eyes and hands inside SolarDesk.
- **The language model** is the intern's reasoning ability. It chooses the next action from the information it sees.
- **The backend** is the rule checker and messenger between the browser and the model.
- **The existing application** remains responsible for forms, validation, API calls, and saving data.

The model does not see or control the entire computer. It receives a text description of the SolarDesk page and can return only a structured action from a limited list. It cannot run arbitrary code, use a terminal, or directly issue a customer-creation request to the SolarDesk REST API.

## How an ordinary app can be controlled with text

An ordinary React app already contains controls: links, buttons, form fields, dropdowns, checkboxes, and tables. A browser agent can use them if it can:

1. **Find them.** Read visible DOM elements and their labels.
2. **Refer to them.** Give them IDs that are valid for the current page observation.
3. **Choose an action.** Ask the model which control should be used and what value to enter.
4. **Operate the control.** Click it or dispatch the right input events.
5. **Check the result.** Take a new observation after React and any API request have updated the page.

This is not the same as a chatbot that answers “I opened Customers.” The browser executor must actually click the Customers link, and the next observation should show that the route changed.

It is also not a pile of fixed commands such as:

```text
if the prompt contains "customers", navigate to /customers
```

Instead, the model gets the current page and decides what action makes sense. A few scripted decisions exist only in the deterministic test provider; they are not the production model planner.

## The components and their jobs

```text
User types or speaks
        │
        ▼
React AgentOverlay
        │  WebSocket: task + observation
        ▼
FastAPI agent service
        │  instruction + current UI description
        ▼
Gemini or OpenRouter
        │  one structured next action
        ▼
FastAPI validates and sends the action
        │  WebSocket: action
        ▼
Browser executor clicks/types/selects in SolarDesk
        │
        └── fresh observation, then repeat
```

### 1. SolarDesk's normal application

The application is built with React and TypeScript. React Router selects pages such as Customers, Installation Jobs, Technicians, and Reports. TanStack Query fetches and refreshes data. The existing frontend talks to a FastAPI REST API, which uses SQLAlchemy and SQLite.

That application continues to own its business behavior. For example, when the agent clicks **Save customer**, the normal React form submits the form and the normal customer API creates the record. The agent does not insert a row into SQLite.

### 2. The floating assistant panel

`frontend/src/agent/components/AgentOverlay.tsx` renders the assistant panel. It is included in the application layout, so navigating between SolarDesk routes does not remove it. The panel displays connection/task state, activity, errors, and confirmation requests. It can be minimized while its React component remains mounted.

`frontend/src/agent/hooks/useAgent.ts` manages the client-side task state. It opens the WebSocket, sends a task with the initial observation, handles backend messages, executes approved browser actions, and sends a fresh observation after an action.

### 3. The observation adapter: the browser's eyes

`frontend/src/agent/observation/domObserver.ts` reads the current web page. It collects information such as:

- Current route and page title
- Visible page text
- Visible buttons, links, inputs, textareas, dropdowns, tables, dialogs, and roles
- Accessible labels/names and current form values
- Dropdown options and element rectangles
- Validation errors and some loading indicators
- Viewport width and height

It avoids listing the assistant overlay itself, hidden controls, and password/hidden input values. Observation IDs, such as `element_12`, are temporary references for the current snapshot. After the page changes, the browser takes a new observation and the model should use IDs from that new snapshot.

This project gives the configured provider a DOM/text observation. It does **not** send a screenshot of the page to the model.

### 4. The WebSocket: the live conversation channel

The browser and FastAPI agent service communicate over a WebSocket at:

```text
ws://localhost:8000/api/agent/session
```

A WebSocket stays open so both sides can send messages during a task. It is more suitable than a single HTTP request for an interactive loop: the browser can send observations, and the backend can stream activity, actions, confirmation requests, and status changes.

Common message types in the SolarDesk implementation include:

- `task`: begin a task and include the user's instruction and first observation
- `activity`: show progress such as “Observing and deciding next action”
- `action`: send the next action for the browser to execute
- `observation`: send the new page state after an action
- `confirmation`: ask the user to approve a proposed step
- `confirm_reply`: send the user's approve/decline choice
- `cancel`: stop the task
- `status`: report running, waiting, completed, failed, or stopped

### 5. FastAPI: the agent's coordinator

The agent backend is in `backend/app/agent/`.

- `router.py` owns the HTTP health/status routes and the WebSocket message loop.
- `schemas.py` defines Pydantic types for observations and actions.
- `engine.py` selects a provider.
- `providers/gemini.py` calls Google's Gemini API.
- `providers/openrouter.py` calls the OpenRouter Chat Completions API and asks for a strict JSON Schema response.
- `prompts.py` explains the agent's role and allowed actions.
- `safety.py` checks proposed actions and targets.
- `session.py` holds task/session state.
- `adapters/freefall.py` is a placeholder for a possible future Freefall bridge. It does not currently connect to Freefall.

The backend is not the SolarDesk CRUD backend's replacement. It is an additional coordinator. The existing customer/job endpoints continue to be called by the existing frontend when the agent interacts with the UI.

### 6. The LLM provider: the reasoning service

The backend can use Google's Gemini API or OpenRouter. Gemini is accessed with Google's official Python `google-genai` SDK. OpenRouter is accessed through its OpenAI-compatible Chat Completions HTTP API. The provider is selected by `AGENT_PROVIDER`; the chosen API key is loaded by the backend from the root `.env` file. The key must not be sent to React or included in browser messages.

The selected provider receives:

- The user's instruction
- The latest observed SolarDesk page and element list
- A system prompt that describes the allowed action vocabulary and safety expectations

The provider returns one structured JSON action, for example:

```json
{
  "action": "click",
  "target_id": "element_12",
  "value": "",
  "description": "Open the Customers page",
  "requires_confirmation": false
}
```

The exact fields are checked against the backend's Pydantic `ActionDecision` model. A structured response is preferable to asking for free-form prose because the executor needs an action name and a valid target, not a paragraph that might be ambiguous.

### Why OpenRouter can plug into the same loop

The agent loop needs a model that can read text and return a small JSON action. It does not depend on a specific model vendor. The provider adapter hides the vendor-specific request details:

- Gemini uses Google's `google-genai` SDK and Gemini's structured-output settings.
- OpenRouter uses `POST https://openrouter.ai/api/v1/chat/completions`, with a system message, a user message containing the task/observation, and a strict JSON Schema response format.
- Both adapters return the same Python `ActionDecision` object. The rest of the session loop and browser executor can remain the same.

For the free option, `OPENROUTER_MODEL=openrouter/free` asks OpenRouter to choose from available free models that support the requested structured-output feature. The backend sets `provider.require_parameters=true` so the selected endpoint must support the requested format. OpenRouter documents this router as free-only; free capacity may nevertheless be rate-limited or temporarily unavailable. The actual provider/model used is returned by OpenRouter and appears in health status when the request succeeds.

The OpenRouter key is different from the Gemini key. Set `AGENT_PROVIDER=openrouter` and `OPENROUTER_API_KEY` in the root `.env`; keep the key on the server. Changing only a key while leaving `AGENT_PROVIDER=gemini` will continue to select Gemini.

The OpenRouter provider unit test uses a mock HTTP response. That verifies request formatting and response validation without spending credits, but a real OpenRouter key is needed to test an actual model call.

## The task loop, step by step

Suppose the user says:

> “Show me all pending installation jobs.”

### Step 1: Capture the starting page

The browser observes the dashboard. It sees the navigation links and page controls, and sends the observation with the instruction to the backend.

### Step 2: Ask the model for one next action

The backend sends the current observation and instruction to the selected model. The system prompt tells it to choose a single next action and not to assume the result of earlier actions.

At this point the model might choose to click the **Installation Jobs** navigation link. It does not need to know the application's database structure or call the jobs endpoint itself.

### Step 3: Validate and execute that action

The backend checks the returned action. The browser resolves its temporary element ID in the current DOM, scrolls the element into view, highlights it, and clicks it. React Router changes the route and the existing job page loads.

### Step 4: Observe the updated page

The browser takes a fresh observation. It may now see a **Status** dropdown with options including **Pending**.

### Step 5: Ask for the next action

The backend sends the new page observation to the model. It can now select Pending in the visible dropdown. The browser executor changes that dropdown using a `change` event, allowing React's normal `onChange` handler and TanStack Query to refresh the job list.

### Step 6: Verify the visible outcome

The browser observes the page again. The model can see that Pending is selected and the displayed jobs show Pending status, then return a `complete` decision. The assistant presents its response in the activity panel.

If the page did not change as expected, the next decision should be based on the new observation rather than the model claiming success.

## Example: creating a customer

The user might ask:

> “Create a customer named Demo Customer, email demo@example.com, phone 9999900000, address 101 Demo Street, city Nagpur, state Maharashtra.”

The agent should discover and fill the form through the UI:

1. Observe the page and locate the Customers link.
2. Navigate to Customers and observe that page.
3. Locate and click **Add customer**.
4. Observe the customer form and its required fields.
5. Fill each field by targeting the current observation's IDs.
6. Observe the completed form.
7. Ask for approval before saving.
8. After approval, click the form's **Save customer** button.
9. Observe the result and verify that the customer appears in the list.

When filling a React-controlled input, simply changing an element's JavaScript property may not update React state. The browser executor uses the browser's native value setter and dispatches bubbling `input` and `change` events so the application's normal React event handlers see the change.

The save still goes through SolarDesk's customer form and API. That is why the customer list refreshes in the normal way.

## Voice and typed instructions

Voice is an alternate way to provide the same instruction; it is not a second agent.

1. The user presses the microphone button.
2. The browser's Web Speech recognition feature listens for that short, user-started recording.
3. The recognized words are placed in the instruction field.
4. The user can review/edit the transcript.
5. The user presses Send.
6. The exact same task/WebSocket/observation/LLM/action flow as typed input begins.

This is push-to-talk, not continuous background recording. Browser support differs. Speech recognition may be processed by the browser vendor's speech service, rather than solely on the user's computer. Text input remains the fallback.

## What we learned from Freefall

Freefall was the open-source project we investigated as the preferred engine. We inspected its Python brain loop, server/session code, README, and protocol files in the local checkout:

- Repository: `https://github.com/walidboulanouar/freefall`
- Inspected commit: `67d375713405aab12cea4bc5eadab121d822af71`
- License: MIT
- Protocol: WebSocket at `ws://127.0.0.1:8765/v1/session`, with versioned JSON envelopes and message types for session creation, input, actions, safety, confirmation, and results

Freefall's documented client protocol is designed for a computer-use client that can supply frames/accessibility data and execute desktop input. SolarDesk needs a different client: it must stay within the browser and only operate SolarDesk's own DOM. The protocol is not a magic browser driver; a browser client would still have to translate Freefall messages into safe DOM actions and send fresh observations.

The macOS native app could not be installed in the available environment because of native toolchain compatibility, and we were instructed not to build it. We therefore inspected the Python/protocol side without attempting a native build.

The practical lessons we applied were:

- Keep a continuous feedback loop rather than creating a long click script in advance.
- Make observations and action references specific to the current page state.
- Separate the model's proposed action from the client's code that executes it.
- Include explicit stopping and confirmation concepts.
- Treat page content as untrusted input.
- Restrict the computer-use surface rather than allowing arbitrary commands.

### Important distinction: studied versus integrated

SolarDesk did **not** install or run the Freefall Python brain, and does not import Freefall's reasoning, planner, safety code, or WebSocket protocol package. No Freefall source was copied into SolarDesk. The `adapters/freefall.py` module is only a placeholder boundary.

The working implementation is a custom browser agent with Gemini and OpenRouter provider adapters. It was designed after studying Freefall's architecture and protocol, but it is not technically a Freefall-powered agent. This wording is important when explaining the product to another engineer.

## Safety: design goals versus current implementation

The intended safety model is:

- Stay in SolarDesk, not arbitrary websites.
- Allow only a small, typed set of browser actions.
- Use current observation IDs and reject stale/disabled targets.
- Let SolarDesk's own form validation run.
- Ask the user for missing information rather than inventing it.
- Ask before sensitive changes.
- Stop promptly when the user presses Stop.

There are meaningful safety mechanisms in the prompt, schema, browser action allowlist, and target validation. However, **do not treat the current confirmation logic as a complete security boundary**. In the current backend, the router enters the confirmation state when the selected model returns `action="confirm"`. The validator can set `requires_confirmation` for some risky-looking buttons, but the router does not currently turn that flag by itself into a confirmation dialog. That means confirmation is partly prompt-dependent. A robust next improvement is to have the backend enforce confirmation for every classified write/delete/bulk action regardless of what the model returns.

The project has no authentication or RBAC; the agent is not meant to replace those controls. Before using it for sensitive or production records, harden and test the confirmation gate and session isolation.

## What the agent cannot currently do

- It cannot see the whole desktop or move the operating-system pointer.
- It does not send screenshots to the selected model provider.
- It should not execute shell commands, arbitrary JavaScript, or external-site navigation.
- It cannot directly write to SQLite through the agent module.
- It cannot guarantee that a free AI service is always available.
- Changing only the API key does not switch providers. OpenRouter is now supported through its own adapter; another LLM still needs a compatible provider adapter and configuration.
- The Freefall adapter is not an active integration.

## How to run and check it

From the project root:

```bash
./scripts/start-dev.sh
```

Then open `http://localhost:5173`. The backend is at `http://localhost:8000`.

Useful agent endpoints:

- `GET http://localhost:8000/api/agent/status` — configured provider/status information
- `GET http://localhost:8000/api/agent/health` — performs a provider check and may make a small model request
- `WS ws://localhost:8000/api/agent/session` — interactive agent channel

For OpenRouter's free-model router, configure the root `.env`:

```env
AGENT_PROVIDER=openrouter
OPENROUTER_API_KEY=<local secret>
OPENROUTER_MODEL=openrouter/free
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
AGENT_MAX_STEPS=25
AGENT_TIMEOUT_SECONDS=180
```

Create a key at https://openrouter.ai/settings/keys. The `openrouter/free` router selects from available free models that support the requested structured output, as described in [OpenRouter's Free Models Router docs](https://openrouter.ai/docs/guides/routing/routers/free-router). Free models can be rate-limited or temporarily unavailable. The task text and DOM observation are sent to OpenRouter and its selected model service, so avoid sending data you should not share with that provider.

Keep the API key on the backend. Do not put it in React variables, commit it, or paste it into chat. Gemini is still available using `AGENT_PROVIDER=gemini`, `GEMINI_API_KEY`, and `AGENT_MODEL`.

## How we tested it

It is useful to distinguish three different kinds of evidence:

### Offline backend tests

The backend suite exercises existing API behavior plus agent schema, health, WebSocket paths, and mocked OpenRouter provider requests. The latest run for this guide was **12 passed**.

### Frontend build and scripted browser test

The frontend TypeScript/production build passed, and a Playwright overlay test passed using a deterministic provider. The deterministic provider is scripted for test scenarios. It verifies that the application and agent communication path work; it does not prove that an LLM understands instructions.

### Real Gemini browser checks

Real Gemini was used in the browser for navigation to Customers, filtering jobs to Pending, filling and confirming a fictional customer, opening Reports/exporting CSV, and cancellation. The newly created fictional customer was verified. Later, the configured Gemini project ran out of prepayment credits and returned `402 RESOURCE_EXHAUSTED`. OpenRouter has provider unit tests with mocked HTTP responses, but live OpenRouter browser tests still require a configured OpenRouter key.

## Glossary for new engineers

- **Agent:** A loop that uses a model to choose and perform actions toward a user goal.
- **LLM:** Large language model; here the configured Gemini or OpenRouter model interprets instructions and chooses one action.
- **Observation:** A snapshot of useful current UI information, such as route, page text, and element descriptions.
- **Action:** A typed instruction such as click, type, select, wait, ask, or complete.
- **Structured output:** Model output constrained to a known JSON shape rather than free-form prose.
- **DOM:** The browser's tree representation of the current web page and its controls.
- **React-controlled input:** An input whose value is managed by React state and event handlers.
- **WebSocket:** A persistent two-way connection used here to exchange task updates, observations, and actions.
- **Provider:** The code that speaks a particular model vendor's API. Select Gemini or OpenRouter with `AGENT_PROVIDER`.
- **Adapter:** A boundary that allows one provider or engine to be replaced without rewriting the rest of the app.
- **Stale target:** An old element ID that no longer refers to an element in the latest observed page.
- **Deterministic provider:** A scripted test provider. It is useful for reproducible checks but is not intelligent.
- **Freefall:** The open-source desktop agent studied as a possible engine; it is not the active SolarDesk engine.

## A concise answer for a project discussion

> “SolarDesk's AI is a browser-scoped, iterative agent. The React client observes the current SolarDesk DOM and sends the user's text instruction plus that observation over WebSocket to a FastAPI agent service. The configured Gemini or OpenRouter adapter returns one typed JSON action at a time. We validate the action and execute it through visible browser controls, then capture a new observation and repeat. This keeps the existing React forms, REST APIs, validation, and database flow intact. We studied Freefall's Python brain and protocol to learn about iterative planning, observations, action boundaries, and safety, but we did not run or embed Freefall; the current engine is our own browser implementation.”

## Suggested next engineering improvements

1. Enforce confirmation in backend code for all writes/deletes/bulk changes, not only through the model prompt.
2. Add tests proving unconfirmed risky actions cannot execute.
3. Make task/session ownership and one-active-task behavior explicit and test concurrent WebSocket sessions.
4. Improve visible provider and speech-recognition error reporting.
5. Add stronger target/route restrictions and test navigation edge cases.
6. Add further provider adapters only when another model provider is selected.
7. Consider application-scoped screenshot input only if it adds clear value; keep the browser-only boundary.
8. If pursuing Freefall, implement a real browser protocol bridge and map every incoming command through the same SolarDesk action allowlist and confirmation policy.

## Related project documents

- `FREEFALL_AND_TECHNICAL_OVERVIEW.md` — Freefall research and product architecture summary
- `docs/agent-architecture.md` — agent components and loop
- `docs/agent-setup.md` — setup and voice notes
- `docs/agent-testing.md` — offline and real-model test details
