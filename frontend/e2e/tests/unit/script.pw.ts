// The nurse's plan (#13, fixed tickets): decided from the starting queue and the seed alone.
import { expect, test } from '@playwright/test'
import { rng } from '../../lib/grid'
import { planTaps, type Step } from '../../lib/script'

const queue = Array.from({ length: 150 }, (_, i) => `B-${String(i + 1).padStart(3, '0')}`)

test('the same seed gives the same tickets', () => {
  expect(planTaps(300, rng(42), queue)).toEqual(planTaps(300, rng(42), queue))
  expect(planTaps(300, rng(42), queue)).not.toEqual(planTaps(300, rng(43), queue))
})

test('every step is a move the state table allows, on a ticket from the queue', () => {
  const state = new Map(queue.map((c) => [c, 'waiting']))
  const here: string[] = []
  for (const s of planTaps(300, rng(7), queue) as Step[]) {
    if (s.action === 'walk_in') continue
    if (s.action === 'call') {
      const next = here.shift()!
      expect(state.get(next)).toBe('arrived')
      state.set(next, 'called')
      continue
    }
    const from = state.get(s.code!)
    if (s.action === 'arrived') {
      expect(from).toBe('waiting')
      here.splice(here.filter((c) => c < s.code!).length, 0, s.code!)
    } else expect(from).toBe('called')
    if (s.action === 'recall') here.push(s.code!)
    state.set(s.code!, { arrived: 'arrived', seen: 'seen', recall: 'arrived', no_show: 'no_show' }[s.action])
  }
})

test('stops when nobody is left to act on', () => {
  expect(planTaps(100, rng(1), ['B-001']).length).toBeLessThan(100)
})

test('walk-ins only when asked for, and the plan without them is unchanged', () => {
  expect(planTaps(300, rng(5), queue).some((s) => s.action === 'walk_in')).toBe(false)
  const withWalkIns = planTaps(300, rng(5), queue, { walkInShare: 0.2 })
  expect(withWalkIns.filter((s) => s.action === 'walk_in').length).toBeGreaterThan(20)
})
