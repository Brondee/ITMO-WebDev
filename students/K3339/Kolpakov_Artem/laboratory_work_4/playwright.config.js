import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: false,
  workers: 1,
  timeout: 30000,
  reporter: 'list',
  use: {
    actionTimeout: 10000,
    baseURL: 'http://127.0.0.1:15173',
    viewport: { width: 1440, height: 1000 },
    channel: process.env.PLAYWRIGHT_CHANNEL || 'chromium',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  webServer: [
    {
      command: `${process.env.LAB3_PYTHON || '../laboratory_work_3/.venv/bin/python'} scripts/e2e_server.py`,
      url: 'http://127.0.0.1:18000/api/docs/',
      reuseExistingServer: false,
      timeout: 60000,
    },
    {
      command: 'npx vite --host 127.0.0.1 --port 15173 --strictPort',
      url: 'http://127.0.0.1:15173',
      env: { VITE_API_URL: 'http://127.0.0.1:18000' },
      reuseExistingServer: false,
    },
  ],
})
