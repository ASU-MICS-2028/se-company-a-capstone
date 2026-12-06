import { expect, test } from '@playwright/test'
import type { Intended } from '../../lib/board'
import { buildOracleLog, oracleCsv } from '../../lib/oracleLog'
import type { Tap } from '../../lib/tapLog'

const T0 = Date.parse('2026-12-11T08:00:00.000Z')
const iso = (ms: number) => new Date(T0 + ms).toISOString()
const want = (seq: number, action: Intended['action'], code: string | null, ms = seq * 1000): Intended => ({ seq, action, code, at: iso(ms) })
const tap = (n: number, action: string, code: string, ms = n * 1000): Tap => ({ key: `k${n}`, action, ticket_id: `uuid-${code}`, code, occurred_at: iso(ms) })

test('matching taps: the log uses the harness time and the board key and UUID', () => {
  const { rows, mismatches } = buildOracleLog([want(1, 'arrived', 'A-001'), want(2, 'call', 'A-001', 2000)], [tap(1, 'arrived', 'A-001', 1200), tap(2, 'call', 'A-001', 2300)])
  expect(mismatches).toEqual([])
  expect(rows).toEqual([
    { key: 'k1', action: 'arrived', ticket_id: 'uuid-A-001', occurred_at: iso(1000) },
    { key: 'k2', action: 'call', ticket_id: 'uuid-A-001', occurred_at: iso(2000) },
  ])
  expect(oracleCsv(rows).split('\n')[0]).toBe('key,action,ticket_id,occurred_at')
})

test('A2-style mistake: the board calls a different patient than the nurse did', () => {
  const { mismatches, rows } = buildOracleLog([want(1, 'call', 'A-002')], [tap(1, 'call', 'A-003')])
  expect(mismatches.map((m) => m.problem)).toEqual(['tap 1: meant call on A-002, board saved it on A-003'])
  expect(rows[0].occurred_at).toBe(iso(1000)) // the harness's time, not the board's
})

test('A3-style mistake: the board saves the wrong time', () => {
  const { mismatches } = buildOracleLog([want(1, 'seen', 'A-001')], [tap(1, 'seen', 'A-001', 1000 + 1500)])
  expect(mismatches[0].problem).toBe("tap 1: board's occurredAt is 1500 ms from the harness's time")
})

test('a tap that never reached the outbox, and a command nobody tapped, are both mismatches', () => {
  expect(buildOracleLog([want(1, 'seen', 'A-001'), want(2, 'seen', 'A-002')], [tap(1, 'seen', 'A-001')]).mismatches[0].problem).toMatch(/tap 2 .* never reached the outbox/)
  expect(buildOracleLog([], [tap(1, 'seen', 'A-001')]).mismatches[0].problem).toMatch(/nobody tapped/)
})

test('wrong action is caught; walk-ins match "create" and skip the code check', () => {
  expect(buildOracleLog([want(1, 'seen', 'A-001')], [tap(1, 'no_show', 'A-001')]).mismatches[0].problem).toBe('tap 1: meant seen, board saved no_show')
  const w = buildOracleLog([want(1, 'walk_in', null)], [tap(1, 'create', 'B-901')])
  expect(w.mismatches).toEqual([])
  expect(w.rows[0].action).toBe('create')
})

test('S3: a board clock set ahead on purpose is allowed for, and a bad time string is a mismatch', () => {
  expect(buildOracleLog([want(1, 'seen', 'A-001')], [tap(1, 'seen', 'A-001', 1000 + 120_000)], { boardClockOffsetMs: 120_000 }).mismatches).toEqual([])
  const bad = { ...tap(1, 'seen', 'A-001'), occurred_at: 'not a time' }
  expect(buildOracleLog([want(1, 'seen', 'A-001')], [bad]).mismatches).toHaveLength(1)
})
