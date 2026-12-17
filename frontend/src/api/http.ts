// The real API client (#18): the same methods as the mock, sent over HTTP to the backend.
// client.ts picks this one when VITE_API_BASE_URL is set. Nothing else in the app changes.
//
// Errors come back the same way as from the mock, so the offline board treats them the same:
// - The backend answered with an error: an ApiError carrying its problem+json.
// - No answer at all (offline, server down, cut connection): fetch's own TypeError, untouched.
// - No answer in time (a link that stalls without dropping): also a TypeError, so it is "no connection" too.
import type { TwenApi } from './client'
import { ApiError, type Problem, type QueueEvent } from './types'

export interface HttpApiOptions {
  /** Where the API is, e.g. '/api' (the Vite proxy) or 'http://localhost:8000'. No slash at the end. */
  baseUrl: string
  /** For tests. Defaults to REQUEST_TIMEOUT_MS. */
  timeoutMs?: number
  /** The staff token, read on each call so a new sign-in takes effect at once. Patient calls send none. */
  staffToken?: () => string | null | undefined
  /** For tests. Defaults to the browser's fetch. */
  fetch?: typeof fetch
}

type Method = 'GET' | 'POST' | 'PUT'

/**
 * How long one request may take before the board treats it as "no connection" (#124). A weak mobile link
 * can stall without dropping, and with no limit the board waited for good, buttons disabled, outbox stuck.
 * 10 s: well above the slowest answers in our MTN probe (#13, under 1 s most of the night, 11 s once),
 * short enough that a nurse isn't left waiting. The tap stays in the outbox and is resent with the same
 * Idempotency-Key, so a write the server did apply is not applied twice.
 */
export const REQUEST_TIMEOUT_MS = 10_000

export function createHttpApi(options: HttpApiOptions): TwenApi {
  const base = options.baseUrl.replace(/\/+$/, '')
  const doFetch = options.fetch ?? ((input: RequestInfo | URL, init?: RequestInit) => fetch(input, init))

  async function call<T>(
    method: Method,
    path: string,
    { body, key, staff = true }: { body?: unknown; key?: string; staff?: boolean } = {},
  ): Promise<T> {
    const headers: Record<string, string> = { Accept: 'application/json, application/problem+json' }
    if (body !== undefined) headers['Content-Type'] = 'application/json'
    if (key) headers['Idempotency-Key'] = key
    const token = staff ? options.staffToken?.() : null
    if (token) headers.Authorization = `Bearer ${token}`

    // A network failure throws TypeError here, on purpose: the offline board reads it as "no connection".
    // A timeout is turned into the same TypeError.
    const signal = AbortSignal.timeout(options.timeoutMs ?? REQUEST_TIMEOUT_MS)
    const timedOut = new Promise<never>((_, reject) => signal.addEventListener('abort', () => reject(signal.reason)))
    let response: Response
    try {
      response = await Promise.race([
        doFetch(`${base}${path}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body), signal }),
        timedOut, // ends the wait even if a fetch ignores the signal
      ])
    } catch (e) {
      if (e instanceof DOMException && e.name === 'TimeoutError') throw new TypeError('Request timed out')
      throw e
    }

    if (response.status === 204) return null as T
    const text = await response.text()
    const data = text ? safeJson(text) : null
    if (response.ok) return data as T
    throw new ApiError(asProblem(response, data))
  }

  /** The optional body of a ticket move: only when there is a time to send (contract v0.2.1). */
  const when = (occurredAt?: string) => (occurredAt ? { occurredAt } : undefined)
  const id = encodeURIComponent

  return {
    getClinic: (clinicId) => call('GET', `/clinics/${id(clinicId)}`),
    getQueue: (clinicId, statuses) =>
      call('GET', `/clinics/${id(clinicId)}/queue${query({ status: statuses?.length ? statuses.join(',') : undefined })}`),
    // The contract wraps the list: { events: [...] }. The board asks again with the last seq to get more.
    listEvents: async (clinicId, after, pending) =>
      (await call<{ events: QueueEvent[] }>('GET', `/clinics/${id(clinicId)}/events${query({ after, pending })}`)).events,
    callNext: (clinicId, key) => call('POST', `/clinics/${id(clinicId)}/queue/call-next`, { key }),
    callTicket: (ticketId, key, at) => call('POST', `/tickets/${id(ticketId)}/call`, { key, body: when(at) }),
    markArrived: (ticketId, key, at) => call('POST', `/tickets/${id(ticketId)}/arrived`, { key, body: when(at) }),
    markSeen: (ticketId, key, at) => call('POST', `/tickets/${id(ticketId)}/seen`, { key, body: when(at) }),
    markNoShow: (ticketId, key, at) => call('POST', `/tickets/${id(ticketId)}/no-show`, { key, body: when(at) }),
    recallTicket: (ticketId, key, at) => call('POST', `/tickets/${id(ticketId)}/recall`, { key, body: when(at) }),
    cancelTicket: (ticketId, key, at) => call('POST', `/tickets/${id(ticketId)}/cancel`, { key, body: when(at) }),
    overridePosition: (ticketId, input, key, at) =>
      call('POST', `/tickets/${id(ticketId)}/override`, { key, body: at ? { ...input, occurredAt: at } : input }),
    createTicket: (clinicId, input, key, at) =>
      call('POST', `/clinics/${id(clinicId)}/tickets`, { key, body: at ? { ...input, occurredAt: at } : input }),

    setServiceStatus: (clinicId, input, key) => call('PUT', `/clinics/${id(clinicId)}/status`, { key, body: input }),
    login: (username, password) => call('POST', '/auth/login', { body: { username, password }, staff: false }),
    logout: () => call('POST', '/auth/logout'),

    // Patient web page: no login, so no token is sent even if this browser has one.
    joinFromWeb: (clinicId, input, key) =>
      call('POST', `/clinics/${id(clinicId)}/web-tickets`, { key, body: input, staff: false }),
    getWebTicket: (ticketId) => call('GET', `/web-tickets/${id(ticketId)}`, { staff: false }),
    cancelWebTicket: (ticketId, key) => call('POST', `/web-tickets/${id(ticketId)}/cancel`, { key, staff: false }),
  }
}

function query(params: Record<string, string | number | undefined>): string {
  const parts = Object.entries(params)
    .filter(([, v]) => v !== undefined)
    .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(String(v))}`)
  return parts.length ? `?${parts.join('&')}` : ''
}

function safeJson(text: string): unknown {
  try {
    return JSON.parse(text)
  } catch {
    return null
  }
}

/** The backend sends problem+json. If something in between (a proxy) sends HTML instead, still make a Problem. */
function asProblem(response: Response, data: unknown): Problem {
  if (data && typeof data === 'object' && 'title' in data) {
    return { ...(data as Problem), status: response.status }
  }
  return { type: 'about:blank', title: response.statusText || `HTTP ${response.status}`, status: response.status }
}
