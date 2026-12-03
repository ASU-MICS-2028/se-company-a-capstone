// Walk-ins at the desk, online and offline (decision #77, point 5).
import { createMockApi } from '../../api/mock'
import { seedTickets } from '../../api/mockData'
import type { DeskTicketCreate, Ticket } from '../../api/types'
import { applyCommand, nextOfflineCode, sendCommand, withoutPhone, type Command } from '../commands'
import { failWhenOffline } from '../failWhenOffline'
import { memoryStore } from '../store'
import { BoardSync } from '../sync'

const NOW = Date.parse('2026-11-30T10:00:00Z')
const now = () => NOW
const at = new Date(NOW).toISOString()
const C = 'demo-opd'
const ALL = ['waiting', 'notified', 'arrived', 'called', 'seen', 'no_show', 'cancelled'] as const

let n = 0
function create(input: Partial<DeskTicketCreate> = {}, code?: string): Extract<Command, { kind: 'create' }> {
  const id = `00000000-0000-4000-9000-${String(++n).padStart(12, '0')}`
  return {
    kind: 'create',
    key: `key-${n}`,
    ticketId: id,
    code: code ?? 'New walk-in',
    clinicId: C,
    occurredAt: at,
    input: { language: 'en', phone: null, travelBand: null, waitOffSite: false, id, ...(code ? { code } : {}), ...input },
  }
}

const summary = (list: Ticket[]) =>
  Object.fromEntries([...list].sort((a, b) => a.code.localeCompare(b.code)).map((t) => [t.code, `${t.status}@${t.position ?? '-'}`]))

describe('the mock issues desk tickets like the contract says', () => {
  it('a walk-in at the desk is Arrived at the end of the line; one who will come back is Booked', async () => {
    const api = createMockApi({ delayMs: 0, now })
    const here = await api.createTicket(C, { waitOffSite: false, language: 'en', phone: null })
    expect(here).toMatchObject({ code: 'B-015', channel: 'desk', status: 'arrived', position: 10, phoneMasked: null })
    const away = await api.createTicket(C, { language: 'tw', phone: '+233244000177', travelBand: '15_30', waitOffSite: true })
    expect(away).toMatchObject({ code: 'B-016', status: 'waiting', position: 11, phoneMasked: '+233 24*****77' })
  })

  it('refuses to wait away without a phone and a travel time (422), and a phone already in the queue (409)', async () => {
    const api = createMockApi({ delayMs: 0, now })
    await expect(api.createTicket(C, { language: 'en', phone: null, waitOffSite: true })).rejects.toMatchObject({ status: 422 })
    await api.createTicket(C, { waitOffSite: false, language: 'en', phone: '+233244000177' })
    await expect(api.createTicket(C, { waitOffSite: false, language: 'en', phone: '+233244000177' })).rejects.toMatchObject({
      status: 409,
      problem: { ticketId: expect.any(String), code: expect.stringMatching(/^B-/) }, // names the ticket (PhoneHasTicketProblem)
    })
  })

  it('an offline number: kept as given, a replay of the same id answers with that ticket, a number in use is 409', async () => {
    const api = createMockApi({ delayMs: 0, now })
    const id = crypto.randomUUID()
    const first = await api.createTicket(C, { waitOffSite: false, language: 'en', id, code: 'B-901' }, 'k1', at)
    expect(first.code).toBe('B-901')
    const replay = await api.createTicket(C, { waitOffSite: false, language: 'en', id, code: 'B-901' }, 'k2', at) // new key, same id
    expect(replay.id).toBe(first.id)
    expect((await api.getQueue(C)).tickets.filter((t) => t.code === 'B-901')).toHaveLength(1)
    await expect(api.createTicket(C, { waitOffSite: false, language: 'en', id: crypto.randomUUID(), code: 'B-901' })).rejects.toMatchObject({
      status: 409,
      problem: { type: 'urn:twen:problem:code-taken' },
    })
    await expect(api.createTicket(C, { waitOffSite: false, language: 'en', code: 'B-900' })).rejects.toMatchObject({ status: 422 })
  })

  it('an offline walk-in dated before today, or more than a minute ahead, is refused (contract v0.2.1)', async () => {
    const api = createMockApi({ delayMs: 0, now })
    const walkIn = (code: string, when: string) => api.createTicket(C, { waitOffSite: false, language: 'en', id: crypto.randomUUID(), code }, undefined, when)
    await expect(walkIn('B-950', '2026-11-29T23:59:00Z')).rejects.toMatchObject({ status: 409, problem: { type: 'urn:twen:problem:day-closed' } })
    await expect(walkIn('B-951', new Date(NOW + 2 * 60_000).toISOString())).rejects.toMatchObject({ status: 422 })
  })

  it('a ticket issued offline takes its place in issue order, ahead of one that joined later in the cloud', async () => {
    const api = createMockApi({ delayMs: 0, now: () => NOW + 10 * 60_000 })
    await api.joinFromWeb(C, { phone: '+233244000188', travelBand: '15_30', language: 'en' }) // joins at 10:10
    const walkIn = await api.createTicket(C, { waitOffSite: false, language: 'en', code: 'B-901' }, undefined, new Date(NOW + 5 * 60_000).toISOString()) // issued 10:05
    const web = (await api.getQueue(C)).tickets.find((t) => t.channel === 'web' && t.code === 'B-015')!
    expect(walkIn.position).toBeLessThan(web.position!)
  })
})

