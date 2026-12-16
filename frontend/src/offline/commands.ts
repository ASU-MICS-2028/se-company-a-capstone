// Every staff action on the board is saved as a "command" before it is sent (decision PR #77, point 3).
// A command is a small record of what staff did: which ticket, what action, when, and its own
// idempotency key. The same command can be applied to the local copy at once, and sent to the API
// later, as many times as needed, without happening twice.
import type { TwenApi } from '../api/client'
import type { DeskTicketCreate, OverrideInput, Ticket, TicketStatus } from '../api/types'
import { CLINIC_ID } from '../api/client'
import { maskPhone } from '../lib/format'
import { ablated } from './ablations'

interface Base {
  /** The Idempotency-Key. Made once, when staff tap, and reused for every resend. */
  key: string
  ticketId: string
  /** The ticket number, kept so the board can name the ticket even if it is gone from the list. */
  code: string
  /** When staff tapped, not when it reached the server (contract addition: `occurredAt`). */
  occurredAt: string
}

export type Command =
  | (Base & { kind: 'arrived' | 'seen' | 'no_show' | 'recall' })
  /**
   * Call a patient. `ticketId` is the board's own pick: who it shows as called at once.
   * `serverPicks` is set when staff tap while the board is online with nothing waiting to send. Then the
   * cloud chooses (`call-next`), so two laptops tapping at the same moment call two different patients
   * (Eric's note on #10, 10 Dec). Offline, it is left out, and the replay calls the board's pick
   * (`/tickets/{id}/call`, decision #77), so the same patient is called in the system as in the room.
   */
  | (Base & { kind: 'call'; serverPicks?: boolean })
  | (Base & { kind: 'override'; input: OverrideInput; fromPosition: number | null })
  /**
   * A desk ticket. `ticketId` is made on the device and sent as `input.id`. Offline, `input.code` is the
   * number from the reserved block; online the cloud gives the number and `code` reads "New walk-in"
   * until it answers. The full phone number is only in here, to be sent; the queue copy keeps it masked.
   */
  | (Base & { kind: 'create'; clinicId: string; input: DeskTicketCreate })

export type CommandKind = Command['kind']

/**
 * Send one command to the API. Online, "call" lets the cloud choose (`call-next`); a replay names the ticket
 * the board chose (contract addition: POST /tickets/{id}/call).
 */
export function sendCommand(api: TwenApi, c: Command): Promise<unknown> {
  // Experiment ablations only (./ablations.ts): A1 sends no Idempotency-Key, A3 no occurredAt.
  const key = ablated('IDEMPOTENCY') ? undefined : c.key
  const at = ablated('OCCURRED_AT') ? undefined : c.occurredAt
  switch (c.kind) {
    case 'arrived':
      return api.markArrived(c.ticketId, key, at)
    case 'call':
      if (c.serverPicks) return api.callNext(CLINIC_ID, key)
      // A2 replays "call next" (the cloud picks) instead of calling the ticket staff chose.
      return ablated('CALL_THIS_TICKET') ? api.callNext(CLINIC_ID, key) : api.callTicket(c.ticketId, key, at)
    case 'seen':
      return api.markSeen(c.ticketId, key, at)
    case 'no_show':
      return api.markNoShow(c.ticketId, key, at)
    case 'recall':
      return api.recallTicket(c.ticketId, key, at)
    case 'override':
      return api.overridePosition(c.ticketId, c.input, key, at)
    case 'create':
      return api.createTicket(c.clinicId, c.input, key, at)
  }
}

/** Tickets that hold a place in the calling order. */
const IN_LINE: TicketStatus[] = ['waiting', 'notified', 'arrived']

/** The line, in calling order. */
const lineOf = (tickets: Ticket[]) =>
  tickets
    .filter((t) => IN_LINE.includes(t.status))
    .sort((a, b) => (a.position ?? Infinity) - (b.position ?? Infinity) || a.issuedAt.localeCompare(b.issuedAt))

/**
 * A call the cloud chose (`serverPicks`) may have named someone other than the board's pick: another laptop
 * called that patient first. This is the same command, pointed at whom the cloud really called, or null when
 * the cloud called nobody (204). Any other command, or answer, is returned as it was.
 */
export function asAnswered(c: Command, answer: unknown): Command | null {
  if (c.kind !== 'call' || !c.serverPicks) return c
  if (answer === null) return null
  const t = answer as Ticket | undefined
  return t && typeof t.id === 'string' ? { ...c, ticketId: t.id, code: t.code } : c
}

/** A command with the full phone number taken out, for keeping after it has been sent or refused. */
export function withoutPhone(c: Command): Command {
  return c.kind === 'create' && c.input.phone ? { ...c, input: { ...c.input, phone: null } } : c
}

