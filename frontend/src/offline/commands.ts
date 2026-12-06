// Every staff action on the board is saved as a "command" before it is sent (decision PR #77, point 3).
// A command is a small record of what staff did: which ticket, what action, when, and its own
// idempotency key. The same command can be applied to the local copy at once, and sent to the API
// later, as many times as needed, without happening twice.
import type { TwenApi } from '../api/client'
import type { OverrideInput, Ticket, TicketStatus } from '../api/types'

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
  | (Base & { kind: 'arrived' | 'call' | 'seen' | 'no_show' | 'recall' })
  | (Base & { kind: 'override'; input: OverrideInput; fromPosition: number | null })

export type CommandKind = Command['kind']

/** Send one command to the API. "Call" names the ticket the board chose (contract addition: POST /tickets/{id}/call). */
export function sendCommand(api: TwenApi, c: Command): Promise<unknown> {
  switch (c.kind) {
    case 'arrived':
      return api.markArrived(c.ticketId, c.key, c.occurredAt)
    case 'call':
      return api.callTicket(c.ticketId, c.key, c.occurredAt)
    case 'seen':
      return api.markSeen(c.ticketId, c.key, c.occurredAt)
    case 'no_show':
      return api.markNoShow(c.ticketId, c.key, c.occurredAt)
    case 'recall':
      return api.recallTicket(c.ticketId, c.key, c.occurredAt)
    case 'override':
      return api.overridePosition(c.ticketId, c.input, c.key, c.occurredAt)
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
 * Change the local copy the way the API will, so staff see the result at once, online or offline.
 * It follows the same rules as the API (the contract's state table). A command that doesn't fit
 * (say, checking in someone already at the desk) leaves the copy as it is; the API has the last word.
 * Places are renumbered 1, 2, 3... Predicted waits are left as they were until the next refresh.
 */
export function applyCommand(tickets: Ticket[], c: Command): Ticket[] {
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

/** The first patient who has checked in, in calling order: who "Call next patient" calls. */
export function nextToCall(tickets: Ticket[]): Ticket | undefined {
  return lineOf(tickets).find((t) => t.status === 'arrived')
}

const DONE: Record<Exclude<CommandKind, 'override'>, string> = {
  arrived: 'checked in',
  call: 'called to the desk',
  seen: 'marked done',
  no_show: 'marked missed',
  recall: 'recalled, back behind those who are here',
}

/** One plain sentence for a command, for the "Waiting to send" part of the log and the problems list. */
export function describeCommand(c: Command): string {
  if (c.kind === 'override') return `${c.code} moved up to place ${c.input.toPosition}.`
  return `${c.code} ${DONE[c.kind]}.`
}
