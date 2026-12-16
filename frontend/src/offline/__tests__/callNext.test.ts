// "Call next" from two laptops at once (Eric's note on #10, 10 Dec). Online, the cloud chooses whom to call,
// so two taps call two patients. Offline, the board's own pick is replayed (decision #77).
import type { TwenApi } from '../../api/client'
import { createMockApi } from '../../api/mock'
import type { Command } from '../commands'
import { failWhenOffline } from '../failWhenOffline'
import { memoryStore } from '../store'
import { BoardSync } from '../sync'

const NOW = Date.parse('2026-11-30T10:00:00Z')
const now = () => NOW
const at = new Date(NOW).toISOString()
const ALL = ['waiting', 'notified', 'arrived', 'called', 'seen', 'no_show', 'cancelled'] as const

let n = 0
const call = (t: { id: string; code: string }, serverPicks: boolean): Command => ({ kind: 'call', ticketId: t.id, code: t.code, key: `call-${++n}`, occurredAt: at, serverPicks })

/** One shared cloud, and a laptop with its own board and its own connection switch. */
function laptop(server: TwenApi) {
  const net = { up: true }
  // Looked up on each call, so a test can spy on the shared cloud after the laptop is made.
  const late = Object.fromEntries(
    Object.keys(server).map((k) => [k, (...a: unknown[]) => (server as unknown as Record<string, (...x: unknown[]) => unknown>)[k](...a)]),
  ) as unknown as TwenApi
  const sync = new BoardSync(failWhenOffline(late, () => net.up), memoryStore(), 'demo-opd', now)
  return { net, sync }
}
const firstHere = (s: BoardSync) => s.current.tickets.filter((t) => t.status === 'arrived').sort((a, b) => a.position! - b.position!)[0]
const calledOnServer = async (server: TwenApi) => (await server.getQueue('demo-opd', [...ALL])).tickets.filter((t) => t.status === 'called').map((t) => t.code)

describe('Call next with two laptops', () => {
  it('online: two taps at the same moment call two different patients', async () => {
    const server = createMockApi({ delayMs: 0, now })
    const a = laptop(server)
    const b = laptop(server)
    await Promise.all([a.sync.refresh(), b.sync.refresh()])
    const before = await calledOnServer(server)
    // Both boards show the same patient as next.
    expect(firstHere(a.sync).id).toBe(firstHere(b.sync).id)

    const [outA, outB] = await Promise.all([a.sync.perform(call(firstHere(a.sync), true)), b.sync.perform(call(firstHere(b.sync), true))])
    expect(outA.kind).toBe('sent')
    expect(outB.kind).toBe('sent')
    const codeA = outA.kind === 'sent' ? outA.called?.code : undefined
    const codeB = outB.kind === 'sent' ? outB.called?.code : undefined
    expect(codeA).toBeDefined()
    expect(codeB).toBeDefined()
    expect(codeA).not.toBe(codeB)
    expect((await calledOnServer(server)).length).toBe(before.length + 2)
  })

  it('the old way (each board names its own pick) calls the same patient twice: the bug Eric found', async () => {
    const server = createMockApi({ delayMs: 0, now })
    const a = laptop(server)
    const b = laptop(server)
    await Promise.all([a.sync.refresh(), b.sync.refresh()])
    const before = await calledOnServer(server)
    await Promise.all([a.sync.perform(call(firstHere(a.sync), false)), b.sync.perform(call(firstHere(b.sync), false))])
    expect((await calledOnServer(server)).length).toBe(before.length + 1)
  })

  it('the board’s copy shows whom the cloud really called, even before the next refresh', async () => {
    const server = createMockApi({ delayMs: 0, now })
    const a = laptop(server)
    await a.sync.refresh()
    const pick = firstHere(a.sync)
    await server.callNext('demo-opd', 'another-laptop') // calls `pick` behind this board's back
    const out = await a.sync.perform(call(pick, true))
    expect(out.kind === 'sent' && out.called?.code).not.toBe(pick.code)
    const shown = a.sync.current.tickets.find((t) => t.code === (out.kind === 'sent' ? out.called?.code : ''))!
    expect(shown.status).toBe('called')
  })

  it('nobody left: the answer says so (204), and the board’s copy calls nobody', async () => {
    const server = createMockApi({ delayMs: 0, now })
    const a = laptop(server)
    await a.sync.refresh()
    const pick = firstHere(a.sync)
    while (await server.callNext('demo-opd'));
    const out = await a.sync.perform(call(pick, true))
    expect(out).toEqual({ kind: 'sent', called: null })
    // This tap called nobody, so the copy is left as the cloud last sent it; the next refresh shows the rest.
    expect(a.sync.current.tickets.find((t) => t.id === pick.id)!.status).toBe('arrived')
    await a.sync.refresh()
    expect(a.sync.current.tickets.filter((t) => t.status === 'arrived')).toHaveLength(0)
  })

  it('offline: the tap waits as a call of the board’s pick and replays as “call this ticket”', async () => {
    const server = createMockApi({ delayMs: 0, now })
    const a = laptop(server)
    await a.sync.refresh()
    const pick = firstHere(a.sync)
    a.net.up = false
    expect(await a.sync.perform(call(pick, false))).toEqual({ kind: 'saved' })
    a.net.up = true
    await a.sync.refresh()
    expect((await server.getQueue('demo-opd', [...ALL])).tickets.find((t) => t.id === pick.id)!.status).toBe('called')
  })

  it('the connection drops as an online tap is sent: it becomes a call of the board’s pick with a new key, so it replays as staff saw it', async () => {
    const server = createMockApi({ delayMs: 0, now })
    const a = laptop(server)
    await a.sync.refresh()
    const pick = firstHere(a.sync)
    a.net.up = false // the board still thinks it is online
    const tap = call(pick, true)
    expect(await a.sync.perform(tap)).toEqual({ kind: 'saved' })
    const [waiting] = a.sync.current.outbox
    expect(waiting).toMatchObject({ kind: 'call', ticketId: pick.id, serverPicks: false })
    expect(waiting.key).not.toBe(tap.key) // the API refuses one key for two different requests
    expect(a.sync.current.tickets.find((t) => t.id === pick.id)!.status).toBe('called')

    const spy = vi.spyOn(server, 'callTicket')
    const next = vi.spyOn(server, 'callNext')
    a.net.up = true
    await a.sync.refresh()
    expect(spy).toHaveBeenCalledWith(pick.id, waiting.key, at)
    expect(next).not.toHaveBeenCalled()
    expect(a.sync.current.outbox).toHaveLength(0)
  })
})
