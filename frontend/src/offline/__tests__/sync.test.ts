// The sync engine: actions are saved, shown at once, sent in order, and never happen twice.
import 'fake-indexeddb/auto'
import type { TwenApi } from '../../api/client'
import { createHttpApi } from '../../api/http'
import { createMockApi } from '../../api/mock'
import { ApiError } from '../../api/types'
import type { Command } from '../commands'
import { failWhenOffline } from '../failWhenOffline'
import { indexedDbStore, memoryStore } from '../store'
import { BoardSync, FROM_YESTERDAY, NOT_SENT } from '../sync'

const NOW = Date.parse('2026-11-30T10:00:00Z')
let clock = NOW
const now = () => clock

/** A mock API with a switch for the connection, like ticking "Offline" in the browser. */
function setup(store = memoryStore()) {
  const server = createMockApi({ delayMs: 0, now })
  const net = { up: true }
  const api = failWhenOffline(server, () => net.up)
  const sync = new BoardSync(api, store, 'demo-opd', now)
  return { server, net, api, sync, store }
}

let n = 0
const at = () => new Date(clock).toISOString()
const act = (kind: Exclude<Command['kind'], 'override' | 'create'>, ticketId: string, code: string): Command => ({ kind, ticketId, code, key: `key-${++n}`, occurredAt: at() })

async function ready(s: ReturnType<typeof setup>) {
  await s.sync.refresh()
  const byCode = (code: string) => s.sync.current.tickets.find((t) => t.code === code)!
  return byCode
}

const serverStatus = async (server: TwenApi, code: string) =>
  (await server.getQueue('demo-opd', ['waiting', 'notified', 'arrived', 'called', 'seen', 'no_show', 'cancelled'])).tickets.find((t) => t.code === code)!.status

beforeEach(() => {
  clock = NOW
})

describe('online', () => {
  it('sends an action at once and keeps the local copy in step', async () => {
    const s = setup()
    const t = await ready(s)
    const out = await s.sync.perform(act('arrived', t('B-011').id, 'B-011'))
    expect(out).toEqual({ kind: 'sent' })
    expect(s.sync.current.outbox).toHaveLength(0)
    expect(t('B-011').status).toBe('arrived')
    expect(await serverStatus(s.server, 'B-011')).toBe('arrived')
  })

  it('shows a refusal there and then, and does not list it as an outage problem', async () => {
    const s = setup()
    const t = await ready(s)
    const out = await s.sync.perform(act('seen', t('B-011').id, 'B-011')) // not at the desk
    expect(out.kind).toBe('refused')
    expect(s.sync.current.refusals).toHaveLength(0)
    expect(t('B-011').status).toBe('waiting') // the local change is undone
  })
})

