import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './tests',
  timeout: 30000,
  use: { baseURL: 'http://127.0.0.1:5173', headless: true },
  webServer: [
    { command: '~/.local/bin/uv run uvicorn app.main:app --host 127.0.0.1 --port 8000', cwd: '../backend', port: 8000, reuseExistingServer: true, env: { AGENT_PROVIDER: 'deterministic' } },
    { command: 'npm run dev -- --host 127.0.0.1', port: 5173, reuseExistingServer: true }
  ]
})
