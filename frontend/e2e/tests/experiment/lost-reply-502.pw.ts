// A lost reply reaches the board as a 502 from its own server's /api proxy (Toxiproxy resets the
// connection behind it). The board must keep that tap pending and resend it with the same key, never
// move it to "Couldn't apply" (decision #80: only 5xx, no network, 401 and 403 stay pending).
// If a change to the outbox ever turned lost replies into conflicts, this test fails.
// Needs the HTTP board (#97) and the real backend; no Toxiproxy (the 502 is made by Playwright).
import { expect, test } from '@playwright/test'
import { Board } from '../../lib/board'
import { env, isTwenHealth } from '../../lib/stack'

test('a 502 keeps the tap pending, then it is resent once with the same key', async ({ context }) => {
  const health = env.apiDirect ? await fetch(new URL('/health', env.apiDirect)).then((r) => r.json(), () => null) : null
  test.skip(!isTwenHealth(health), 'needs the real backend (TWEN_API_URL)')

  const apiCalls: { url: string; key: string | null }[] = []
  context.on('request', (r) => {
    if (new URL(r.url()).pathname.startsWith('/api/')) apiCalls.push({ url: r.url(), key: r.headers()['idempotency-key'] ?? null })
  })
  const board = await Board.open(context)
  test.skip(apiCalls.length === 0, 'the board was built without VITE_API_BASE_URL: it is on the mock API (#18)')

  const [code] = await board.codesWith('Check in')
  expect(code, 'the seeded queue has someone to check in').toBeTruthy()

  // Answer every check-in with a 502 until we stop it.
  let failed = 0
  await context.route('**/api/tickets/*/arrived', (route) => {
    failed++
    return route.fulfill({ status: 502, contentType: 'text/plain', body: 'Bad Gateway' })
  })
  await board.checkIn(code)
  await expect.poll(() => failed).toBeGreaterThan(0)
  expect(await board.outboxSize(), 'the tap is still waiting to send').toBe(1)
  await expect(board.page.getByRole('heading', { name: 'Couldn’t apply after the outage' })).toHaveCount(0)

  await context.unroute('**/api/tickets/*/arrived')
  await board.waitForEmptyOutbox(60_000)
  await expect(board.page.getByRole('heading', { name: 'Couldn’t apply after the outage' })).toHaveCount(0)

  const [tap] = await board.collect()
  const sends = apiCalls.filter((c) => c.url.includes('/arrived'))
  expect(sends.length).toBeGreaterThan(1) // the 502'd one, and the resend
  expect(new Set(sends.map((c) => c.key))).toEqual(new Set([tap.key])) // same key every time
})
