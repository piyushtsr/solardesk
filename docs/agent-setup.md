# Agent Setup

## Offline setup
```bash
cd solardesk
./scripts/start-dev.sh
```

Frontend: `http://localhost:5173`
Backend: `http://localhost:8000`

## Gemini configuration
Copy or edit the root environment file:

`/Users/piyushrahangdale/Desktop/solardesk/.env`

Do not paste the key into source, logs, or the frontend. Configure:

```env
AGENT_ENGINE=auto
AGENT_PROVIDER=gemini
GEMINI_API_KEY=<your key>
AGENT_MODEL=gemini-3.5-flash-lite
AGENT_MAX_STEPS=25
AGENT_TIMEOUT_SECONDS=180
FREEFALL_BRAIN_URL=ws://127.0.0.1:8765/v1/session
```

Obtain a key only at https://aistudio.google.com/apikey.

## Voice input
Chrome and Edge expose the browser Web Speech API. Speech may be processed externally by the browser provider. Firefox/Safari support may vary. Text input remains available.