describe('offline', () => {
  it('keeps working: the action shows at once and waits in the outbox', async () => {
    const s = setup()
    const t = await ready(s)
    s.net.up = false
    const out = await s.sync.perform(act('arrived', t('B-011').id, 'B-011'))
    expect(out).toEqual({ kind: 'saved' })
    expect(s.sync.current.online).toBe(false)
    expect(s.sync.current.offlineSince).toBe(at())
    expect(t('B-011').status).toBe('arrived')
    expect(await serverStatus(s.server, 'B-011')).toBe('waiting') // the API hasn't heard yet
  })

  it('a request that never answers times out: the tap stays in the outbox with its key, board offline (#124)', async () => {
    const server = createMockApi({ delayMs: 0, now })
    const hang = (() => new Promise<Response>(() => {})) as unknown as typeof fetch
    const stalled = createHttpApi({ baseUrl: '/api', fetch: hang, timeoutMs: 20 })
    const sync = new BoardSync({ ...server, markArrived: stalled.markArrived }, memoryStore(), 'demo-opd', now)
    await sync.refresh()
    const id = sync.current.tickets.find((t) => t.code === 'B-011')!.id
    const tap = act('arrived', id, 'B-011')
    expect(await sync.perform(tap)).toEqual({ kind: 'saved' })
    expect(sync.current.outbox.map((c) => c.key)).toEqual([tap.key])
    expect(sync.current.online).toBe(false)
  })

  it('a refresh with no connection only marks the board offline, keeping the list', async () => {
    const s = setup()
    await ready(s)
    s.net.up = false
    await s.sync.refresh()
    expect(s.sync.current.online).toBe(false)
    expect(s.sync.current.tickets).toHaveLength(14)
    expect(s.sync.current.loadError).toBeNull()
  })

  it('sends everything in order when the connection is back, then says how many went', async () => {
    const s = setup()
    const t = await ready(s)
    s.net.up = false
    // Call B-006, then mark them done, then check in B-011: the order matters for the first two.
    await s.sync.perform(act('call', t('B-006').id, 'B-006'))
    await s.sync.perform(act('seen', t('B-006').id, 'B-006'))
    await s.sync.perform(act('arrived', t('B-011').id, 'B-011'))
    expect(s.sync.current.outbox).toHaveLength(3)
    expect(t('B-006').status).toBe('seen')

    s.net.up = true
    await s.sync.refresh()
    expect(s.sync.current.online).toBe(true)
    expect(s.sync.current.outbox).toHaveLength(0)
    expect(s.sync.current.sentAfterOutage).toBe(3)
    expect(s.sync.current.refusals).toHaveLength(0)
    expect(await serverStatus(s.server, 'B-006')).toBe('seen')
    expect(await serverStatus(s.server, 'B-011')).toBe('arrived')
  })

  it('keeps the time staff tapped, not the time it reached the API', async () => {
    const s = setup()
    const t = await ready(s)
    s.net.up = false
    const tapped = at()
    await s.sync.perform(act('arrived', t('B-011').id, 'B-011'))
    clock += 30 * 60_000 // back online half an hour later
    s.net.up = true
    await s.sync.refresh()
    // The step time is when staff tapped. The log entry's own time is when the API wrote it (contract v0.2.1).
    expect(t('B-011').arrivedAt).toBe(tapped)
    const onServer = (await s.server.getQueue('demo-opd', ['arrived'])).tickets.find((x) => x.code === 'B-011')!
    expect(onServer.arrivedAt).toBe(tapped)
  })

  it('lists an action the API refuses after the outage, and still sends the rest', async () => {
    const s = setup()
    const t = await ready(s)
    s.net.up = false
    await s.sync.perform(act('arrived', t('B-011').id, 'B-011'))
    await s.sync.perform(act('arrived', t('B-012').id, 'B-012'))
    // Meanwhile, in the cloud, B-011 cancels by USSD.
    await s.server.cancelTicket(t('B-011').id)
    s.net.up = true
    await s.sync.refresh()
    expect(s.sync.current.outbox).toHaveLength(0)
    expect(s.sync.current.refusals).toHaveLength(1)
    expect(s.sync.current.refusals[0].command.code).toBe('B-011')
    expect(s.sync.current.refusals[0].reason).toMatch(/cancelled/)
    expect(await serverStatus(s.server, 'B-012')).toBe('arrived')
    expect(t('B-011').status).toBe('cancelled') // the board now shows what really happened

    await s.sync.dismiss(s.sync.current.refusals[0].command.key)
    expect(s.sync.current.refusals).toHaveLength(0)
  })

  it('keeps an action when the API says "try later" (a 500), instead of dropping it', async () => {
    const s = setup()
    const t = await ready(s)
    let down = true
    const flaky: TwenApi = {
      ...s.api,
      markArrived: (...a) =>
        down ? Promise.reject(new ApiError({ type: 'about:blank', title: 'Server error', status: 503, detail: 'Restarting.' })) : s.api.markArrived(...a),
    }
    const sync = new BoardSync(flaky, memoryStore(), 'demo-opd', now)
    await sync.refresh()
    expect(await sync.perform(act('arrived', t('B-011').id, 'B-011'))).toEqual({ kind: 'saved' })
    expect(sync.current.refusals).toHaveLength(0)
    down = false
    await sync.refresh()
    expect(sync.current.outbox).toHaveLength(0)
    expect(await serverStatus(s.server, 'B-011')).toBe('arrived')
  })
})

describe('signed out', () => {
  const signedOut = () => Promise.reject(new ApiError({ type: 'about:blank', title: 'Unauthorized', status: 401, detail: 'Sign in again.' }))

  it('a 401 on replay keeps that tap and everything after it, in order, until a send works', async () => {
    const s = setup()
    const t = await ready(s)
    let expired = true
    const api: TwenApi = {
      ...s.api,
      markArrived: (...a) => (expired ? signedOut() : s.api.markArrived(...a)),
      getQueue: (...a) => (expired ? signedOut() : s.api.getQueue(...a)),
    }
    const sync = new BoardSync(api, memoryStore(), 'demo-opd', now)
    await sync.refresh()
    expect(sync.current.signedOut).toBe(true)
    expect(await sync.perform(act('arrived', t('B-011').id, 'B-011'))).toEqual({ kind: 'saved' })
    expect(await sync.perform(act('arrived', t('B-012').id, 'B-012'))).toEqual({ kind: 'saved' })
    expect(sync.current.outbox.map((c) => c.code)).toEqual(['B-011', 'B-012'])
    expect(sync.current.refusals).toHaveLength(0)
    expect(sync.current.online).toBe(true) // the API answered: this is not an outage

    expired = false // staff sign in again
    await sync.refresh()
    expect(sync.current.signedOut).toBe(false)
    expect(sync.current.outbox).toHaveLength(0)
    expect(await serverStatus(s.server, 'B-011')).toBe('arrived')
    expect(await serverStatus(s.server, 'B-012')).toBe('arrived')
  })

  it('a 403 is kept the same way', async () => {
    const s = setup()
    const t = await ready(s)
    const api: TwenApi = {
      ...s.api,
      callTicket: () => Promise.reject(new ApiError({ type: 'about:blank', title: 'Forbidden', status: 403 })),
    }
    const sync = new BoardSync(api, memoryStore(), 'demo-opd', now)
    await sync.refresh()
    expect(await sync.perform(act('call', t('B-006').id, 'B-006'))).toEqual({ kind: 'saved' })
    expect(sync.current.signedOut).toBe(true)
    expect(sync.current.refusals).toHaveLength(0)
  })
})

