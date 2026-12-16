// Read a network probe CSV (scripts/network_probe.py, #94) into slots that the "measured" fault replays.
// Columns: at_utc,network,ok,status,rtt_ms,error. Only times and results: no phone numbers or names.

export interface TraceSlot {
  ok: boolean
  /** Round-trip time in ms. 0 when the request failed. */
  rttMs: number
  /** How long this row stands for: the gap to the next row (the probe's interval, 10 s by default). */
  durationMs: number
}

export function parseTrace(csv: string, defaultGapMs = 10_000): TraceSlot[] {
  const lines = csv.split(/\r?\n/).filter((l) => l.trim() !== '')
  if (lines.length === 0) return []
  const header = lines[0].split(',').map((h) => h.trim())
  const col = (name: string) => {
    const i = header.indexOf(name)
    if (i < 0) throw new Error(`trace CSV has no "${name}" column (got: ${header.join(', ')})`)
    return i
  }
  const [atI, okI, rttI] = [col('at_utc'), col('ok'), col('rtt_ms')]

  const rows = lines.slice(1).map((line, n) => {
    const cells = line.split(',')
    const at = Date.parse(cells[atI])
    if (Number.isNaN(at)) throw new Error(`trace row ${n + 2}: bad time "${cells[atI]}"`)
    const ok = cells[okI] === '1'
    const rtt = cells[rttI]?.trim() ? Number(cells[rttI]) : Number.NaN
    if (ok && !(rtt >= 0)) throw new Error(`trace row ${n + 2}: ok but no round-trip time`)
    return { at, ok, rttMs: ok ? rtt : 0 }
  })

  return rows.map((r, i) => {
    const next = rows[i + 1]
    // A gap longer than 3 intervals means the probe stopped (laptop asleep, Ctrl+C): don't stretch the slot.
    const gap = next ? next.at - r.at : defaultGapMs
    const durationMs = gap > 0 && gap <= defaultGapMs * 3 ? gap : defaultGapMs
    return { ok: r.ok, rttMs: r.rttMs, durationMs }
  })
}

/** Summary for the paper's description of the network: share of failed slots and median round trip. */
export function describeTrace(slots: TraceSlot[]) {
  const ok = slots.filter((s) => s.ok).map((s) => s.rttMs).sort((a, b) => a - b)
  const median = ok.length === 0 ? null : ok.length % 2 ? ok[(ok.length - 1) / 2] : (ok[ok.length / 2 - 1] + ok[ok.length / 2]) / 2
  return { slots: slots.length, failedShare: slots.length === 0 ? 0 : 1 - ok.length / slots.length, medianRttMs: median }
}

/** Where each run of failed slots starts: the "measured-burst" cells start their replay at one of these. */
export function failureStarts(slots: TraceSlot[]): number[] {
  return slots.flatMap((s, i) => (!s.ok && (i === 0 || slots[i - 1].ok) ? [i] : []))
}
