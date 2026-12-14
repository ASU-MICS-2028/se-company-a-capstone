// The experiment's ablations A1-A3 (src/offline/ablations.ts): each switch changes only what the
// board sends, and only when its build setting is "1". A4 is in sync.test.ts, next to `pending`.
import type { TwenApi } from '../../api/client'
import { ablated } from '../ablations'
import { sendCommand, type Command } from '../commands'

const call: Command = { kind: 'call', ticketId: 't-1', code: 'B-001', key: 'k-1', occurredAt: '2026-12-11T09:00:00Z' }
const seen: Command = { kind: 'seen', ticketId: 't-1', code: 'B-001', key: 'k-2', occurredAt: '2026-12-11T09:05:00Z' }

function recorder() {
  const calls: unknown[][] = []
  const rec = (name: string) => (...args: unknown[]) => (calls.push([name, ...args]), Promise.resolve(null))
  const api = { callTicket: rec('callTicket'), callNext: rec('callNext'), markSeen: rec('markSeen') } as unknown as TwenApi
  return { api, calls }
}

afterEach(() => vi.unstubAllEnvs())

describe('experiment ablations', () => {
  it('are all off unless a build sets them, so the board sends key, time and the chosen ticket', async () => {
    expect((['IDEMPOTENCY', 'CALL_THIS_TICKET', 'OCCURRED_AT', 'TEXT_HOLD'] as const).map(ablated)).toEqual([false, false, false, false])
    const { api, calls } = recorder()
    await sendCommand(api, call)
    await sendCommand(api, seen)
    expect(calls).toEqual([['callTicket', 't-1', 'k-1', '2026-12-11T09:00:00Z'], ['markSeen', 't-1', 'k-2', '2026-12-11T09:05:00Z']])
  })

  it('A1 sends no Idempotency-Key', async () => {
    vi.stubEnv('VITE_ABLATE_IDEMPOTENCY', '1')
    const { api, calls } = recorder()
    await sendCommand(api, seen)
    expect(calls).toEqual([['markSeen', 't-1', undefined, '2026-12-11T09:05:00Z']])
  })

  it('A2 replays "call next" instead of calling the chosen ticket', async () => {
    vi.stubEnv('VITE_ABLATE_CALL_THIS_TICKET', '1')
    const { api, calls } = recorder()
    await sendCommand(api, call)
    expect(calls).toEqual([['callNext', 'demo-opd', 'k-1']])
  })

  it('A3 sends no occurredAt, so the server stamps its own time', async () => {
    vi.stubEnv('VITE_ABLATE_OCCURRED_AT', '1')
    const { api, calls } = recorder()
    await sendCommand(api, seen)
    expect(calls).toEqual([['markSeen', 't-1', 'k-2', undefined]])
  })
})
