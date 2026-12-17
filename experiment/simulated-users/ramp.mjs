// Load on the local stack from stack.sh, with no browsers: how the API answers as more patients arrive at once.
//   node experiment/simulated-users/ramp.mjs limits   with the default limits: when does one address get 429?
//   node experiment/simulated-users/ramp.mjs ramp     with the limits raised: 10, 50, 100, 200 and 300 at once
// Each level starts from empty tickets, so the day's 900 cloud codes never run out. Phones are throwaway, never saved.
import { execFileSync } from 'node:child_process'
import { createHmac } from 'node:crypto'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'

const API = process.env.SIM_API ?? 'http://localhost:8000'
const SECRET = readFileSync(`${process.env.TMPDIR ?? tmpdir()}/twen-sim/secrets`, 'utf8').match(/^USSD=(.*)$/m)[1]
const OUT = new URL('./results/', import.meta.url)
const LEVELS = (process.env.SIM_LEVELS ?? '10,50,100,200,300').split(',').map(Number)
const phone = (i) => `+23321${String(1_000_000 + i).slice(-7)}`

async function timed(fn) {
  const t = performance.now()
  try { const status = await fn(); return { status, ms: performance.now() - t } } catch { return { status: 0, ms: performance.now() - t } }
}
const join = (i, out) => timed(async () => {
  const res = await fetch(`${API}/clinics/demo-opd/web-tickets`, { method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ phone: phone(i), travelBand: '30_60', language: 'en' }) })
  if (res.ok) out.push((await res.json()).id)
  else await res.arrayBuffer()
  return res.status
})
const read = (id) => timed(async () => { const r = await fetch(`${API}/web-tickets/${id}`); await r.arrayBuffer(); return r.status })
async function ussdJoin(i) {
  // One whole dial: menu, "1", band "3". The three steps one after another, as a phone sends them.
  const session = `ramp-${i}-${Date.now()}`
  const steps = []
  for (const path of [[], ['1'], ['1', '3']]) {
    steps.push(await timed(async () => {
      const body = JSON.stringify({ session_id: session, phone: phone(100_000 + i), path, simulated: false })
      const ts = String(Math.floor(Date.now() / 1000))
      const sig = createHmac('sha256', SECRET).update(`${ts}.${body}`).digest('hex')
      const r = await fetch(`${API}/ussd/shared`, { method: 'POST', body, headers: { 'content-type': 'application/json', 'X-USSD-Timestamp': ts, 'X-USSD-Signature': sig } })
      const j = await r.json()
      return r.ok && !j.message.startsWith('Sorry') ? r.status : 599 // the apology counts as a failure
    }))
  }
  return steps
}

const pct = (xs, q) => { const s = [...xs].sort((a, b) => a - b); return s.length ? s[Math.min(s.length - 1, Math.ceil(q * s.length) - 1)] : NaN }
function summary(level, what, rs, wallMs) {
  const ok = rs.filter((r) => r.status >= 200 && r.status < 300)
  const ms = ok.map((r) => r.ms)
  return { level, what, requests: rs.length, ok: ok.length, errors: rs.length - ok.length,
    statuses: [...new Set(rs.map((r) => r.status))].sort().join(' '), p50_ms: Math.round(pct(ms, 0.5)),
    p95_ms: Math.round(pct(ms, 0.95)), max_ms: Math.round(Math.max(...ms)), wall_s: (wallMs / 1000).toFixed(2) }
}
const reset = () => execFileSync('docker', ['exec', 'twen-sim-db-1', 'psql', '-U', 'postgres', '-d', 'twen_test', '-qc',
  'truncate tickets, events, idempotency_keys, sms_outbox, ticket_counters, board_presence cascade'])

const rows = []
if (process.argv[2] === 'limits') {
  reset()
  const ids = []
  const joins = []
  for (let i = 0; i < 70; i++) joins.push(await join(i, ids))
  const first429 = joins.findIndex((r) => r.status === 429)
  rows.push({ test: 'web joins from one address, one after another', tried: 70, accepted: joins.filter((r) => r.status === 201).length,
    refused_429: joins.filter((r) => r.status === 429).length, first_refused: first429 + 1 })
  const reads = []
  for (let i = 0; i < 130; i++) reads.push(await read(ids[0]))
  rows.push({ test: 'ticket page reads from one address within a minute', tried: 130, accepted: reads.filter((r) => r.status === 200).length,
    refused_429: reads.filter((r) => r.status === 429).length, first_refused: reads.findIndex((r) => r.status === 429) + 1 })
  console.table(rows)
} else {
  for (const n of LEVELS) {
    reset()
    const ids = []
    let t = performance.now()
    const joins = await Promise.all(Array.from({ length: n }, (_, i) => join(i, ids)))
    rows.push(summary(n, 'web join', joins, performance.now() - t))
    t = performance.now()
    const reads = await Promise.all(Array.from({ length: n }, (_, i) => read(ids[i % Math.max(ids.length, 1)])))
    rows.push(summary(n, 'ticket page read', reads, performance.now() - t))
    t = performance.now()
    const dials = await Promise.all(Array.from({ length: n }, (_, i) => ussdJoin(i)))
    rows.push(summary(n, 'USSD step', dials.flat(), performance.now() - t))
    console.table(rows.slice(-3))
  }
}
mkdirSync(OUT, { recursive: true })
const cols = Object.keys(rows[0])
writeFileSync(new URL(process.argv[2] === 'limits' ? 'limits.csv' : 'ramp.csv', OUT),
  [cols.join(','), ...rows.map((r) => cols.map((c) => (/[",]/.test(String(r[c])) ? `"${String(r[c]).replace(/"/g, '""')}"` : r[c])).join(','))].join('\n') + '\n')
