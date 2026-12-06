// The oracle's input, built from what the HARNESS meant to do, not from what the board saved
// (Joseph's review on PR #96). The board only supplies each tap's idempotency key and ticket UUID.
// If the board saved a tap with the wrong ticket, the wrong action or the wrong time (ablations A2
// and A3 do exactly that), it shows up here as a mismatch instead of passing into the oracle.
import type { Action, Intended } from './board'
import type { Tap } from './tapLog'

/** The board's command kind for each harness action. */
const KIND: Record<Action, string> = { call: 'call', arrived: 'arrived', seen: 'seen', no_show: 'no_show', recall: 'recall', walk_in: 'create' }

export interface OracleRow {
  key: string
  /** In the board's words (arrived, call, seen, no_show, recall, create), as before. */
  action: string
  ticket_id: string
  /** The harness's clock at the tap. */
  occurred_at: string
}

export interface Mismatch {
  seq: number
  problem: string
}

export interface OracleLogOptions {
  /** How far the board's occurredAt may be from the harness's time. 1 s in the review. */
  toleranceMs?: number
  /** For S3: the board's clock is set this far ahead (negative: behind) on purpose. */
  boardClockOffsetMs?: number
}

/**
 * Pair the n-th intended tap with the n-th command the board saved: one tap makes one command, in
 * order. Any tap with no command, any command with no tap, and any pair that disagrees is a mismatch.
 */
export function buildOracleLog(intended: Intended[], taps: Tap[], opts: OracleLogOptions = {}) {
  const { toleranceMs = 1_000, boardClockOffsetMs = 0 } = opts
  const rows: OracleRow[] = []
  const mismatches: Mismatch[] = []
  const n = Math.max(intended.length, taps.length)
  for (let i = 0; i < n; i++) {
    const want = intended[i]
    const got = taps[i]
    if (!want) {
      mismatches.push({ seq: -1, problem: `the board saved a command nobody tapped: ${got.action} ${got.code} (key ${got.key})` })
      continue
    }
    if (!got) {
      mismatches.push({ seq: want.seq, problem: `tap ${want.seq} (${want.action} ${want.code ?? ''}) never reached the outbox` })
      continue
    }
    if (got.action !== KIND[want.action]) mismatches.push({ seq: want.seq, problem: `tap ${want.seq}: meant ${want.action}, board saved ${got.action}` })
    // A walk-in's code comes from the board (B-901 offline, "New walk-in" online), so there is nothing to compare.
    if (want.action !== 'walk_in' && got.code !== want.code)
      mismatches.push({ seq: want.seq, problem: `tap ${want.seq}: meant ${want.action} on ${want.code}, board saved it on ${got.code}` })
    const drift = Date.parse(got.occurred_at) - boardClockOffsetMs - Date.parse(want.at)
    if (!(Math.abs(drift) <= toleranceMs))
      mismatches.push({ seq: want.seq, problem: `tap ${want.seq}: board's occurredAt is ${Math.round(drift)} ms from the harness's time` })
    rows.push({ key: got.key, action: KIND[want.action], ticket_id: got.ticket_id, occurred_at: want.at })
  }
  return { rows, mismatches }
}

export function oracleCsv(rows: OracleRow[]): string {
  const esc = (v: string) => (/[",\n]/.test(v) ? `"${v.replaceAll('"', '""')}"` : v)
  return ['key,action,ticket_id,occurred_at', ...rows.map((r) => [r.key, r.action, r.ticket_id, r.occurred_at].map((v) => esc(String(v ?? ''))).join(','))].join('\n') + '\n'
}
