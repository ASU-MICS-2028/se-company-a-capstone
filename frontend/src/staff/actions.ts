// Which buttons each ticket gets, and the words for the activity log.
import type { OverrideInput, QueueEvent, Ticket } from '../api/types'
import { ticketNote } from './status'

export type RowAction = 'checkIn' | 'moveUp' | 'done' | 'recall' | 'missed'

/**
 * The buttons on one row. They follow the contract's state table, and the prototypes:
 * - Booked: Check in, Move up. Mark missed only once they are Late (the hold window has passed).
 *   Not when the text failed: then staff hold the place.
 * - Arrived: Move up.
 * - At desk: Mark done, Recall (they didn't come up; call them again later), Mark missed.
 */
export function rowActions(t: Ticket, now: number): RowAction[] {
  switch (t.status) {
    case 'waiting':
      return ['checkIn', 'moveUp']
    case 'notified':
      return ticketNote(t, now)?.text === 'Late' ? ['checkIn', 'moveUp', 'missed'] : ['checkIn', 'moveUp']
    case 'arrived':
      return ['moveUp']
    case 'called':
      return ['done', 'recall', 'missed']
    default:
      return []
  }
}

export const REASON_LABEL: Record<OverrideInput['reason'], string> = {
  pregnant: 'Pregnant',
  older_person: 'Older person',
  disability: 'Disability',
  emergency: 'Emergency',
  correction: 'Correcting a mistake (say what in the note)',
}

const SHORT_REASON: Record<OverrideInput['reason'], string> = {
  pregnant: 'Pregnant',
  older_person: 'Older person',
  disability: 'Disability',
  emergency: 'Emergency',
  correction: 'Correction',
}

/** The demo's staff users. The real names will come from the backend. */
const STAFF_NAMES: Record<string, string> = { 'staff-ama': 'Ama B.' }

/** A staff user's name for the board: the demo's names, otherwise their account. */
export const staffName = (actorId: string) => STAFF_NAMES[actorId] ?? actorId

/** Who called each ticket that is at a desk: the newest `called` event per ticket. */
export function calledBy(events: QueueEvent[]): Map<string, string> {
  const by = new Map<string, string>()
  for (const e of events) if (e.type === 'called' && e.ticketId && e.actorId) by.set(e.ticketId, staffName(e.actorId))
  return by
}

/** One plain sentence per staff action, for "Logged today". */
export function describeEvent(e: QueueEvent, codeOf: (ticketId: string) => string | undefined): string | null {
  const code = (e.ticketId && codeOf(e.ticketId)) ?? 'A ticket'
  const who = e.actorId ? staffName(e.actorId) : null
  const by = who ? ` By ${who}${who.endsWith('.') ? '' : '.'}` : ''
  const d = (e.data ?? {}) as { reason?: OverrideInput['reason']; note?: string | null; fromPosition?: number; toPosition?: number; prescriberIn?: boolean }
  switch (e.type) {
    case 'joined':
      // Staff-issued joins are desk tickets. USSD and web joins are not staff actions, so not logged here.
      return e.actor === 'staff' ? `${code} issued at the desk.${by}` : null
    case 'arrived':
      return `${code} checked in.${by}`
    case 'called':
      return `${code} called to the desk.${by}`
    case 'recalled':
      return `${code} recalled, back behind those who are here.${by}`
    case 'seen':
      return `${code} marked done.${by}`
    case 'no_show':
      return `${code} marked missed.${by}`
    case 'cancelled':
      return `${code} removed from the queue.${by}`
    case 'override': {
      const reason = d.reason ? ` Reason: ${SHORT_REASON[d.reason]}.` : ''
      const note = d.note ? ` Note: ${d.note}.` : ''
      return `${code} moved from place ${d.fromPosition} to ${d.toPosition}.${reason}${note}${by}`
    }
    case 'status_changed': {
      const note = d.note ? ` Note: ${d.note}${d.note.endsWith('.') ? '' : '.'}` : ''
      return `Today’s service: prescriber ${d.prescriberIn ? 'in' : 'away'}.${note}${by}`
    }
    default:
      return null
  }
}
