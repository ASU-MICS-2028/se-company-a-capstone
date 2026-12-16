import { expect, test } from '@playwright/test'
import { readFileSync } from 'node:fs'
import { describeTrace, failureStarts, parseTrace } from '../../lib/trace'

const header = 'at_utc,network,ok,status,rtt_ms,error'

test('reads the probe CSV: ok rows keep their round trip, failed rows have none', () => {
  const slots = parseTrace(readFileSync(new URL('../../fixtures/probe-sample.csv', import.meta.url), 'utf8'))
  expect(slots.length).toBe(8)
  expect(slots[0]).toEqual({ ok: true, rttMs: 212.4, durationMs: 10_000 })
  expect(slots.filter((s) => !s.ok).length).toBe(2)
  expect(slots.every((s) => s.ok || s.rttMs === 0)).toBe(true)
})

test('a long gap (probe stopped) does not become a long slot', () => {
  const slots = parseTrace([header, '2026-12-07T08:00:00+00:00,mtn,1,204,100,', '2026-12-07T09:00:00+00:00,mtn,1,204,100,'].join('\n'))
  expect(slots[0].durationMs).toBe(10_000)
})

test('Windows line endings and a blank last line are fine', () => {
  expect(parseTrace(`${header}\r\n2026-12-07T08:00:00+00:00,mtn,0,,,timeout\r\n\r\n`)).toEqual([{ ok: false, rttMs: 0, durationMs: 10_000 }])
})

test('bad input is refused with the row number', () => {
  expect(() => parseTrace('time,ok\n1,1')).toThrow('no "at_utc" column')
  expect(() => parseTrace(`${header}\nnot-a-time,mtn,1,204,100,`)).toThrow('row 2: bad time')
  expect(() => parseTrace(`${header}\n2026-12-07T08:00:00+00:00,mtn,1,204,,`)).toThrow('row 2: ok but no round-trip')
  expect(parseTrace('')).toEqual([])
})

test('describe: share of failures and median round trip', () => {
  expect(describeTrace([{ ok: true, rttMs: 100, durationMs: 1 }, { ok: true, rttMs: 300, durationMs: 1 }, { ok: false, rttMs: 0, durationMs: 1 }, { ok: false, rttMs: 0, durationMs: 1 }])).toEqual({
    slots: 4,
    failedShare: 0.5,
    medianRttMs: 200,
  })
  expect(describeTrace([]).medianRttMs).toBeNull()
})

test('failure starts: the first failed slot of each run of failures', () => {
  const s = (ok: boolean) => ({ ok, rttMs: ok ? 100 : 0, durationMs: 10_000 })
  expect(failureStarts([s(false), s(false), s(true), s(false), s(true), s(true), s(false), s(false)])).toEqual([0, 3, 6])
  expect(failureStarts([s(true), s(true)])).toEqual([])
})
