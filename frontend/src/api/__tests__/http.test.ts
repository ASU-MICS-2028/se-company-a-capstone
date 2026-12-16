// The HTTP client (#18) against a fake fetch: the right request goes out, and answers and failures
// come back in the same shapes as from the mock, so the board and the offline outbox need no changes.
import { describe, expect, it, vi } from 'vitest'
import { createHttpApi } from '../http'
import { ApiError } from '../types'

type Sent = { url: string; init: RequestInit }

function fakeServer(status: number, body?: unknown, contentType = 'application/json') {
  const sent: Sent[] = []
  const fetch = vi.fn(async (url: RequestInfo | URL, init?: RequestInit) => {
    sent.push({ url: String(url), init: init ?? {} })
    const text = body === undefined ? null : typeof body === 'string' ? body : JSON.stringify(body)
    return new Response(text, { status, headers: { 'Content-Type': contentType } })
  }) as unknown as typeof globalThis.fetch
  return { sent, fetch }
}

const headersOf = (s: Sent) => s.init.headers as Record<string, string>
const ticket = { id: 't1', code: 'B-001', status: 'arrived' }

describe('HTTP API client', () => {
  it('signs in without a staff token, and sets today’s service with one (v0.2.5)', async () => {
    const server = fakeServer(200, { token: 'new' })
    const api = createHttpApi({ baseUrl: '/api', staffToken: () => 'old', fetch: server.fetch })
    await api.login('nurse', 'pw')
    await api.setServiceStatus('demo-opd', { prescriberIn: false, note: 'Nurses are in.' }, 'key-2')
    const [login, status] = server.sent
    expect([login.url, login.init.method, headersOf(login).Authorization]).toEqual(['/api/auth/login', 'POST', undefined])
    expect(JSON.parse(login.init.body as string)).toEqual({ username: 'nurse', password: 'pw' })
    expect([status.url, status.init.method, headersOf(status).Authorization]).toEqual(['/api/clinics/demo-opd/status', 'PUT', 'Bearer old'])
    expect(headersOf(status)['Idempotency-Key']).toBe('key-2')
  })

  it('sends the staff token, the idempotency key and the tap time on a move', async () => {
    const server = fakeServer(200, ticket)
    const api = createHttpApi({ baseUrl: '/api/', staffToken: () => 'tok', fetch: server.fetch })
    const answer = await api.markArrived('t1', 'key-1', '2026-12-05T09:00:00Z')
    expect(answer).toEqual(ticket)
    const [s] = server.sent
    expect(s.url).toBe('/api/tickets/t1/arrived')
    expect(s.init.method).toBe('POST')
    expect(headersOf(s).Authorization).toBe('Bearer tok')
    expect(headersOf(s)['Idempotency-Key']).toBe('key-1')
    expect(JSON.parse(s.init.body as string)).toEqual({ occurredAt: '2026-12-05T09:00:00Z' })
  })

  it('sends no body on a move made online (no time to send)', async () => {
    const server = fakeServer(200, ticket)
    await createHttpApi({ baseUrl: '/api', fetch: server.fetch }).markSeen('t1')
    expect(server.sent[0].init.body).toBeUndefined()
    expect(headersOf(server.sent[0])['Content-Type']).toBeUndefined()
    expect(headersOf(server.sent[0])['Idempotency-Key']).toBeUndefined()
  })

  it('maps each move to its contract path', async () => {
    const server = fakeServer(200, ticket)
    const api = createHttpApi({ baseUrl: '', fetch: server.fetch })
    await api.callTicket('a')
    await api.markNoShow('a')
    await api.recallTicket('a')
    await api.cancelTicket('a')
    await api.callNext('demo-opd')
    expect(server.sent.map((s) => s.url)).toEqual([
      '/tickets/a/call',
      '/tickets/a/no-show',
      '/tickets/a/recall',
      '/tickets/a/cancel',
      '/clinics/demo-opd/queue/call-next',
    ])
  })

  it('returns null when call-next answers 204 (nobody has checked in)', async () => {
    const server = fakeServer(204)
    expect(await createHttpApi({ baseUrl: '', fetch: server.fetch }).callNext('demo-opd')).toBeNull()
  })

  it('sends the status filter comma-separated, and after and pending on the event poll', async () => {
    const server = fakeServer(200, { events: [{ seq: 4 }] })
    const api = createHttpApi({ baseUrl: '', fetch: server.fetch })
    expect(await api.listEvents('demo-opd', 3, 0)).toEqual([{ seq: 4 }])
    await api.listEvents('demo-opd')
    expect(server.sent[0].url).toBe('/clinics/demo-opd/events?after=3&pending=0')
    expect(server.sent[1].url).toBe('/clinics/demo-opd/events')
    const queue = fakeServer(200, { tickets: [] })
    await createHttpApi({ baseUrl: '', fetch: queue.fetch }).getQueue('demo-opd', ['waiting', 'arrived'])
    expect(queue.sent[0].url).toBe('/clinics/demo-opd/queue?status=waiting%2Carrived')
  })

  it('adds occurredAt to an override and to a desk ticket, keeping their fields', async () => {
    const server = fakeServer(200, ticket)
    const api = createHttpApi({ baseUrl: '', fetch: server.fetch })
    await api.overridePosition('a', { reason: 'pregnant', toPosition: 1 }, 'k', '2026-12-05T09:00:00Z')
    await api.createTicket('demo-opd', { language: 'en', waitOffSite: false, id: 'x', code: 'B-901' }, 'k2')
    expect(JSON.parse(server.sent[0].init.body as string)).toEqual({ reason: 'pregnant', toPosition: 1, occurredAt: '2026-12-05T09:00:00Z' })
    expect(JSON.parse(server.sent[1].init.body as string)).toEqual({ language: 'en', waitOffSite: false, id: 'x', code: 'B-901' })
  })

  it('never sends the staff token on the patient calls', async () => {
    const server = fakeServer(201, { id: 'w1' })
    const api = createHttpApi({ baseUrl: '', staffToken: () => 'tok', fetch: server.fetch })
    await api.joinFromWeb('demo-opd', { phone: '+233244000111', travelBand: 'under_15', language: 'en' }, 'k')
    await api.getWebTicket('w1')
    for (const s of server.sent) expect(headersOf(s).Authorization).toBeUndefined()
    expect(server.sent[0].url).toBe('/clinics/demo-opd/web-tickets')
    expect(server.sent[1].url).toBe('/web-tickets/w1')
  })

  it('reads the token on every call, so signing in again works at once', async () => {
    const server = fakeServer(200, {})
    let token = 'old'
    const api = createHttpApi({ baseUrl: '', staffToken: () => token, fetch: server.fetch })
    await api.getClinic('demo-opd')
    token = 'new'
    await api.getClinic('demo-opd')
    expect(server.sent.map((s) => headersOf(s).Authorization)).toEqual(['Bearer old', 'Bearer new'])
  })

  it('turns a problem+json answer into an ApiError with its type and extra fields', async () => {
    const problem = { type: 'urn:twen:problem:day-closed', title: 'Day closed', status: 409, detail: 'From a closed day.', ticket }
    const server = fakeServer(409, problem, 'application/problem+json')
    const error = await createHttpApi({ baseUrl: '', fetch: server.fetch }).markSeen('t1').catch((e) => e)
    expect(error).toBeInstanceOf(ApiError)
    expect(error.status).toBe(409)
    expect(error.problem.type).toBe('urn:twen:problem:day-closed')
    expect(error.problem.ticket).toEqual(ticket)
    expect(error.message).toBe('From a closed day.')
  })

  it('makes an ApiError even when something in between answers with HTML', async () => {
    const server = fakeServer(502, '<html>Bad gateway</html>', 'text/html')
    const error = await createHttpApi({ baseUrl: '', fetch: server.fetch }).getClinic('demo-opd').catch((e) => e)
    expect(error).toBeInstanceOf(ApiError)
    expect(error.status).toBe(502)
  })

  it('lets a network failure through as a TypeError, which the offline board reads as "no connection"', async () => {
    const fetch = vi.fn(async () => {
      throw new TypeError('Failed to fetch')
    }) as unknown as typeof globalThis.fetch
    const error = await createHttpApi({ baseUrl: '', fetch }).markArrived('t1', 'k').catch((e) => e)
    expect(error).toBeInstanceOf(TypeError)
    expect(error).not.toBeInstanceOf(ApiError)
  })

  it('escapes ids in the path', async () => {
    const server = fakeServer(200, ticket)
    await createHttpApi({ baseUrl: '', fetch: server.fetch }).markSeen('a/../b')
    expect(server.sent[0].url).toBe('/tickets/a%2F..%2Fb/seen')
  })
})

describe('HTTP API client: request timeout (#124)', () => {
  it('gives up on a request that never answers, as "no connection" (a TypeError)', async () => {
    const hang = vi.fn(() => new Promise<Response>(() => {})) as unknown as typeof globalThis.fetch
    const api = createHttpApi({ baseUrl: '/api', fetch: hang, timeoutMs: 20 })
    const error = await api.markArrived('t1', 'key-1').catch((e: unknown) => e)
    expect(error).toBeInstanceOf(TypeError)
    expect(error).not.toBeInstanceOf(ApiError)
  })

  it('gives every request a signal', async () => {
    const server = fakeServer(200, { id: 'demo-opd' })
    await createHttpApi({ baseUrl: '/api', fetch: server.fetch }).getClinic('demo-opd')
    expect(server.sent[0].init.signal).toBeInstanceOf(AbortSignal)
  })
})
