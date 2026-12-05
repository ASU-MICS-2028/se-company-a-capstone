// @vitest-environment node
// Integration test (#18): the real HTTP client against the real backend and database. No mock.
// It runs only when a backend is up, so `npm test` on a laptop without one still passes:
//
//   TWEN_API_URL=http://localhost:8000 TWEN_STAFF_TOKEN=<seeded token> npx vitest run backend.integration
//
// scripts/demo.sh starts everything and runs it; CI runs it in the "integration" job.
import { describe, expect, it } from 'vitest'
import { createHttpApi } from '../http'
import { ApiError } from '../types'

const url = process.env.TWEN_API_URL
const token = process.env.TWEN_STAFF_TOKEN
const CLINIC = process.env.TWEN_CLINIC_ID ?? 'demo-opd'

// A fresh number per run: the backend allows one active ticket per phone, and 5 joins per phone an hour.
const phone = () => `+23324${String(Math.floor(Math.random() * 1e7)).padStart(7, '0')}`
const key = () => crypto.randomUUID()
const minutesAgo = (m: number) => new Date(Date.now() - m * 60_000).toISOString()

describe.skipIf(!url || !token)('the board and the patient page against the real backend', () => {
  const api = createHttpApi({ baseUrl: url ?? '', staffToken: () => token })

  it('runs the core story: join on the web, check in, call, done', async () => {
    const joined = await api.joinFromWeb(CLINIC, { phone: phone(), travelBand: '15_30', language: 'en' }, key())
    expect(joined.status).toBe('waiting')
    expect(await api.getWebTicket(joined.id)).toMatchObject({ id: joined.id, code: joined.code })

    const line = await api.getQueue(CLINIC)
    const onBoard = line.tickets.find((t) => t.id === joined.id)
    expect(onBoard?.channel).toBe('web')
    expect(onBoard?.phoneMasked).not.toContain('000') // masked, never the full number

    const arriveKey = key()
    const arrived = await api.markArrived(joined.id, arriveKey)
    expect(arrived.status).toBe('arrived')
    // The same tap sent twice (a retry on a weak network) is answered once, not refused.
    expect(await api.markArrived(joined.id, arriveKey)).toEqual(arrived)

    // Call next takes the first person who is here. Others may be here from earlier runs, so call until ours.
    let called = await api.callNext(CLINIC, key())
    while (called && called.id !== joined.id) {
      await api.markSeen(called.id, key())
      called = await api.callNext(CLINIC, key())
    }
    expect(called?.status).toBe('called')

    const done = await api.markSeen(joined.id, key())
    expect(done.status).toBe('seen')
    expect((await api.getWebTicket(joined.id)).status).toBe('seen')

    // The backend answers at most 100 events a page, so read on from the last seq, as the board does.
    const events = []
    for (let page = await api.listEvents(CLINIC, 0); page.length; page = await api.listEvents(CLINIC, page[page.length - 1].seq))
      events.push(...page)
    const ours = events.filter((e) => e.ticketId === joined.id).map((e) => e.type)
    expect(ours).toEqual(expect.arrayContaining(['joined', 'arrived', 'called', 'seen']))
  })

  it('answers 204 (null) when nobody is waiting to be called', async () => {
    // Clear anyone left "arrived" by earlier runs, then the next call has nobody.
    for (let t = await api.callNext(CLINIC, key()); t; t = await api.callNext(CLINIC, key())) await api.markSeen(t.id, key())
    expect(await api.callNext(CLINIC, key())).toBeNull()
  })

  it('refuses a second web ticket for the same phone, and a move the ticket cannot make', async () => {
    const p = phone()
    const first = await api.joinFromWeb(CLINIC, { phone: p, travelBand: 'under_15', language: 'en' }, key())
    const again = await api.joinFromWeb(CLINIC, { phone: p, travelBand: 'under_15', language: 'en' }, key()).catch((e) => e)
    expect(again).toBeInstanceOf(ApiError)
    expect(again.status).toBe(409)

    const seenTooEarly = await api.markSeen(first.id, key()).catch((e) => e)
    expect(seenTooEarly).toBeInstanceOf(ApiError)
    expect(seenTooEarly.status).toBe(409)
    await api.cancelTicket(first.id, key())
  })

  it('replays offline taps with their real time, and refuses a time in the future', async () => {
    const walkIn = await api.createTicket(CLINIC, { language: 'en', waitOffSite: false }, key(), minutesAgo(10))
    const arrived = await api.markArrived(walkIn.id, key(), minutesAgo(8))
    expect(arrived.status).toBe('arrived')
    expect(Date.parse(arrived.arrivedAt!)).toBeLessThan(Date.now() - 7 * 60_000)

    const future = await api.callTicket(walkIn.id, key(), new Date(Date.now() + 10 * 60_000).toISOString()).catch((e) => e)
    expect(future).toBeInstanceOf(ApiError)
    expect(future.status).toBe(422)

    // POST /tickets/{id}/call calls THIS ticket, even if others arrived first.
    expect((await api.callTicket(walkIn.id, key(), minutesAgo(5))).status).toBe('called')
    await api.markSeen(walkIn.id, key(), minutesAgo(1))
  })

  it('takes a walk-in numbered offline once, and refuses its number for another ticket', async () => {
    const queue = await api.getQueue(CLINIC, ['waiting', 'notified', 'arrived', 'called', 'seen', 'no_show', 'cancelled'])
    const used = new Set(queue.tickets.map((t) => t.code))
    const n = Array.from({ length: 99 }, (_, i) => 901 + i).find((c) => !used.has(`B-${c}`))
    if (!n) return // every offline number is used today; nothing left to test with
    const id = crypto.randomUUID()
    const first = await api.createTicket(CLINIC, { language: 'en', waitOffSite: false, id, code: `B-${n}` }, key(), minutesAgo(3))
    expect(first.code).toBe(`B-${n}`)
    // The board resends it after an outage with the same id: the same ticket comes back.
    expect((await api.createTicket(CLINIC, { language: 'en', waitOffSite: false, id, code: `B-${n}` }, key(), minutesAgo(3))).id).toBe(id)

    const clash = await api.createTicket(CLINIC, { language: 'en', waitOffSite: false, id: crypto.randomUUID(), code: `B-${n}` }, key()).catch((e) => e)
    expect(clash).toBeInstanceOf(ApiError)
    expect(clash.problem.type).toBe('urn:twen:problem:code-taken')
    await api.cancelTicket(id, key())
  })

  // Found 5 Dec in this PR: the board gives every walk-in its own id, online too (decision #77), so it can find
  // the ticket after a refresh. Contract v0.2.1 (#80, 2ef3713) now takes the id without a code; the cloud numbers it.
  it('takes an online walk-in that carries the board\'s own id, once', async () => {
    const id = crypto.randomUUID()
    const walkIn = await api.createTicket(CLINIC, { language: 'en', waitOffSite: false, id }, key())
    expect(walkIn.id).toBe(id)
    expect(Number(walkIn.code.slice(-3))).toBeLessThanOrEqual(900) // the cloud's numbers, not the offline block
    // Resent after a lost reply with a new key, the same id gives the same ticket, not a second one.
    expect((await api.createTicket(CLINIC, { language: 'en', waitOffSite: false, id }, key())).code).toBe(walkIn.code)
    await api.cancelTicket(id, key())
  })

  it('accepts the front desk board\'s pending count on the poll', async () => {
    expect(Array.isArray(await api.listEvents(CLINIC, 0, 0))).toBe(true)
  })

  it('says 401 for a wrong token, which the board shows as "Sign in again"', async () => {
    const stranger = createHttpApi({ baseUrl: url ?? '', staffToken: () => 'not-a-real-token' })
    const error = await stranger.getQueue(CLINIC).catch((e) => e)
    expect(error).toBeInstanceOf(ApiError)
    expect(error.status).toBe(401)
  })

  it('fails with a TypeError (no connection) when the backend cannot be reached', async () => {
    const nowhere = createHttpApi({ baseUrl: 'http://127.0.0.1:9', staffToken: () => token })
    await expect(nowhere.getQueue(CLINIC)).rejects.toBeInstanceOf(TypeError)
  })
})
