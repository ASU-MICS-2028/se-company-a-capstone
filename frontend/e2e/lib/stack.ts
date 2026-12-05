// The pieces outside the browser for one run: Toxiproxy, and (from Eric, #92) a fresh database.
import { API_PROXY, Toxiproxy } from './toxiproxy'

export const env = {
  toxiproxyUrl: process.env.TOXIPROXY_URL ?? 'http://localhost:8474',
  /** The API as Toxiproxy reaches it. In compose on Linux the host is host.docker.internal. */
  apiUpstream: process.env.TWEN_API_UPSTREAM ?? 'host.docker.internal:8000',
  /** The API as the harness reaches it directly, never through the proxy (for checks after the run). */
  apiDirect: process.env.TWEN_API_URL,
  /** Optional: a command that gives the run a fresh database (Eric's piece, #92). Run before each run. */
  freshDbCommand: process.env.TWEN_FRESH_DB_CMD,
  /** Optional: a command that exports the run's events (Eric's piece). `{run}` is replaced by the run id. */
  exportCommand: process.env.TWEN_EXPORT_CMD,
}

/** Make sure Toxiproxy is up and the board's link to the API is healthy. */
export async function healthyLink(tp = new Toxiproxy(env.toxiproxyUrl)) {
  await tp.version()
  await tp.populate([{ name: API_PROXY, listen: '0.0.0.0:18000', upstream: env.apiUpstream, enabled: true }])
  await tp.reset()
  return tp
}

/** What the experiment needs that isn't there yet. Empty means the experiment can run. */
export async function missingPieces(): Promise<string[]> {
  const missing: string[] = []
  if (!env.apiDirect) missing.push('TWEN_API_URL is not set: there is no real backend to run against yet (#70, #76, #95)')
  else {
    const ok = await fetch(new URL('/health', env.apiDirect)).then((r) => r.ok, () => false)
    if (!ok) missing.push(`the API at ${env.apiDirect} does not answer /health`)
  }
  const tpOk = await fetch(new URL('/version', env.toxiproxyUrl)).then((r) => r.ok, () => false)
  if (!tpOk) missing.push(`Toxiproxy is not running at ${env.toxiproxyUrl} (docker compose -f frontend/e2e/toxiproxy/compose.yaml up -d)`)
  return missing
}
