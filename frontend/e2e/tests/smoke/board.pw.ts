// Smoke: the harness can drive the real board build and read back what staff did.
// Runs today against the board's mock API (no backend, no Toxiproxy). With the offline board (#78 and
// later) it also checks the tap log and the outbox through a browser-level outage and a reload.
import { expect, test } from '@playwright/test'
import { Board } from '../../lib/board'
import { rng } from '../../lib/grid'
import { buildOracleLog } from '../../lib/oracleLog'
import { tapActions } from '../../lib/script'

test('drives the board: check in, call next, mark done', async ({ context }) => {
  const board = await Board.open(context)
  const [first] = await board.codesWith('Check in')
  expect(first, 'the demo queue has someone to check in').toBeTruthy()
  await board.checkIn(first)
  const called = await board.callNext()
  expect(called).toMatch(/^[A-Z]-\d{3}$/)
  await board.markDone(called!)
  await expect(board.page.getByRole('button', { name: `Mark done ${called}` })).toHaveCount(0)
  expect(board.intended.map((i) => i.action)).toEqual(['arrived', 'call', 'seen'])

  // With the offline board, every tap is in the outbox log once, with its own key.
  if ((await board.outboxSize()) !== null) {
    await board.waitForEmptyOutbox(10_000)
    const taps = await board.collect()
    expect(taps.map((t) => t.action)).toEqual(['arrived', 'call', 'seen'])
    expect(new Set(taps.map((t) => t.key)).size).toBe(3)
    // The board's saved commands agree with the harness's taps: ticket, action, and time within 1 s.
    expect(buildOracleLog(board.intended, board.log.taps).mismatches).toEqual([])
  }
})

test('the seeded nurse repeats the same taps on the same starting queue', async ({ browser }) => {
  const run = async () => {
    const context = await browser.newContext()
    const board = await Board.open(context)
    await tapActions(board, 12, rng(7), { gapMs: 0 })
    await context.close()
    return board.intended.map((i) => `${i.action}:${i.code}`)
  }
  const a = await run()
  const b = await run()
  expect(a.length).toBeGreaterThan(5)
  expect(b).toEqual(a)
})

test('offline board: taps are kept through an outage and a reload, then sent once (needs #78, #83)', async ({ context }) => {
  const board = await Board.open(context)
  test.skip((await board.outboxSize()) === null, 'this board build has no outbox yet (#78 not merged)')

  await context.setOffline(true)
  const codes = (await board.codesWith('Check in')).slice(0, 3)
  for (const c of codes) await board.checkIn(c)
  expect(await board.outboxSize()).toBe(codes.length)

  await board.reload() // S5: the page opens offline and the outbox survives
  expect(await board.outboxSize()).toBe(codes.length)

  await context.setOffline(false)
  const ms = await board.waitForEmptyOutbox(30_000)
  test.info().annotations.push({ type: 'catch-up ms', description: String(ms) })
  await board.collect()
  expect(board.log.taps.map((t) => t.code)).toEqual(codes)
  expect(new Set(board.log.taps.map((t) => t.key)).size).toBe(codes.length)
  expect(buildOracleLog(board.intended, board.log.taps).mismatches).toEqual([])
})
