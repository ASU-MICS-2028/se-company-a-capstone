// A stand-in for Toxiproxy's HTTP API that records every call, so the fault code can be tested
// without the real server. It answers like Toxiproxy does for the calls the harness makes.
import { createServer, type Server } from 'node:http'
import type { AddressInfo } from 'node:net'

export interface Call {
  method: string
  path: string
  body: unknown
}

export async function fakeToxiproxy() {
  const calls: Call[] = []
  const toxics = new Map<string, unknown>()
  const server: Server = createServer((req, res) => {
    let raw = ''
    req.on('data', (c) => (raw += c))
    req.on('end', () => {
      const body = raw ? JSON.parse(raw) : null
      const path = req.url ?? ''
      calls.push({ method: req.method ?? '', path, body })
      const reply = (status: number, json?: unknown) => {
        res.writeHead(status, { 'Content-Type': 'application/json' })
        res.end(json === undefined ? '' : JSON.stringify(json))
      }
      if (path === '/reset') {
        toxics.clear()
        return reply(204)
      }
      if (path === '/proxies/missing' || path.startsWith('/proxies/missing/')) return reply(404, { error: 'proxy not found', status: 404 })
      const toxicAdd = path.match(/^\/proxies\/([^/]+)\/toxics$/)
      if (toxicAdd && req.method === 'POST') {
        const name = (body as { name: string }).name
        if (toxics.has(name)) return reply(409, { error: 'toxic already exists', status: 409 })
        toxics.set(name, body)
        return reply(200, body)
      }
      return reply(200, body ?? {})
    })
  })
  await new Promise<void>((r) => server.listen(0, '127.0.0.1', r))
  const { port } = server.address() as AddressInfo
  return {
    url: `http://127.0.0.1:${port}`,
    calls,
    toxics,
    close: () => new Promise<void>((r) => server.close(() => r())),
  }
}