describe('the local copy', () => {
  it('adds a walk-in the same way the API does', async () => {
    const commands = [create(), create({ phone: '+233244000177', travelBand: '30_60', waitOffSite: true }, 'B-901'), create({}, 'B-902')]
    const api = createMockApi({ delayMs: 0, now })
    for (const c of commands) await sendCommand(api, c)
    const server = (await api.getQueue(C, [...ALL])).tickets
    const local = commands.reduce(applyCommand, seedTickets(NOW))
    // Same statuses and places. (The cloud numbers the online one B-015; locally it waits as "New walk-in".)
    const strip = (s: Record<string, string>) => Object.values(s).sort()
    expect(strip(summary(local))).toEqual(strip(summary(server)))
  })

  it('keeps only the masked phone', () => {
    const list = applyCommand(seedTickets(NOW), create({ phone: '+233244000177' }, 'B-901'))
    expect(list.find((t) => t.code === 'B-901')!.phoneMasked).toBe('+233 24*****77')
    expect(JSON.stringify(list)).not.toContain('244000177')
  })

  it('adds a replayed walk-in once', () => {
    const c = create({}, 'B-901')
    expect(applyCommand(applyCommand(seedTickets(NOW), c), c).filter((t) => t.code === 'B-901')).toHaveLength(1)
  })
})

describe('offline numbers', () => {
  const withCodes = (...codes: string[]) => codes.map((code) => ({ ...seedTickets(NOW)[0], code }))
  it('start at 901 and go up, skipping nothing the board knows', () => {
    expect(nextOfflineCode(seedTickets(NOW), 'B')).toBe('B-901')
    expect(nextOfflineCode(withCodes('B-901', 'B-905', 'B-014'), 'B')).toBe('B-906')
  })
  it('run out after 999', () => {
    expect(nextOfflineCode(withCodes('B-999'), 'B')).toBeNull()
  })
})

describe('sync', () => {
  it('a walk-in issued offline is sent when the connection is back, keeps its number, and is never issued twice', async () => {
    const server = createMockApi({ delayMs: 0, now })
    const net = { up: true }
    const api = failWhenOffline(server, () => net.up)
    const sync = new BoardSync(api, memoryStore(), C, now)
    await sync.refresh()
    net.up = false
    const c = create({ phone: '+233244000177' }, 'B-901')
    expect(await sync.perform(c)).toEqual({ kind: 'saved' })
    expect(sync.current.tickets.find((t) => t.code === 'B-901')!.status).toBe('arrived')
    net.up = true
    await sync.refresh()
    await sync.refresh()
    const issued = (await server.getQueue(C)).tickets.filter((t) => t.code === 'B-901')
    expect(issued).toHaveLength(1)
    expect(issued[0].id).toBe(c.ticketId)
    expect(sync.current.outbox).toHaveLength(0)
  })

  it('a refused walk-in is listed without the full phone number', async () => {
    const server = createMockApi({ delayMs: 0, now })
    const net = { up: false }
    const store = memoryStore()
    const sync = new BoardSync(failWhenOffline(server, () => net.up), store, C, now)
    await sync.perform(create({ phone: '+233244000177' }, 'B-901'))
    await server.createTicket(C, { waitOffSite: false, language: 'en', phone: '+233244000177' }) // same phone joins in the cloud meanwhile
    net.up = true
    await sync.refresh()
    expect(sync.current.refusals).toHaveLength(1)
    expect(JSON.stringify(await store.load())).not.toContain('244000177')
  })

  it('withoutPhone leaves other commands alone', () => {
    const c = create({}, 'B-901')
    expect(withoutPhone(c)).toBe(c)
  })
})
