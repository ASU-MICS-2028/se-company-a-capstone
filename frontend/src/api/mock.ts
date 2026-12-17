// An in-memory stand-in for Eric's backend. It answers like the contract (v0.2) says the real API
// will, so the screens can be built and tested before the backend exists.
import type { TwenApi } from './client'
import { CLINIC, seedTickets, waitRange } from './mockData'
import { maskPhone } from '../lib/format'
import { ApiError, type Clinic, type OverrideInput, type Problem, type PublicTicket, type QueueEvent, type Ticket, type TicketStatus } from './types'

/** The statuses `GET /queue` returns when no filter is given (contract: "all active tickets"). */
export const ACTIVE_STATUSES: TicketStatus[] = ['waiting', 'notified', 'arrived', 'called']

/** Tickets that hold a place in calling order. */
const IN_LINE: TicketStatus[] = ['waiting', 'notified', 'arrived']

/** The normal path, used for "already done" checks (contract: "Safe to repeat"). */
const PATH: TicketStatus[] = ['waiting', 'notified', 'arrived', 'called', 'seen']

/** The demo's signed-in staff user, as the backend would read it from the token. */
export const MOCK_STAFF_ID = 'staff-ama'

/** The mock's sign-in accounts, one per role (#91). Mock only: it takes the account's own name as the password. */
const MOCK_ACCOUNTS = { nurse: 'Nurse', records: 'Records', admin: 'Administrator' } as const

export interface MockOptions {
  /** Pretend network delay in ms, so loading states can be seen. Tests use 0. */
  delayMs?: number
  /** The clock. Tests pass a fixed one. */
  now?: () => number
  /** Start from these tickets instead of the seeded morning. */
  tickets?: Ticket[]
}

const problem = (status: number, title: string, detail: string, type = 'about:blank', extra: Record<string, unknown> = {}) =>
  new ApiError({ type, title, status, detail, ...extra } as Problem)