describe('never twice', () => {
  it('a lost answer is resent with the same key, and the API acts once', async () => {
    const s = setup()
    const t = await ready(s)
    const keys: (string | undefined)[] = []
    const dropsAnswer: TwenApi = {
      ...s.api,
      callTicket: async (id, key, when) => {
        keys.push(key)
        const r = await s.api.callTicket(id, key, when) // done on the server...
        if (keys.length === 1) throw new TypeError('Failed to fetch') // ...but the answer is lost
        return r
      },
    }
    const sync = new BoardSync(dropsAnswer, memoryStore(), 'demo-opd', now)
    await sync.refresh()
    expect(await sync.perform(act('call', t('B-006').id, 'B-006'))).toEqual({ kind: 'sent' })
    expect(keys).toHaveLength(2)
    expect(keys[0]).toBe(keys[1])
    const events = await s.server.listEvents('demo-opd')
    expect(events.filter((e) => e.type === 'called')).toHaveLength(1)
  })

  it('replaying the same outbox twice (say, after a reload mid-send) changes nothing the second time', async () => {
    const s = setup()
    const t = await ready(s)
    const move: Command = { kind: 'override', ticketId: t('B-013').id, code: 'B-013', key: 'move-1', occurredAt: at(), input: { reason: 'pregnant', toPosition: 1 }, fromPosition: 8 }
    await s.sync.perform(move)
    // A second laptop session replays the very same saved command.
    const again = new BoardSync(s.api, memoryStore({ outbox: [move] }), 'demo-opd', now)
    await again.refresh()
    expect(again.current.refusals).toHaveLength(0)
    const moves = (await s.server.listEvents('demo-opd')).filter((e) => e.type === 'override')
    expect(moves).toHaveLength(1)
    expect(again.current.tickets.find((x) => x.code === 'B-013')!.position).toBe(1)
  })

  it('two taps at the same moment are both kept, in the order they were made', async () => {
    const s = setup()
    const t = await ready(s)
    s.net.up = false
    await Promise.all([s.sync.perform(act('arrived', t('B-011').id, 'B-011')), s.sync.perform(act('arrived', t('B-012').id, 'B-012'))])
    expect(s.sync.current.outbox.map((c) => c.code)).toEqual(['B-011', 'B-012'])
  })
})

