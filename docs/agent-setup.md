# Agent Setup

## Offline setup
```bash
cd solardesk
./scripts/start-dev.sh
```

Frontend: `http://localhost:5173`
Backend: `http://localhost:8000`

## OpenRouter free model configuration

Create an OpenRouter API key at https://openrouter.ai/settings/keys. Browse currently free models at https://openrouter.ai/models?pricing=free. The default `openrouter/free` router chooses an available free model and filters for required capabilities such as structured outputs. Free models can be rate-limited or temporarily unavailable.

Edit `/Users/piyushrahangdale/Desktop/solardesk/.env` and set:

```env
AGENT_ENGINE=auto
AGENT_PROVIDER=openrouter
OPENROUTER_API_KEY=<your OpenRouter key>
OPENROUTER_MODEL=openrouter/free
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
AGENT_MAX_STEPS=25
AGENT_TIMEOUT_SECONDS=180
```

Keep the key only in this backend environment file; do not put it in source, logs, the frontend, or chat. Restart the backend after editing `.env`, then check `http://localhost:8000/api/agent/health`. The health check makes a small provider request.

Gemini remains available by setting `AGENT_PROVIDER=gemini`, `GEMINI_API_KEY`, and `AGENT_MODEL`.

## Data sent to the provider

The backend sends the task instruction and current SolarDesk DOM observation to the selected provider. Observations can contain visible record text and ordinary form values. Do not use the agent with information you are not comfortable sending to your configured provider and its selected model service. The current implementation does not send screenshots.

## Voice input
Chrome and Edge expose the browser Web Speech API. Speech may be processed externally by the browser provider. Firefox/Safari support may vary. Text input remains available.
