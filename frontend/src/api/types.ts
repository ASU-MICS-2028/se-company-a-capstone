// Short names for the types generated from Eric's API contract (docs/architecture/openapi.yaml).
// Never edit schema.d.ts by hand: run `npm run gen:api` after the contract changes.
import type { components } from './schema'

type S = components['schemas']

export type Ticket = S['Ticket']
export type TicketStatus = S['TicketStatus']
export type Channel = Ticket['channel']
export type TravelBand = S['TravelBand']
export type WaitRange = S['WaitRange']
export type Clinic = S['Clinic']
export type QueueEvent = S['Event']
export type OverrideInput = S['OverrideInput']
export type DeskTicketInput = S['DeskTicketInput']
/**
 * A desk ticket as the board sends it. `id` is made on the device, so a replay can't issue it twice.
 * `code` is only sent for a ticket issued offline, from the reserved block B-901 to B-999.
 * Both are contract additions agreed on #77.
 */
export type DeskTicketCreate = DeskTicketInput & { id?: string; code?: string }
export type WebTicketInput = S['WebTicketInput']
export type PublicTicket = S['PublicTicket']
export type Problem = S['Problem']
export type ServiceStatus = S['ServiceStatus']
export type ServiceStatusInput = S['ServiceStatusInput']
export type StaffRole = S['StaffRole']
export type LoginResult = S['LoginResult']
/** The signed-in staff user, as login returns it (contract v0.2.5). */
export type StaffProfile = LoginResult['staff']

export interface QueueResponse {
  clinicId: string
  generatedAt: string
  tickets: Ticket[]
}

/** An error the API answered with (application/problem+json). */
export class ApiError extends Error {
  readonly status: number
  readonly problem: Problem

  constructor(problem: Problem) {
    super(problem.detail ?? problem.title)
    this.name = 'ApiError'
    this.status = problem.status
    this.problem = problem
  }
}
