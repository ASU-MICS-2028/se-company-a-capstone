import { expect, test } from '@playwright/test'
import { ABLATIONS, ablationEnv, CORE_GRID, RUNS_PER_CELL, rng, seedFor, selectedCells } from '../../lib/grid'
import { TapLog } from '../../lib/tapLog'

test('the core grid is 16 cells, 400 runs, as in the plan', () => {
  expect(CORE_GRID.length).toBe(16)
  expect(new Set(CORE_GRID.map((c) => c.id)).size).toBe(16)
  expect(CORE_GRID.length * RUNS_PER_CELL).toBe(400)
})

test('cells can be picked by name; a typo is refused, not silently skipped', () => {
  expect(selectedCells('cut-5, flapping-300').map((c) => c.id)).toEqual(['cut-5', 'flapping-300'])
  expect(selectedCells(undefined).length).toBe(16)
  expect(() => selectedCells('cut-6')).toThrow('unknown cell(s): cut-6')
})

test('seeds repeat exactly, so a reference run can replay the same taps', () => {
  expect(seedFor('cut-5', 3)).toBe(seedFor('cut-5', 3))
  expect(seedFor('cut-5', 3)).not.toBe(seedFor('cut-5', 4))
  const a = rng(42), b = rng(42)
  const xs = Array.from({ length: 5 }, a)
  expect(Array.from({ length: 5 }, b)).toEqual(xs)
  expect(xs.every((x) => x >= 0 && x < 1)).toBe(true)
})

test('each ablation sets exactly one VITE_ABLATE_ setting; the full design sets none', () => {
  expect(ablationEnv()).toEqual({})
  for (const id of Object.keys(ABLATIONS) as (keyof typeof ABLATIONS)[]) {
    const env = ablationEnv(id)
    expect(Object.keys(env)).toHaveLength(1)
    expect(Object.keys(env)[0]).toMatch(/^VITE_ABLATE_/)
  }
})

test('tap log CSV has the header the oracle expects and escapes commas and quotes', () => {
  const log = new TapLog()
  log.taps.push({ key: 'k1', action: 'arrived', ticket_id: 't1', code: 'A-001', occurred_at: '2026-12-11T08:00:00.000Z' })
  log.taps.push({ key: 'k,2', action: 'seen', ticket_id: 't"2', code: 'A-002', occurred_at: '2026-12-11T08:00:01.000Z' })
  expect(log.toCsv()).toBe('key,action,ticket_id,occurred_at\nk1,arrived,t1,2026-12-11T08:00:00.000Z\n"k,2",seen,"t""2",2026-12-11T08:00:01.000Z\n')
})