describe('the copy on the laptop', () => {
  it('survives a reload: the next page picks up the saved queue and the unsent actions', async () => {
    const store = memoryStore()
    const s = setup(store)
    const t = await ready(s)
    s.net.up = false
    await s.sync.perform(act('arrived', t('B-011').id, 'B-011'))

    // The laptop restarts with no connection.
    const after = new BoardSync(s.api, store, 'demo-opd', now)
    await after.refresh()
    expect(after.current.online).toBe(false)
    expect(after.current.tickets).toHaveLength(14)
    expect(after.current.outbox).toHaveLength(1)
    expect(after.current.tickets.find((x) => x.code === 'B-011')!.status).toBe('arrived')
  })

  it('on a new day, clears yesterday’s copy and lists yesterday’s unsent actions once instead of sending them', async () => {
    const store = memoryStore()
    const s = setup(store)
    const t = await ready(s)
    s.net.up = false
    await s.sync.perform(act('arrived', t('B-011').id, 'B-011'))
    clock += 24 * 60 * 60_000
    s.net.up = true
    const tomorrow = new BoardSync(s.api, store, 'demo-opd', now)
    await tomorrow.start()
    expect(tomorrow.current.snapshot).toBeNull()
    expect(tomorrow.current.outbox).toHaveLength(0)
    expect(tomorrow.current.refusals.map((r) => [r.command.code, r.reason])).toEqual([['B-011', FROM_YESTERDAY]])
    // Cleared on the laptop too, so it is listed once, not again on every reload.
    const saved = await store.load()
    expect(saved.snapshot).toBeNull()
    expect(saved.outbox).toHaveLength(0)
    expect(saved.refusals).toHaveLength(1)
    await tomorrow.refresh()
    expect(await serverStatus(s.server, 'B-011')).toBe('waiting') // never replayed
    const again = new BoardSync(s.api, store, 'demo-opd', now)
    await again.start()
    expect(again.current.refusals).toHaveLength(1)
  })

  it('at midnight, with the page still open, it drops yesterday’s copy and lists yesterday’s taps without sending them', async () => {
    clock = Date.parse('2026-11-30T23:50:00Z')
    const s = setup()
    const t = await ready(s)
    s.net.up = false
    await s.sync.perform(act('arrived', t('B-011').id, 'B-011'))
    clock = Date.parse('2026-12-01T00:10:00Z') // past midnight in Accra; start() is not called again
    s.net.up = true
    await s.sync.refresh()
    expect(s.sync.current.outbox).toHaveLength(0)
    expect(s.sync.current.refusals.map((r) => [r.command.code, r.reason])).toEqual([['B-011', FROM_YESTERDAY]])
    expect(await serverStatus(s.server, 'B-011')).toBe('waiting') // never replayed
    expect(s.sync.current.snapshot?.savedAt.slice(0, 10)).toBe('2026-12-01') // today's queue, fetched fresh
  })

  it('on the front desk’s laptop only, tells the API how many taps are still to send when it polls', async () => {
    const s = setup()
    const asked: (number | undefined)[] = []
    const api: TwenApi = { ...s.api, listEvents: (id, after, pending) => (asked.push(pending), s.api.listEvents(id, after, pending)) }
    await new BoardSync(api, memoryStore(), 'demo-opd', now, () => true).refresh()
    await new BoardSync(api, memoryStore(), 'demo-opd', now).refresh() // any other laptop
    expect(asked).toEqual([0, undefined])
  })

  it('ablation A4 (experiment builds only): the front desk never reports pending', async () => {
    vi.stubEnv('VITE_ABLATE_TEXT_HOLD', '1')
    try {
      const s = setup()
      const asked: (number | undefined)[] = []
      const api: TwenApi = { ...s.api, listEvents: (id, after, pending) => (asked.push(pending), s.api.listEvents(id, after, pending)) }
      await new BoardSync(api, memoryStore(), 'demo-opd', now, () => true).refresh()
      expect(asked).toEqual([undefined])
    } finally {
      vi.unstubAllEnvs()
    }
  })

  it('online-only comparison board (experiment builds only): one try, a failed tap is listed, never kept', async () => {
    vi.stubEnv('VITE_ABLATE_ONLINE_ONLY', '1')
    try {
      const s = setup()
      const t = await ready(s)
      expect(await s.sync.perform(act('arrived', t('B-011').id, 'B-011'))).toEqual({ kind: 'sent' })
      s.net.up = false
      expect(await s.sync.perform(act('arrived', t('B-012').id, 'B-012'))).toEqual({ kind: 'refused', reason: NOT_SENT })
      expect(s.sync.current.outbox).toHaveLength(0)
      expect(s.sync.current.refusals.map((r) => r.command.code)).toEqual(['B-012'])
      expect(t('B-012').status).toBe('waiting')
      s.net.up = true
      await s.sync.refresh()
      expect(await serverStatus(s.server, 'B-011')).toBe('arrived')
      expect(await serverStatus(s.server, 'B-012')).toBe('waiting') // never sent: staff must redo it
    } finally {
      vi.unstubAllEnvs()
    }
  })

  it('works with the browser’s real storage (IndexedDB)', async () => {
    const name = `test-${Math.random()}`
    const s = setup(indexedDbStore(name))
    const t = await ready(s)
    s.net.up = false
    await s.sync.perform(act('arrived', t('B-011').id, 'B-011'))
    const saved = await indexedDbStore(name).load()
    expect(saved.outbox.map((c) => c.code)).toEqual(['B-011'])
    expect(saved.snapshot?.tickets).toHaveLength(14)
  })

  it('a first load with no connection and nothing saved says so, without a made-up error', async () => {
    const s = setup()
    s.net.up = false
    await s.sync.refresh()
    expect(s.sync.current.snapshot).toBeNull()
    expect(s.sync.current.online).toBe(false)
    expect(s.sync.current.loadError).toBeNull()
  })
})
