// Test-only switches for the experiment's ablations (RQ2, docs/quality/offline-board-experiment.md).
// Each removes one rule so the experiment can show what breaks without it. Only the experiment harness
// sets them (frontend/e2e/lib/grid.ts, at build time); a production build never does, so every function
// here answers false and the board behaves as designed.
// ONLINE_ONLY is the plan's comparison board, not an ablation of one rule: no offline mode at all.
export type Ablation = 'IDEMPOTENCY' | 'CALL_THIS_TICKET' | 'OCCURRED_AT' | 'TEXT_HOLD' | 'ONLINE_ONLY'

/** True only in a build made with VITE_ABLATE_<name>=1. Read on each call, so tests can switch it. */
export function ablated(name: Ablation): boolean {
  return import.meta.env[`VITE_ABLATE_${name}`] === '1'
}