/**
 * Change the local copy the way the API will, so staff see the result at once, online or offline.
 * It follows the same rules as the API (the contract's state table). A command that doesn't fit
 * (say, checking in someone already at the desk) leaves the copy as it is; the API has the last word.
 * Places are renumbered 1, 2, 3... Predicted waits are left as they were until the next refresh.
 */
export function applyCommand(tickets: Ticket[], c: Command): Ticket[] {
  if (c.kind === 'create') return addDeskTicket(tickets, c)
  const next = structuredClone(tickets)
  const t = next.find((x) => x.id === c.ticketId)
  if (!t) return next
  let line = lineOf(next)
  const at = c.occurredAt

  switch (c.kind) {
    case 'arrived':
      if (t.status !== 'waiting' && t.status !== 'notified') return next
      t.status = 'arrived'
      t.arrivedAt = at
      break
    case 'call':
      if (t.status !== 'arrived') return next
      t.status = 'called'
      t.calledAt = at
      line = line.filter((x) => x !== t)
      break
    case 'seen':
      if (t.status !== 'called') return next
      t.status = 'seen'
      t.closedAt = at
      break
    case 'no_show':
      if (t.status !== 'notified' && t.status !== 'called') return next
      t.status = 'no_show'
      t.closedAt = at
      line = line.filter((x) => x !== t)
      break
    case 'recall': {
      if (t.status !== 'called') return next
      // Back in line behind everyone who is here now, as the API does.
      t.status = 'arrived'
      const lastHere = line.map((x) => x.status).lastIndexOf('arrived')
      line.splice(lastHere + 1, 0, t)
      break
    }
    case 'override': {
      if (!IN_LINE.includes(t.status)) return next
      line = line.filter((x) => x !== t)
      const to = Math.min(Math.max(c.input.toPosition, 1), line.length + 1)
      line.splice(to - 1, 0, t)
      t.overridden = true
      break
    }
  }

  // Out of line: no place and no expected time, as the API answers.
  for (const x of next) {
    if (!line.includes(x)) {
      x.position = null
      x.predictedWait = null
    }
  }
  line.forEach((x, i) => (x.position = i + 1))
  return next
}

/** A desk ticket joins the end of the line, as the newest ticket issued. Only the masked phone is kept. */
function addDeskTicket(tickets: Ticket[], c: Extract<Command, { kind: 'create' }>): Ticket[] {
  const next = structuredClone(tickets)
  if (next.some((x) => x.id === c.ticketId)) return next // already there (a replay)
  const offSite = c.input.waitOffSite === true
  const line = lineOf(next)
  next.push({
    id: c.ticketId,
    code: c.code,
    clinicId: c.clinicId,
    channel: 'desk',
    status: offSite ? 'waiting' : 'arrived',
    position: line.length + 1,
    phoneMasked: c.input.phone ? maskPhone(c.input.phone) : null,
    travelBand: c.input.travelBand ?? null,
    language: c.input.language,
    predictedWait: null,
    smsStatus: null,
    smsUpdatedAt: null,
    holdUntil: null,
    issuedAt: c.occurredAt,
    notifiedAt: null,
    arrivedAt: offSite ? null : c.occurredAt,
    calledAt: null,
    closedAt: null,
    overridden: false,
  })
  return next
}

/** The reserved block for tickets issued while offline (decision #77): B-901 to B-999. */
export const OFFLINE_FIRST = 901
export const OFFLINE_LAST = 999

/**
 * The next free offline number, or null when the block is used up. It counts every ticket the board
 * knows today, sent or not, so a number is never given twice.
 */
export function nextOfflineCode(tickets: Ticket[], prefix: string): string | null {
  const used = tickets
    .filter((t) => t.code.startsWith(`${prefix}-`))
    .map((t) => Number(t.code.split('-').at(-1)))
    .filter((n) => n >= OFFLINE_FIRST && n <= OFFLINE_LAST)
  const next = used.length === 0 ? OFFLINE_FIRST : Math.max(...used) + 1
  return next > OFFLINE_LAST ? null : `${prefix}-${next}`
}

/** The first patient who has checked in, in calling order: who "Call next patient" calls. */
export function nextToCall(tickets: Ticket[]): Ticket | undefined {
  return lineOf(tickets).find((t) => t.status === 'arrived')
}

const DONE: Record<Exclude<CommandKind, 'override' | 'create'>, string> = {
  arrived: 'checked in',
  call: 'called to the desk',
  seen: 'marked done',
  no_show: 'marked missed',
  recall: 'recalled, back behind those who are here',
}

/** One plain sentence for a command, for the "Waiting to send" part of the log and the problems list. */
export function describeCommand(c: Command): string {
  if (c.kind === 'override') return `${c.code} moved up to place ${c.input.toPosition}.`
  if (c.kind === 'create') return c.input.code ? `${c.code} issued at the desk.` : 'New walk-in ticket.'
  return `${c.code} ${DONE[c.kind]}.`
}
