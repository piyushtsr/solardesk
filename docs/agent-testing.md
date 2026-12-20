# Agent Testing

## Offline tests
```bash
cd backend
~/.local/bin/uv run pytest -q

cd ../frontend
npm run build
npx playwright test
```

Set `AGENT_PROVIDER=deterministic` for the offline loop provider. The deterministic provider is test-only and does not validate LLM behavior.

## Real Gemini test results

Validated with `gemini-3.5-flash-lite` after provider configuration:

- Navigation: passed — opened Customers.
- Pending filtering: passed — opened Installation Jobs and selected Pending.
- Customer form: passed — filled a fictional customer form.
- Customer creation: passed — requested confirmation, then created and verified `Demo Customer`.
- Reports: passed — opened Reports and initiated CSV export.
- Cancellation: passed — Stop prevented `Cancel Test` from being created.
- The initial provider model identifier was retired for new users; the service returned the supported replacement `gemini-3.5-flash-lite`, which is now configured.

## Real Gemini tests
After configuring `.env`, restart the backend and verify:

```bash
curl http://localhost:8000/api/agent/health
```

Then run navigation, filtering, form, confirmation, checklist, report-export, and cancellation tasks in the browser. Document actual outcomes; scripted tests are not evidence that Gemini works.