export function createMockApi(options: MockOptions = {}): TwenApi {
  const delayMs = options.delayMs ?? 250
  const now = options.now ?? Date.now
  // The array order of in-line tickets IS the calling order. Moving a ticket up moves it in the array.
  const tickets: Ticket[] = structuredClone(options.tickets ?? seedTickets(now()))
  const events: QueueEvent[] = []
  let status = CLINIC.status ?? null
  // Refusals (4xx) are kept under their key too, as the backend does (#70): repeating a refused request gets the same refusal.
  const answered = new Map<string, { request: string; result?: unknown; error?: ApiError }>()
  // Full phone numbers live only here, never on a ticket, as the contract says (`phoneMasked` only).
  const phones = new Map<string, string>()
  // Ticket numbers only go up. Counting the list would reuse a number if a ticket were ever removed.
  let lastNumber = tickets.reduce((max, t) => Math.max(max, Number(t.code.split('-').at(-1)) || 0), 0)

  const wait = () => (delayMs > 0 ? new Promise((r) => setTimeout(r, delayMs)) : Promise.resolve())

  const reply = async <T>(value: T): Promise<T> => {
    await wait()
    // A deep copy, so a screen can never change the mock's data by accident.
    return structuredClone(value)
  }

  const fail = async (error: ApiError): Promise<never> => {
    await wait()
    throw error
  }

  const checkClinic = (clinicId: string) =>
    clinicId === CLINIC.id ? null : fail(problem(404, 'Not found', `No clinic '${clinicId}'.`))

  /** Give in-line tickets places 1, 2, 3... and fresh wait ranges; clear them for the rest. */
  const renumber = () => {
    let place = 0
    for (const t of tickets) {
      if (IN_LINE.includes(t.status)) {
        t.position = ++place
        t.predictedWait = waitRange(place, now())
      } else {
        t.position = null
        t.predictedWait = null
      }
    }
  }

  /**
   * An event's `at` is always when the API wrote it (contract v0.2.1). When staff tapped (`occurredAt`)
   * sets the ticket's step times instead, such as `arrivedAt`.
   */
  const log = (type: QueueEvent['type'], ticketId: string | null, data?: Record<string, unknown>) => {
    events.push({ seq: events.length + 1, type, ticketId, at: stamp(), actor: 'staff', actorId: MOCK_STAFF_ID, data })
  }

  /**
   * Runs a staff write once per idempotency key: the same key with the same request gets the first
   * answer back; the same key with a different request is refused with 422 (contract: "Safe to repeat").
   */
  const once = async <T>(key: string | undefined, request: string, act: () => T): Promise<T> => {
    if (key) {
      const seen = answered.get(key)
      if (seen) {
        if (seen.request !== request) return fail(problem(422, 'Key reused', 'This Idempotency-Key was used for a different request.'))
        if (seen.error) return fail(seen.error)
        return reply(seen.result as T)
      }
    }
    try {
      const result = act()
      if (key) answered.set(key, { request, result: structuredClone(result) })
      return reply(result)
    } catch (e) {
      if (e instanceof ApiError) {
        if (key && e.status < 500) answered.set(key, { request, error: e })
        return fail(e)
      }
      throw e
    }
  }

  const find = (ticketId: string) => {
    const t = tickets.find((x) => x.id === ticketId)
    if (!t) throw problem(404, 'Not found', `No ticket '${ticketId}'.`)
    return t
  }

  /** A refused move: 409 with the ticket as it is now (contract v0.2.1, TicketConflictProblem). */
  const cannot = (t: Ticket, what: string) =>
    problem(409, 'Invalid transition', `Ticket ${t.code} is '${t.status}'; cannot ${what}.`, 'urn:twen:problem:ticket-conflict', {
      ticket: structuredClone(t),
    })

  /** True if the ticket is already at `target`, or has passed it on the normal path. */
  const alreadyThere = (t: Ticket, target: TicketStatus) => {
    const at = PATH.indexOf(t.status)
    return at !== -1 && at >= PATH.indexOf(target)
  }

  const stamp = () => new Date(now()).toISOString()

  /**
   * An `occurredAt` must be a real time for this ticket (decision #77, as Eric agreed on 1 Dec):
   * - not more than 1 minute in the future (leeway for clocks that differ, contract v0.2.1): 422;
   * - not before the ticket was issued: 422;
   * - not before today's service day, which starts at midnight in Accra (= UTC): 409, day closed.
   */
  const checkWhen = (t: Ticket, at: string | undefined) => {
    if (at === undefined) return
    const when = Date.parse(at)
    if (Number.isNaN(when)) throw problem(422, 'Invalid', 'occurredAt is not a date-time.')
    if (when > now() + 60_000) throw problem(422, 'Invalid time', `The time given for ${t.code} is in the future.`)
    if (when < Date.parse(t.issuedAt)) throw problem(422, 'Invalid time', `The time given for ${t.code} is before the ticket was issued.`)
    const midnight = new Date(now())
    midnight.setUTCHours(0, 0, 0, 0)
    if (when < midnight.getTime())
      throw problem(409, 'Day closed', `That action on ${t.code} is from a day that has closed.`, 'urn:twen:problem:day-closed')
  }

  /** The fields the patient's page may see (contract: PublicTicket). */
  const publicView = (t: Ticket): PublicTicket => ({
    id: t.id,
    code: t.code,
    status: t.status,
    position: t.position,
    predictedWait: t.predictedWait,
    holdUntil: t.holdUntil,
    // Every web ticket has a band: the join requires one (contract: never null for a web ticket).
    travelBand: t.travelBand!,
    phoneMasked: t.phoneMasked ?? '',
  })

  return {
    getClinic(clinicId) {
      const missing = checkClinic(clinicId)
      if (missing) return missing
      const waitingCount = tickets.filter((t) => IN_LINE.includes(t.status)).length
      const clinic: Clinic = { ...CLINIC, status, waitingCount }
      return reply(clinic)
    },

    getQueue(clinicId, statuses = ACTIVE_STATUSES) {
      const missing = checkClinic(clinicId)
      if (missing) return missing
      const wanted = new Set(statuses)
      // Calling order: tickets with a place first (1, 2, 3...), then the rest in issue order.
      const list = tickets
        .filter((t) => wanted.has(t.status))
        .sort((a, b) => (a.position ?? Infinity) - (b.position ?? Infinity) || a.issuedAt.localeCompare(b.issuedAt))
      return reply({ clinicId, generatedAt: stamp(), tickets: list })
    },

    listEvents(clinicId, after = 0, pending) {
      const missing = checkClinic(clinicId)
      if (missing) return missing
      if (pending !== undefined && (!Number.isInteger(pending) || pending < 0)) return fail(problem(422, 'Invalid', 'pending must be 0 or more.'))
      return reply(events.filter((e) => e.seq > after))
    },

    callNext(clinicId, key) {
      const missing = checkClinic(clinicId)
      if (missing) return missing
      return once(key, `call-next:${clinicId}`, () => {
        // The first ARRIVED ticket in calling order. People still travelling keep their place.
        const next = tickets.find((t) => t.status === 'arrived')
        if (!next) return null
        next.status = 'called'
        next.calledAt = stamp()
        renumber()
        log('called', next.id)
        return next
      })
    },

    callTicket(ticketId, key, at) {
      return once(key, `call:${ticketId}`, () => {
        const t = find(ticketId)
        checkWhen(t, at)
        // A repeat (already called) answers 200; anything but arrived is a conflict (Eric, #77).
        if (t.status === 'called') return t
        if (t.status !== 'arrived') throw cannot(t, 'call')
        t.status = 'called'
        t.calledAt = at ?? stamp()
        renumber()
        log('called', t.id)
        return t
      })
    },

    markArrived(ticketId, key, at) {
      return once(key, `arrived:${ticketId}`, () => {
        const t = find(ticketId)
        checkWhen(t, at)
        if (alreadyThere(t, 'arrived')) return t
        if (t.status !== 'waiting' && t.status !== 'notified') throw cannot(t, 'check in')
        t.status = 'arrived'
        t.arrivedAt = at ?? stamp()
        renumber()
        log('arrived', t.id)
        return t
      })
    },

    markSeen(ticketId, key, at) {
      return once(key, `seen:${ticketId}`, () => {
        const t = find(ticketId)
        checkWhen(t, at)
        if (t.status === 'seen') return t
        if (t.status !== 'called') throw cannot(t, 'mark done')
        t.status = 'seen'
        t.closedAt = at ?? stamp()
        log('seen', t.id)
        return t
      })
    },

    markNoShow(ticketId, key, at) {
      return once(key, `no-show:${ticketId}`, () => {
        const t = find(ticketId)
        checkWhen(t, at)
        if (t.status === 'no_show') return t
        if (t.status !== 'notified' && t.status !== 'called') throw cannot(t, 'mark missed')
        t.status = 'no_show'
        t.closedAt = at ?? stamp()
        renumber()
        log('no_show', t.id)
        return t
      })
    },

    recallTicket(ticketId, key, at) {
      return once(key, `recall:${ticketId}`, () => {
        const t = find(ticketId)
        checkWhen(t, at)
        // Already recalled: answer with the ticket unchanged, like the backend (#70). A replay after an
        // outage, or a second tap, then does no harm. Recall from any other state is still refused.
        if (t.status === 'arrived') return t
        if (t.status !== 'called') throw cannot(t, 'recall')
        // Back in line behind everyone who is here now, so staff call the people present first.
        tickets.splice(tickets.indexOf(t), 1)
        const lastHere = tickets.reduce((at, x, i) => (x.status === 'arrived' ? i : at), -1)
        const firstInLine = tickets.findIndex((x) => IN_LINE.includes(x.status))
        tickets.splice(lastHere >= 0 ? lastHere + 1 : Math.max(firstInLine, 0), 0, t)
        t.status = 'arrived'
        renumber()
        log('recalled', t.id)
        return t
      })
    },

    overridePosition(ticketId, input: OverrideInput, key, at) {
      return once(key, `override:${ticketId}:${JSON.stringify(input)}`, () => {
        const reasons: OverrideInput['reason'][] = ['pregnant', 'older_person', 'disability', 'emergency', 'correction']
        if (!reasons.includes(input.reason)) throw problem(422, 'Invalid', 'A reason is required.')
        if (input.reason === 'correction' && !input.note?.trim()) throw problem(422, 'Invalid', 'Say what the mistake was.')
        if (!Number.isInteger(input.toPosition) || input.toPosition < 1) throw problem(422, 'Invalid', 'The new place must be 1 or more.')
        if (input.note && input.note.length > 200) throw problem(422, 'Invalid', 'The note can be at most 200 characters.')
        const t = find(ticketId)
        checkWhen(t, at)
        if (!IN_LINE.includes(t.status)) throw cannot(t, 'move')
        const fromPosition = t.position!
        // Take it out, then put it back before whoever now holds the requested place.
        tickets.splice(tickets.indexOf(t), 1)
        const line = tickets.filter((x) => IN_LINE.includes(x.status))
        const target = line[input.toPosition - 1]
        tickets.splice(target ? tickets.indexOf(target) : tickets.length, 0, t)
        t.overridden = true
        renumber()
        log('override', t.id, { reason: input.reason, note: input.note ?? null, fromPosition, toPosition: t.position })
        return t
      })
    },

    createTicket(clinicId, input, key, at) {
      const missing = checkClinic(clinicId)
      if (missing) return missing
      return once(key, `create:${JSON.stringify(input)}`, () => {
        // A replay of a ticket the board already issued (same device id): answer with that ticket (#77).
        if (input.id) {
          const same = tickets.find((t) => t.id === input.id)
          if (same) return same
        }
        if (input.phone != null && !/^\+[1-9][0-9]{7,14}$/.test(input.phone)) throw problem(422, 'Invalid', 'The phone number must be in the form +233244000111.')
        if (input.language !== 'en' && input.language !== 'tw') throw problem(422, 'Invalid', 'Choose English or Twi.')
        if (input.waitOffSite && (!input.phone || !input.travelBand)) throw problem(422, 'Invalid', 'To wait away from the clinic, the patient needs a phone and a travel time.')
        const holder = input.phone ? tickets.find((t) => phones.get(t.id) === input.phone && ACTIVE_STATUSES.includes(t.status)) : undefined
        // Staff are signed in, so the answer names the ticket (contract: PhoneHasTicketProblem).
        if (holder) throw problem(409, 'Phone already has a ticket', `This number is already in the queue as ${holder.code}.`, 'about:blank', { ticketId: holder.id, code: holder.code })
        if (at !== undefined) checkWhen({ code: input.code ?? 'the new ticket', issuedAt: at } as Ticket, at)
        // Offline tickets bring their own number from the reserved block (#77). It must not be taken.
        let code: string
        if (input.code !== undefined) {
          const n = Number(input.code.split('-').at(-1))
          if (!input.code.startsWith(`${CLINIC.ticketPrefix}-`) || !(n >= 901 && n <= 999)) throw problem(422, 'Invalid', 'An offline ticket number must be from 901 to 999.')
          if (tickets.some((t) => t.code === input.code)) throw problem(409, 'Number in use', `${input.code} is already used today.`, 'urn:twen:problem:code-taken')
          code = input.code
        } else {
          code = `${CLINIC.ticketPrefix}-${String(++lastNumber).padStart(3, '0')}`
        }
        const when = at ?? stamp()
        const offSite = input.waitOffSite === true
        const t: Ticket = {
          id: input.id ?? crypto.randomUUID(),
          code,
          clinicId,
          channel: 'desk',
          // The patient is standing at the desk, unless they'll come back when texted (contract).
          status: offSite ? 'waiting' : 'arrived',
          position: null,
          phoneMasked: input.phone ? maskPhone(input.phone) : null,
          travelBand: input.travelBand ?? null,
          language: input.language,
          predictedWait: null,
          smsStatus: null,
          smsUpdatedAt: null,
          holdUntil: null,
          issuedAt: when,
          notifiedAt: null,
          arrivedAt: offSite ? null : when,
          calledAt: null,
          closedAt: null,
          overridden: false,
        }
        // One queue in issue order: a ticket issued offline at 10:05 goes ahead of one that joined at 10:10.
        const later = tickets.findIndex((x) => IN_LINE.includes(x.status) && !x.overridden && x.issuedAt > when)
        tickets.splice(later === -1 ? tickets.length : later, 0, t)
        if (input.phone) phones.set(t.id, input.phone)
        renumber()
        log('joined', t.id)
        return t
      })
    },

    setServiceStatus(clinicId, input, key) {
      const missing = checkClinic(clinicId)
      if (missing) return missing
      return once(key, `status:${JSON.stringify(input)}`, () => {
        if ((input.note?.length ?? 0) > 160) throw problem(422, 'Invalid', 'The note can be at most 160 characters.')
        status = { prescriberIn: input.prescriberIn, note: input.note?.trim() || null, updatedAt: stamp() }
        log('status_changed', null, { prescriberIn: status.prescriberIn, note: status.note })
        return status
      })
    },

    async login(username, password) {
      const id = username.trim().toLowerCase() as keyof typeof MOCK_ACCOUNTS
      if (!(id in MOCK_ACCOUNTS) || password !== id) return fail(problem(401, 'Wrong account or password', 'Check the account and password.'))
      return reply({
        token: `mock-${id}`,
        expiresAt: new Date(now() + 24 * 3600_000).toISOString(),
        staff: { id, displayName: MOCK_ACCOUNTS[id], role: id, clinicId: CLINIC.id },
      })
    },

    async logout() {
      await wait()
    },

    joinFromWeb(clinicId, input, key) {
      const missing = checkClinic(clinicId)
      if (missing) return missing
      return once(key, `join:${JSON.stringify(input)}`, () => {
        // The web join takes Ghana numbers only (contract). The desk still takes any E.164 number.
        if (!/^\+233[0-9]{9}$/.test(input.phone)) throw problem(422, 'Invalid', 'The phone number must look like +233244000111.')
        if (!['under_15', '15_30', '30_60', 'over_60'].includes(input.travelBand)) throw problem(422, 'Invalid', 'Choose how long it takes you to get here.')
        if (input.language !== 'en' && input.language !== 'tw') throw problem(422, 'Invalid', 'Choose English or Twi.')
        const holder = tickets.find((t) => phones.get(t.id) === input.phone && ACTIVE_STATUSES.includes(t.status))
        if (holder) {
          throw problem(409, 'Phone already has a ticket', 'This number is already in the queue. Dial the USSD code and choose Check my ticket.')
        }
        const n = ++lastNumber
        const t: Ticket = {
          id: crypto.randomUUID(),
          code: `${CLINIC.ticketPrefix}-${String(n).padStart(3, '0')}`,
          clinicId,
          channel: 'web',
          status: 'waiting',
          position: null,
          phoneMasked: maskPhone(input.phone),
          travelBand: input.travelBand,
          language: input.language,
          predictedWait: null,
          smsStatus: null,
          smsUpdatedAt: null,
          holdUntil: null,
          issuedAt: stamp(),
          notifiedAt: null,
          arrivedAt: null,
          calledAt: null,
          closedAt: null,
          overridden: false,
        }
        tickets.push(t)
        phones.set(t.id, input.phone)
        renumber()
        events.push({ seq: events.length + 1, type: 'joined', ticketId: t.id, at: stamp(), actor: 'patient', actorId: null })
        return publicView(t)
      })
    },

    getWebTicket(ticketId) {
      const t = tickets.find((x) => x.id === ticketId)
      // USSD and desk tickets have no public page, so they answer 404 like an unknown id.
      if (!t || t.channel !== 'web') return fail(problem(404, 'Not found', 'No such ticket.'))
      return reply(publicView(t))
    },

    cancelWebTicket(ticketId, key) {
      return once(key, `web-cancel:${ticketId}`, () => {
        const t = tickets.find((x) => x.id === ticketId)
        if (!t || t.channel !== 'web') throw problem(404, 'Not found', 'No such ticket.')
        // The patient may cancel only before check-in, as on USSD. The refusal carries the patient's view.
        if (t.status !== 'cancelled' && t.status !== 'waiting' && t.status !== 'notified')
          throw problem(409, 'Invalid transition', `Ticket ${t.code} is '${t.status}'; ask at the front desk.`, 'urn:twen:problem:ticket-conflict', {
            ticket: publicView(t),
          })
        if (t.status !== 'cancelled') {
          t.status = 'cancelled'
          t.closedAt = stamp()
          renumber()
          log('cancelled', t.id)
        }
        return publicView(t)
      })
    },

    cancelTicket(ticketId, key, at) {
      return once(key, `cancel:${ticketId}`, () => {
        const t = find(ticketId)
        checkWhen(t, at)
        if (t.status === 'cancelled') return t
        if (!IN_LINE.includes(t.status)) throw cannot(t, 'cancel')
        t.status = 'cancelled'
        t.closedAt = at ?? stamp()
        renumber()
        log('cancelled', t.id)
        return t
      })
    },
  }
}
