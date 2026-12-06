// The local copy must change the way the API will. These tests run the same actions on the local
// copy and on the mock API, and check that both end with the same statuses and places.
import { createMockApi } from '../../api/mock'
import { seedTickets } from '../../api/mockData'
import type { Ticket } from '../../api/types'
import { applyCommand, describeCommand, nextToCall, sendCommand, type Command } from '../commands'

const NOW = Date.parse('2026-11-30T10:00:00Z')
const at = new Date(NOW).toISOString()
const tickets = () => seedTickets(NOW)
const id = (code: string) => tickets().find((t) => t.code === code)!.id

let n = 0
const cmd = (kind: Exclude<Command['kind'], 'override' | 'create'>, code: string): Command => ({ kind, ticketId: id(code), code, key: `k${++n}`, occurredAt: at })
const move = (code: string, toPosition: number): Command => ({
  kind: 'override',
  ticketId: id(code),
  code,
  key: `k${++n}`,
  occurredAt: at,
  input: { reason: 'emergency', toPosition },
  fromPosition: null,
})

const summary = (list: Ticket[]) =>
  Object.fromEntries([...list].sort((a, b) => a.code.localeCompare(b.code)).map((t) => [t.code, `${t.status}@${t.position ?? '-'}`]))

async function both(commands: Command[]) {
  const api = createMockApi({ delayMs: 0, now: () => NOW })
  for (const c of commands) await sendCommand(api, c).catch(() => undefined) // the API may refuse; the copy must agree
  const server = (await api.getQueue('demo-opd', ['waiting', 'notified', 'arrived', 'called', 'seen', 'no_show', 'cancelled'])).tickets
  const local = commands.reduce(applyCommand, tickets())
  return { server: summary(server), local: summary(local) }
}

describe('the local copy follows the API’s rules', () => {
  it.each([
    ['check in', [cmd('arrived', 'B-011')]],
    ['call', [cmd('call', 'B-006')]],
    ['done', [cmd('seen', 'B-004')]],
    ['missed at the desk', [cmd('no_show', 'B-005')]],
    ['recall', [cmd('recall', 'B-004')]],
    ['move up', [move('B-013', 1)]],
    ['move to a place past the end', [move('B-006', 99)]],
    ['a morning of mixed actions', [cmd('call', 'B-006'), cmd('arrived', 'B-011'), move('B-013', 2), cmd('recall', 'B-005'), cmd('seen', 'B-004'), cmd('call', 'B-007'), cmd('no_show', 'B-009')]],
    ['actions that don’t fit (the API refuses them)', [cmd('seen', 'B-011'), cmd('call', 'B-012'), cmd('recall', 'B-006'), move('B-004', 1), cmd('arrived', 'B-001')]],
  ])('%s', async (_name, commands) => {
    const { server, local } = await both(commands)
    expect(local).toEqual(server)
  })

  it('does not change the list it was given', () => {
    const list = tickets()
    const before = structuredClone(list)
    applyCommand(list, cmd('call', 'B-006'))
    expect(list).toEqual(before)
  })

  it('ignores a command for a ticket it doesn’t have', () => {
    const c: Command = { kind: 'seen', ticketId: 'nope', code: 'B-999', key: 'x', occurredAt: at }
    expect(summary(applyCommand(tickets(), c))).toEqual(summary(tickets()))
  })

  it('keeps when staff tapped', () => {
    const later = '2026-11-30T10:42:00.000Z'
    const t = applyCommand(tickets(), { ...cmd('arrived', 'B-011'), occurredAt: later }).find((x) => x.code === 'B-011')!
    expect(t.arrivedAt).toBe(later)
  })

  it('calls the first one who has checked in, in calling order', () => {
    expect(nextToCall(tickets())?.code).toBe('B-006')
    expect(nextToCall(applyCommand(tickets(), move('B-008', 1)))?.code).toBe('B-008')
    expect(nextToCall(tickets().filter((t) => t.status !== 'arrived'))).toBeUndefined()
  })

  it('describes each command in plain words', () => {
    expect(describeCommand(cmd('arrived', 'B-011'))).toBe('B-011 checked in.')
    expect(describeCommand(move('B-013', 2))).toBe('B-013 moved up to place 2.')
  })
})
