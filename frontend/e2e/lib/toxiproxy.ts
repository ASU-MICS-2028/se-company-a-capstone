// A small client for Toxiproxy's HTTP API (https://github.com/Shopify/toxiproxy#http-api).
// Toxiproxy sits between the board and the API, so the browser sees real network failures:
// refused connections, connections reset mid-reply and slow replies. Not a flag inside the app.

export interface ProxyConfig {
  name: string
  /** Where the board connects, e.g. 0.0.0.0:18000. */
  listen: string
  /** The real API, e.g. api:8000 inside compose. */
  upstream: string
  enabled?: boolean
}

export interface Toxic {
  name: string
  type: 'latency' | 'timeout' | 'reset_peer' | 'limit_data' | 'bandwidth' | 'slow_close' | 'slicer'
  stream?: 'upstream' | 'downstream'
  toxicity?: number
  attributes: Record<string, number>
}

export class ToxiproxyError extends Error {
  constructor(
    readonly status: number,
    readonly body: string,
    what: string,
  ) {
    super(`Toxiproxy ${what} failed with ${status}: ${body}`)
  }
}

export class Toxiproxy {
  /** `apiUrl` is Toxiproxy's own control port, 8474 by default. */
  constructor(readonly apiUrl = process.env.TOXIPROXY_URL ?? 'http://localhost:8474') {}

  private async call(method: string, path: string, body?: unknown): Promise<unknown> {
    const res = await fetch(new URL(path, this.apiUrl), {
      method,
      headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    })
    const text = await res.text()
    if (!res.ok) throw new ToxiproxyError(res.status, text, `${method} ${path}`)
    return text ? JSON.parse(text) : null
  }

  version = () => this.call('GET', '/version')

  /** Create or replace proxies, so a run always starts from the same set. */
  populate = (proxies: ProxyConfig[]) => this.call('POST', '/populate', proxies)

  /** Enable every proxy and remove every toxic. Called before and after each run. */
  reset = () => this.call('POST', '/reset')

  /** A clean cut: Toxiproxy closes every open connection and refuses new ones. */
  disable = (proxy: string) => this.call('POST', `/proxies/${proxy}`, { enabled: false })

  enable = (proxy: string) => this.call('POST', `/proxies/${proxy}`, { enabled: true })

  addToxic = (proxy: string, toxic: Toxic) => this.call('POST', `/proxies/${proxy}/toxics`, toxic)

  updateToxic = (proxy: string, name: string, attributes: Record<string, number>) =>
    this.call('POST', `/proxies/${proxy}/toxics/${name}`, { attributes })

  removeToxic = (proxy: string, name: string) => this.call('DELETE', `/proxies/${proxy}/toxics/${name}`)
}

/** The one proxy the experiment uses: the board's link to the API. */
export const API_PROXY = 'twen-api'
