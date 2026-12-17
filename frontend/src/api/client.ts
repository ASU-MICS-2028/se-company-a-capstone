// The ONE place the screens get data from. Screens call `api.*` and never fetch directly.
// With VITE_API_BASE_URL set (e.g. `/api`, which Vite passes on to the backend), `api` is the real backend (#18).
// Without it, `api` is the in-memory mock, so the board still runs with no backend at all.
import type { Clinic, DeskTicketCreate, LoginResult, OverrideInput, PublicTicket, QueueEvent, QueueResponse, ServiceStatus, ServiceStatusInput, Ticket, TicketStatus, WebTicketInput } from './types'
import { createMockApi } from './mock'
import { createHttpApi } from './http'
import { failWhenOffline } from '../offline/failWhenOffline'

/**
 * Every staff write takes an optional `idempotencyKey` (the contract's `Idempotency-Key` header).
 * Sending the same key again returns the first answer instead of acting twice, which makes a retry
 * on a weak network safe. The board makes one key per tap and reuses it for every resend of that tap.
 *
 * Every staff write also takes an optional `occurredAt`: when staff tapped. After an outage the board
 * sends its saved actions late, and the log must keep the real time (decision PR #77, a contract addition).
 */
export interface TwenApi {
  /** GET /clinics/{clinicId} */
  getClinic(clinicId: string): Promise<Clinic>
  /** GET /clinics/{clinicId}/queue. Defaults to the active tickets, in calling order. */
  getQueue(clinicId: string, statuses?: TicketStatus[]): Promise<QueueResponse>
  /**
   * GET /clinics/{clinicId}/events?after=&pending=. `pending` is sent only by the front desk's board:
   * how many taps it still has to send (contract v0.2.1). Above 0, the cloud holds "come now" texts.
   */
  listEvents(clinicId: string, after?: number, pending?: number): Promise<QueueEvent[]>
  /** POST /clinics/{clinicId}/queue/call-next. Null means 204: nobody has checked in. */
  callNext(clinicId: string, idempotencyKey?: string): Promise<Ticket | null>
  /**
   * POST /tickets/{ticketId}/call: call THIS ticket (a contract addition, decision PR #77). The board
   * chooses who is next from its own copy, so replaying it after an outage calls the same person.
   */
  callTicket(ticketId: string, idempotencyKey?: string, occurredAt?: string): Promise<Ticket>
  /** POST /tickets/{ticketId}/arrived (check in) */
  markArrived(ticketId: string, idempotencyKey?: string, occurredAt?: string): Promise<Ticket>
  /** POST /tickets/{ticketId}/seen (done) */
  markSeen(ticketId: string, idempotencyKey?: string, occurredAt?: string): Promise<Ticket>
  /** POST /tickets/{ticketId}/no-show (missed). Always a staff decision. */
  markNoShow(ticketId: string, idempotencyKey?: string, occurredAt?: string): Promise<Ticket>
  /** At desk → Arrived, behind everyone who is here. Not repeatable: a fresh key per tap. */
  recallTicket(ticketId: string, idempotencyKey?: string, occurredAt?: string): Promise<Ticket>
  /** POST /tickets/{ticketId}/override (move up, with a reason that is logged) */
  overridePosition(ticketId: string, input: OverrideInput, idempotencyKey?: string, occurredAt?: string): Promise<Ticket>
  /** POST /clinics/{clinicId}/tickets: issue a ticket at the desk (with `id` and, offline, `code`: #77). */
  createTicket(clinicId: string, input: DeskTicketCreate, idempotencyKey?: string, occurredAt?: string): Promise<Ticket>
  /** POST /tickets/{ticketId}/cancel */
  cancelTicket(ticketId: string, idempotencyKey?: string, occurredAt?: string): Promise<Ticket>
  /** PUT /clinics/{clinicId}/status: today's service, prescriber in or away (#54). Online only. */
  setServiceStatus(clinicId: string, input: ServiceStatusInput, idempotencyKey?: string): Promise<ServiceStatus>

  // Staff sign in and out (contract v0.2.5, #91).
  /** POST /auth/login. 401 for a wrong account or password. */
  login(username: string, password: string): Promise<LoginResult>
  /** POST /auth/logout: ends this session on the server. */
  logout(): Promise<void>

  // Patient web page: no login (contract tag `patient`).
  /** POST /clinics/{clinicId}/web-tickets. 409 if the phone already has a ticket (the answer says no more). */
  joinFromWeb(clinicId: string, input: WebTicketInput, idempotencyKey?: string): Promise<PublicTicket>
  /** GET /web-tickets/{ticketId}. 404 for USSD and desk tickets. */
  getWebTicket(ticketId: string): Promise<PublicTicket>
  /** POST /web-tickets/{ticketId}/cancel (v0.2.7). Waiting or notified only; 409 once checked in or called. */
  cancelWebTicket(ticketId: string, idempotencyKey?: string): Promise<PublicTicket>
}

/**
 * The staff token. Sign-in (#91) saves it here. Before login there were two other ways in, and both still work:
 * `VITE_STAFF_TOKEN` in `.env.local` (the demo script and the experiment harness) and a `#token=` link.
 */
export const STAFF_TOKEN_KEY = 'twen-staff-token'
/** Who signed in, as login returned it, for the sidebar and for hiding what the role may not do. */
export const STAFF_PROFILE_KEY = 'twen-staff-profile'

/**
 * On the deployed site the token is not in the bundle. Staff open `/staff#token=<token>` once per laptop: the token
 * is saved and the fragment taken out of the address bar. A browser never sends a fragment to the server, so the
 * token never reaches a log (decisions/2026-12-10-the-staff-token-reaches-the-board-by-a-link-fragment.md).
 */
export function saveTokenFromLink(): void {
  if (typeof location === 'undefined' || typeof localStorage === 'undefined') return
  const token = new URLSearchParams(location.hash.slice(1)).get('token')
  if (!token) return
  localStorage.setItem(STAFF_TOKEN_KEY, token)
  localStorage.removeItem(STAFF_PROFILE_KEY) // a link's token is not the account that signed in before
  history.replaceState(history.state, '', location.pathname + location.search)
}
saveTokenFromLink()

export const staffToken = () =>
  (typeof localStorage !== 'undefined' && localStorage.getItem(STAFF_TOKEN_KEY)) || import.meta.env.VITE_STAFF_TOKEN

const apiUrl: string | undefined = import.meta.env.VITE_API_BASE_URL

// The mock is wrapped so it fails like a real network call when the browser is offline.
// The HTTP client needs no wrapper: its fetch calls fail by themselves.
export const api: TwenApi = apiUrl ? createHttpApi({ baseUrl: apiUrl, staffToken }) : failWhenOffline(createMockApi())

/** The clinic this staff account belongs to. There is no clinic picker, by decision. */
export const CLINIC_ID = 'demo-opd'

/** A fresh key for one tap. */
export const newIdempotencyKey = () => crypto.randomUUID()
