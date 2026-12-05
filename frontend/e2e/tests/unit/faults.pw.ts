import { expect, test } from '@playwright/test'
import { cut, flapping, lostReplies, makeFault, measured } from '../../lib/faults'
import { Toxiproxy, ToxiproxyError } from '../../lib/toxiproxy'
import { fakeToxiproxy } from './fakeToxiproxy'

let fake: Awaited<ReturnType<typeof fakeToxiproxy>>
let tp: Toxiproxy
test.beforeEach(async () => {
  fake = await fakeToxiproxy()
  tp = new Toxiproxy(fake.url)
})
test.afterEach(async () => fake.close())

const brief = () => fake.calls.map((c) => `${c.method} ${c.path}`)

test('client: populate sends the proxy list as JSON', async () => {
  await tp.populate([{ name: 'twen-api', listen: '0.0.0.0:18000', upstream: 'api:8000' }])
  expect(fake.calls[0]).toEqual({ method: 'POST', path: '/populate', body: [{ name: 'twen-api', listen: '0.0.0.0:18000', upstream: 'api:8000' }] })
})

test('client: an error from Toxiproxy is thrown with its status, not swallowed', async () => {
  const err = (await tp.disable('missing').catch((e: unknown) => e)) as ToxiproxyError
  expect(err).toBeInstanceOf(ToxiproxyError)
  expect(err.status).toBe(404)
})

test('client: adding the same toxic twice fails loudly (409)', async () => {
  const t = { name: 'x', type: 'latency' as const, attributes: { latency: 1 } }
  await tp.addToxic('twen-api', t)
  await expect(tp.addToxic('twen-api', t)).rejects.toMatchObject({ status: 409 })
})

test('cut: disables the proxy, and stop resets everything', async () => {
  const f = cut(tp)
  await f.start()
  expect(fake.calls[0]).toEqual({ method: 'POST', path: '/proxies/twen-api', body: { enabled: false } })
  await f.stop()
  expect(brief()).toEqual(['POST /proxies/twen-api', 'POST /reset'])
})

test('lost replies: reset_peer on the reply stream only, so the request still reaches the API', async () => {
  const f = lostReplies(tp)
  await f.start()
  expect(fake.calls[0].body).toEqual({ name: 'lost-replies', type: 'reset_peer', stream: 'downstream', toxicity: 1, attributes: { timeout: 0 } })
  await f.stop()
  expect(fake.toxics.size).toBe(0)
})

test('flapping: goes down, then up, then down again, and stop leaves the link healthy', async () => {
  const f = flapping(tp, { upMs: 40, downMs: 40 })
  await f.start()
  await new Promise((r) => setTimeout(r, 150))
  await f.stop()
  const bodies = fake.calls.filter((c) => c.path === '/proxies/twen-api').map((c) => (c.body as { enabled: boolean }).enabled)
  expect(bodies.slice(0, 3)).toEqual([false, true, false])
  expect(brief().at(-1)).toBe('POST /reset')
})

test('flapping: starting twice is refused', async () => {
  const f = flapping(tp, { upMs: 1000, downMs: 1000 })
  await f.start()
  await expect(f.start()).rejects.toThrow('already started')
  await f.stop()
})

test('flapping: stop works even if called straight after start', async () => {
  const f = flapping(tp, { upMs: 10_000, downMs: 10_000 })
  await f.start()
  const t0 = Date.now()
  await f.stop()
  expect(Date.now() - t0).toBeLessThan(1000)
})

test('measured: a failed slot takes the link down; a working one brings it back with half the round trip each way', async () => {
  const f = measured(
    tp,
    [
      { ok: true, rttMs: 300, durationMs: 30 },
      { ok: false, rttMs: 0, durationMs: 30 },
      { ok: true, rttMs: 101, durationMs: 30 },
    ],
  )
  await f.start()
  await new Promise((r) => setTimeout(r, 75))
  await f.stop()
  const c = fake.calls
  expect(c[0].body).toMatchObject({ name: 'rtt-up', stream: 'upstream', attributes: { latency: 150 } })
  expect(c[1].body).toMatchObject({ name: 'rtt-down', stream: 'downstream', attributes: { latency: 150 } })
  expect(c[2]).toEqual({ method: 'POST', path: '/proxies/twen-api', body: { enabled: false } })
  expect(c[3]).toEqual({ method: 'POST', path: '/proxies/twen-api', body: { enabled: true } })
  expect(c[4]).toMatchObject({ path: '/proxies/twen-api/toxics/rtt-up', body: { attributes: { latency: 51 } } })
  expect(brief().at(-1)).toBe('POST /reset')
})

test('measured: refuses an empty trace, and makeFault asks for one', () => {
  expect(() => measured(tp, [])).toThrow('at least one')
  expect(() => makeFault('measured', tp)).toThrow('TWEN_TRACE')
})

test('measured: starts at the row given by startAt (wrapping), so runs sample the whole day', async () => {
  const slots = [
    { ok: true, rttMs: 100, durationMs: 1000 },
    { ok: true, rttMs: 200, durationMs: 1000 },
    { ok: true, rttMs: 300, durationMs: 1000 },
  ]
  const f = measured(tp, slots, { startAt: 3 * 1_000_000 + 2 }) // a big seed: 3,000,002 % 3 = 2
  await f.start()
  await new Promise((r) => setTimeout(r, 30))
  await f.stop()
  expect(fake.calls[0].body).toMatchObject({ name: 'rtt-up', attributes: { latency: 150 } })
})
