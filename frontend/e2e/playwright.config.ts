// Playwright for the offline board experiment (#92). Three projects:
//   unit        the harness's own pieces (Toxiproxy client, faults, trace, grid). No browser, no board.
//   smoke       the harness driving the real board build. Works today against the mock API.
//   experiment  the core grid through Toxiproxy against the real backend. Skips itself until that exists.
import { defineConfig, devices } from '@playwright/test'
import { ablationEnv, type AblationId } from './lib/grid'

const unitOnly = process.argv.some((a) => a === '--project=unit') || process.argv.join(' ').includes('--project unit')

/** The board's source. Defaults to this repo's frontend; point it at another checkout to test a branch. */
const boardDir = process.env.TWEN_BOARD_DIR ?? '..'
const port = Number(process.env.TWEN_BOARD_PORT ?? 4173)
/**
 * The board calls `/api/...` on its own server (VITE_API_BASE_URL=/api, #18, PR #97), and Vite's preview server (which inherits server.proxy) passes
 * that on to TWEN_API_TARGET. We point that at Toxiproxy's listen port, not the API itself. The backend
 * has no CORS, so the browser can't call Toxiproxy directly.
 */
const apiViaProxy = process.env.TWEN_API_VIA_PROXY ?? 'http://localhost:18000'
const ablation = process.env.TWEN_ABLATION as AblationId | undefined

export default defineConfig({
  testDir: './tests',
  // .pw.ts, not .test.ts: the board's Vitest picks up every *.test.ts and *.spec.ts under frontend/.
  testMatch: '**/*.pw.ts',
  outputDir: './test-results',
  // Runs share one board build and, in the experiment, one database per stack: one at a time per stack.
  // Several stacks in parallel overnight means several harness processes, each with its own ports.
  workers: 1,
  fullyParallel: false,
  retries: 0, // a retry would hide exactly the failures the experiment counts
  reporter: [['list'], ['json', { outputFile: 'test-results/report.json' }]],
  use: {
    baseURL: `http://localhost:${port}`,
    trace: 'off',
    timezoneId: 'Africa/Accra', // the clinic's clock: midnight (S4) is Accra midnight
  },
  projects: [
    { name: 'unit', testDir: './tests/unit' },
    { name: 'smoke', testDir: './tests/smoke', use: { ...devices['Desktop Chrome'] } },
    { name: 'experiment', testDir: './tests/experiment', timeout: Number(process.env.TWEN_TEST_TIMEOUT_MIN ?? 15) * 60_000, use: { ...devices['Desktop Chrome'] } },
  ],
  webServer: unitOnly
    ? undefined
    : {
        // Build then preview: the experiment tests what ships, including the service worker (#83).
        command: `npm --prefix ${boardDir} run build && npm --prefix ${boardDir} run preview -- --port ${port} --strictPort`,
        url: `http://localhost:${port}`,
        reuseExistingServer: !process.env.CI,
        timeout: 180_000,
        env: {
          VITE_API_BASE_URL: '/api',
          TWEN_API_TARGET: apiViaProxy,
          ...(process.env.TWEN_STAFF_TOKEN ? { VITE_STAFF_TOKEN: process.env.TWEN_STAFF_TOKEN } : {}),
          ...ablationEnv(ablation),
        },
      },
})
