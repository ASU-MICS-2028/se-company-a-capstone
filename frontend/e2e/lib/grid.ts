// What to run, straight from the experiment plan (docs/quality/offline-board-experiment.md, #92).
import type { FaultKind } from './faults'

export const OUTAGE_SIZES = [5, 25, 100, 300] as const
export const FAULTS: FaultKind[] = ['cut', 'lost-replies', 'flapping', 'measured']
export const RUNS_PER_CELL = 25

export interface Cell {
  id: string
  outageActions: number
  fault: FaultKind
}

/** The core grid: 4 outage sizes × 4 faults = 16 cells. */
export const CORE_GRID: Cell[] = OUTAGE_SIZES.flatMap((n) => FAULTS.map((fault) => ({ id: `${fault}-${n}`, outageActions: n, fault })))

/**
 * Ablations (RQ2). Each one is a build setting the board reads ONLY in test builds; a production
 * build never sets them. The board code that reads them lands with #78 (the outbox), not here.
 */
export const ABLATIONS = {
  A1: { env: 'VITE_ABLATE_IDEMPOTENCY', removes: 'Idempotency key on replay' },
  A2: { env: 'VITE_ABLATE_CALL_THIS_TICKET', removes: '"Call this ticket" (replays "call next" instead)' },
  A3: { env: 'VITE_ABLATE_OCCURRED_AT', removes: 'occurredAt (the server stamps its own time)' },
  A4: { env: 'VITE_ABLATE_TEXT_HOLD', removes: 'The text hold (the board never reports pending changes)' },
  // Not one rule but all of them: the plan's online-only comparison board (no outbox, one try per tap).
  O: { env: 'VITE_ABLATE_ONLINE_ONLY', removes: 'The offline mode: an online-only board' },
} as const
export type AblationId = keyof typeof ABLATIONS

/** Ablations run on the 25- and 100-action cells only, 10 runs each. */
export const ABLATION_SIZES = [25, 100] as const
export const RUNS_PER_ABLATION = 10

/** Build env for one ablation, or none for the full design. */
export function ablationEnv(id?: AblationId): Record<string, string> {
  return id ? { [ABLATIONS[id].env]: '1' } : {}
}

/**
 * A small seeded random number generator (mulberry32), so a run's choices of who to tap can be
 * repeated exactly: the reference run with no outage uses the same seed as the outage run, which is
 * what the "silent differences" measure compares against.
 */
export function rng(seed: number) {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = a
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

/** One run's seed, from its cell and number, so run 7 of a cell is the same on every machine. */
export function seedFor(cellId: string, run: number): number {
  let h = 2166136261
  for (const ch of `${cellId}#${run}`) h = Math.imul(h ^ ch.charCodeAt(0), 16777619)
  return h >>> 0
}

/** Cells outside the plan's grid, added after round 2's analysis (#13): lost replies on many requests. */
export const EXTRA_CELLS: Cell[] = [
  ...[25, 100].map((n): Cell => ({ id: `lost-replies-many-${n}`, outageActions: n, fault: 'lost-replies-many' })),
  // H4 (#13): the measured trace replayed from the start of one of its failure runs, so every run has a real outage.
  { id: 'measured-burst-100', outageActions: 100, fault: 'measured' },
]

/** Pick the run's cells from env, e.g. TWEN_CELLS=cut-5,lost-replies-25. Empty means all 16. */
export function selectedCells(env = process.env.TWEN_CELLS): Cell[] {
  if (!env) return CORE_GRID
  const wanted = env.split(',').map((s) => s.trim())
  const known = [...CORE_GRID, ...EXTRA_CELLS]
  const unknown = wanted.filter((w) => !known.some((c) => c.id === w))
  if (unknown.length) throw new Error(`unknown cell(s): ${unknown.join(', ')}. Known: ${known.map((c) => c.id).join(', ')}`)
  return known.filter((c) => wanted.includes(c.id))
}
