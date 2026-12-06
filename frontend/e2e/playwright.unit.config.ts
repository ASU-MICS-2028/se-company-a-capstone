// The harness's own unit tests: no browser, no board, no Toxiproxy. `npm run test:unit`.
import { defineConfig } from '@playwright/test'

export default defineConfig({ testDir: './tests/unit', testMatch: '**/*.pw.ts', reporter: 'list', workers: 1 })
