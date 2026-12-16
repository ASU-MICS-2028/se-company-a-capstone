// The board's sync engine (decision PR #77, points 2 to 6). It keeps three things on the laptop:
// - the last queue the API sent (the snapshot),
// - the outbox: staff actions not yet sent, oldest first,
// - refusals: actions the API turned down after an outage, for staff to sort out.
// What staff see is the snapshot with the outbox applied on top. Online or offline, every action
// goes the same way: save it, show it, send it. Offline, sending just waits.
import type { TwenApi } from '../api/client'
import { ApiError, type TicketStatus } from '../api/types'
import { applyCommand, asAnswered, sendCommand, withoutPhone, type Command } from './commands'
import type { BoardStore, Refusal, Saved, Snapshot } from './store'
import { ablated } from './ablations'

// Every status, so the log can name a ticket even after it was cancelled. The filters choose what is shown.
const ALL: TicketStatus[] = ['waiting', 'notified', 'arrived', 'called', 'seen', 'no_show', 'cancelled']

export interface BoardView {
  /** False until the saved copy has been read from the laptop. */
  started: boolean
  snapshot: Snapshot | null
  /** The snapshot's tickets with every unsent action applied. This is what the board shows. */
  tickets: Snapshot['tickets']
  outbox: Command[]
  refusals: Refusal[]
  online: boolean
  /** When the board lost the connection, or null while online. */
  offlineSince: string | null
  /** How many saved actions went out when the connection came back, until the next action. */
  sentAfterOutage: number
  /** The last error that was not a lost connection (the API answered, but with an error). */
  loadError: string | null
  /** The API said this staff login has run out (401 or 403). Taps wait on the laptop until staff sign in again. */
  signedOut: boolean
}

/**
 * What happened to one tap. For a call the cloud chose, `called` is whom it called (null: nobody had checked in),
 * which may not be the board's pick if another laptop called that patient first.
 */
export type Outcome = { kind: 'sent'; called?: { ticketId: string; code: string } | null } | { kind: 'saved' } | { kind: 'refused'; reason: string }

/** The API is out of reach, or answered "try later": keep the action and send it later. */
const isTemporary = (e: unknown) => !(e instanceof ApiError) || e.status >= 500 || e.status === 429

/** The login ran out (401) or lost its rights (403). Not the action's fault: keep it, and everything after it. */
const isSignedOut = (e: unknown) => e instanceof ApiError && (e.status === 401 || e.status === 403)

const reasonOf = (e: unknown) =>
  e instanceof ApiError ? (e.problem.detail ?? e.problem.title) : e instanceof Error ? e.message : 'Unknown error.'

/** Online-only comparison board (experiment only): what staff see when a tap fails for want of a connection. */
export const NOT_SENT = 'Not saved: no connection. Do it again when the connection is back.'

export const FROM_YESTERDAY = 'From yesterday. Not sent, because that day’s queue closed at midnight.'

/**
 * The service day, as the API counts it: Accra's calendar day, which is the UTC day (Ghana keeps
 * UTC all year, contract v0.2.1). Not the laptop's own time zone, which may be set wrong.
 */
const dayOf = (iso: string) => new Date(iso).toISOString().slice(0, 10)

export class BoardSync {
  private view: BoardView = {
    started: false,
    snapshot: null,
    tickets: [],
    outbox: [],
    refusals: [],
    online: true,
    offlineSince: null,
    sentAfterOutage: 0,
    loadError: null,
    signedOut: false,
  }
  private listeners = new Set<(v: BoardView) => void>()
  private sending: Promise<void> | null = null
  /** Goes up each time an action reaches the API, so a queue fetched before that is not trusted. */
  private sentCount = 0
  private startPromise: Promise<void> | null = null
  /** Refreshes can overlap; only the newest answer counts. */
  private refreshesStarted = 0
  private newestApplied = 0
  /** Whom the cloud called, by the tap's key, for calls it chose (`serverPicks`). Read once by `perform`. */
  private answered = new Map<string, { ticketId: string; code: string } | null>()

  private readonly api: TwenApi
  private readonly store: BoardStore
  private readonly clinicId: string
  private readonly now: () => number
  /** True on the front desk's laptop (its one-time switch). Only that board reports `pending`. */
  private readonly frontDesk: () => boolean

  constructor(api: TwenApi, store: BoardStore, clinicId: string, now: () => number = Date.now, frontDesk: () => boolean = () => false) {
    this.frontDesk = frontDesk
    this.api = api
    this.store = store
    this.clinicId = clinicId
    this.now = now
  }

  get current(): BoardView {
    return this.view
  }

  subscribe(fn: (v: BoardView) => void): () => void {
    this.listeners.add(fn)
    return () => this.listeners.delete(fn)
  }

  /**
   * Change the view at once, then save what is now current. Changing first, with no wait in between,
   * means two taps at the same moment can't both start from the same old outbox and lose one.
   * Saves run in the order they were started, so the last one holds the newest state.
   */
  private async commit(part: Partial<BoardView>) {
    this.set(part)
    const saved: Partial<Saved> = {}
    if ('snapshot' in part) saved.snapshot = this.view.snapshot
    if ('outbox' in part) saved.outbox = this.view.outbox
    if ('refusals' in part) saved.refusals = this.view.refusals
    await this.store.save(saved)
  }

  private set(part: Partial<BoardView>) {
    const v = { ...this.view, ...part }
    v.tickets = v.outbox.reduce(applyCommand, v.snapshot?.tickets ?? [])
    this.view = v
    for (const fn of this.listeners) fn(v)
  }

  /** Read what the laptop saved last time. Safe to call more than once. */
  start(): Promise<void> {
    return (this.startPromise ??= (async () => {
      const saved = await this.store.load()
      this.set({ started: true, ...saved })
      await this.closeYesterday()
    })())
  }

  /**
   * Yesterday's queue closed at midnight (decision #75). Once the day has changed, drop yesterday's
   * copy, and do not replay yesterday's unsent actions: list each once under "Couldn't apply after
   * the outage", marked as from yesterday (decision #77, 1 Dec). Checked when the board opens, before
   * every send and before every refresh, so a page left open past midnight does it too.
   */
  private async closeYesterday() {
    const today = dayOf(new Date(this.now()).toISOString())
    const { snapshot, outbox, refusals } = this.view
    const stale = snapshot !== null && dayOf(snapshot.savedAt) !== today
    const old = outbox.filter((c) => dayOf(c.occurredAt) !== today)
    if (!stale && old.length === 0) return
    await this.commit({
      snapshot: stale ? null : snapshot,
      outbox: outbox.filter((c) => !old.includes(c)),
      refusals: [...refusals, ...old.map((command) => ({ command: withoutPhone(command), reason: FROM_YESTERDAY }))],
    })
  }

  private goOffline() {
    if (this.view.online) this.set({ online: false, offlineSince: new Date(this.now()).toISOString(), sentAfterOutage: 0 })
  }

  private goOnline() {
    if (!this.view.online) this.set({ online: true, offlineSince: null })
  }

  /**
   * Save a staff action, show it at once, then try to send it.
   * Saved before sending, so if the laptop dies mid-send the action is still there, and resending it
   * with the same key is safe.
   */
  async perform(c: Command): Promise<Outcome> {
    await this.start()
    if (ablated('ONLINE_ONLY')) return this.performOnlineOnly(c)
    // Sent at once, with nothing ahead of it: a refusal is shown to staff there and then, not listed.
    const immediate = this.view.online && this.view.outbox.length === 0 && !this.sending
    await this.commit({ outbox: [...this.view.outbox, c], sentAfterOutage: 0 })
    await this.flush()
    // A send that was already finishing may have missed this one. Then send it now.
    if (this.view.online && this.view.outbox.some((x) => x.key === c.key)) await this.flush()

    // A call the cloud was to choose that couldn't be sent is now a plain call of the board's pick (see sendAll).
    if (this.view.outbox.some((x) => x.key === c.key || x.key === fallbackKey(c))) return { kind: 'saved' }
    const refused = this.view.refusals.find((r) => r.command.key === c.key)
    if (!refused) {
      if (!this.answered.has(c.key)) return { kind: 'sent' }
      const called = this.answered.get(c.key)!
      this.answered.delete(c.key)
      return { kind: 'sent', called }
    }
    if (immediate) {
      await this.commit({ refusals: this.view.refusals.filter((r) => r.command.key !== c.key) })
    }
    return { kind: 'refused', reason: refused.reason }
  }

  /**
   * The plan's online-only comparison board (experiment builds only, ./ablations.ts): one try, never kept.
   * A tap that fails is listed for staff to redo by hand. It still passes through the outbox for a moment,
   * because that is where the experiment's tap log reads every tap.
   */
  private async performOnlineOnly(c: Command): Promise<Outcome> {
    await this.commit({ outbox: [...this.view.outbox, c] })
    let error: unknown = null
    let done: Command | null = c
    try {
      done = this.remember(c, await sendCommand(this.api, c))
    } catch (e) {
      error = e
    }
    const reason = error === null ? null : isTemporary(error) ? NOT_SENT : reasonOf(error)
    if (error === null) this.sentCount++
    const snapshot =
      this.view.snapshot && error === null && done ? { ...this.view.snapshot, tickets: applyCommand(this.view.snapshot.tickets, done) } : this.view.snapshot
    await this.commit({
      outbox: this.view.outbox.filter((x) => x.key !== c.key),
      snapshot,
      refusals: reason === null ? this.view.refusals : [...this.view.refusals, { command: withoutPhone(c), reason }],
    })
    if (error !== null && isTemporary(error)) this.goOffline()
    else this.goOnline()
    return reason === null ? { kind: 'sent' } : { kind: 'refused', reason }
  }

  /** Send the outbox, oldest first, one at a time. Only one send runs at once. */
  flush(): Promise<void> {
    return (this.sending ??= this.sendAll().finally(() => (this.sending = null)))
  }

  private async sendAll() {
    await this.closeYesterday()
    const wasOffline = !this.view.online
    let sent = 0
    while (this.view.outbox.length > 0) {
      const c = this.view.outbox[0]
      let error: unknown = null
      let done: Command | null = c
      try {
        done = this.remember(c, await sendCommand(this.api, c))
      } catch (e) {
        error = e
        // A dropped answer: try once more with the same key, so it can't happen twice.
        if (isTemporary(e)) {
          try {
            done = this.remember(c, await sendCommand(this.api, c))
            error = null
          } catch (e2) {
            error = e2
          }
        }
      }
      if (error && isTemporary(error)) {
        // A call the cloud was to choose, but the connection dropped. From now on the board is offline, and
        // its taps replay as "call this ticket" (decision #77). So this one becomes a call of the board's own
        // pick, the patient staff saw called, with a fresh key (the API refuses one key on two different requests).
        if (c.kind === 'call' && c.serverPicks) {
          const plain: Command = { ...c, serverPicks: false, key: fallbackKey(c) }
          await this.commit({ outbox: [plain, ...this.view.outbox.slice(1)] })
        }
        this.goOffline()
        return // keep it, and everything after it, for the next try
      }
      if (error && isSignedOut(error)) {
        // The API is there, but wants staff to sign in again. Refusing every saved tap now would lose
        // them all for one expired login, so keep them in order until a send works again.
        this.set({ signedOut: true })
        return
      }
      if (this.view.signedOut) this.set({ signedOut: false })
      // Sent (or refused): it leaves the outbox. A sent action is now part of the saved queue too.
      this.sentCount++
      sent++
      const snapshot = this.view.snapshot && {
        ...this.view.snapshot,
        tickets: error || !done ? this.view.snapshot.tickets : applyCommand(this.view.snapshot.tickets, done),
      }
      await this.commit({
        outbox: this.view.outbox.filter((x) => x.key !== c.key),
        snapshot,
        // Kept for staff to sort out, without the full phone number (decision #77: masked numbers only).
        refusals: error ? [...this.view.refusals, { command: withoutPhone(c), reason: reasonOf(error) }] : this.view.refusals,
      })
    }
    // Something got through, so the connection is back.
    if (wasOffline && sent > 0) {
      this.goOnline()
      this.set({ sentAfterOutage: sent })
    }
  }

  /** Send anything waiting, then fetch the queue and save it. A lost connection only marks the board offline. */
  async refresh(): Promise<void> {
    await this.start()
    await this.flush()
    if (this.view.outbox.length > 0) return // still out of reach
    await this.closeYesterday()

    const mine = ++this.refreshesStarted
    for (let attempt = 0; attempt < 2; attempt++) {
      const before = this.sentCount
      try {
        const lastSeq = this.view.snapshot?.events.at(-1)?.seq
        const [clinic, queue, fresh] = await Promise.all([
          this.api.getClinic(this.clinicId),
          this.api.getQueue(this.clinicId, ALL),
          // `pending`: taps still to send (contract v0.2.1), from the front desk's board only. Above 0,
          // the cloud holds "come now" texts. Other laptops leave it out, so they don't count as the board.
          // A4 (experiment only, ./ablations.ts): the board never reports pending, so texts are never held.
          this.api.listEvents(this.clinicId, lastSeq, this.frontDesk() && !ablated('TEXT_HOLD') ? this.view.outbox.length : undefined),
        ])
        // A newer refresh already answered, so this older answer is out of date.
        if (mine < this.newestApplied) return
        // An action reached the API while this was loading, so this list may be missing it. Load again.
        if (this.sentCount !== before) continue
        this.newestApplied = mine
        // The log only grows. Skip any event we already hold, in case two refreshes overlapped.
        const held = this.view.snapshot?.events ?? []
        const top = held.at(-1)?.seq ?? -Infinity
        const snapshot: Snapshot = { clinic, tickets: queue.tickets, events: [...held, ...fresh.filter((e) => e.seq > top)], savedAt: queue.generatedAt }
        await this.commit({ snapshot, loadError: null, signedOut: false })
        this.goOnline()
        return
      } catch (e) {
        if (mine < this.newestApplied) return
        // Out of reach (or "try later"): the board is offline. If the API answered with a reason, keep
        // it, so a first load that fails can say why.
        if (isTemporary(e)) this.goOffline()
        this.set({ loadError: e instanceof ApiError ? reasonOf(e) : null, ...(isSignedOut(e) ? { signedOut: true } : {}) })
        return
      }
    }
  }

  /** Note whom the cloud called for a call it chose, and return the command as it really happened. */
  private remember(c: Command, answer: unknown): Command | null {
    const done = asAnswered(c, answer)
    if (c.kind === 'call' && c.serverPicks) this.answered.set(c.key, done && { ticketId: done.ticketId, code: done.code })
    return done
  }

  /** Staff have dealt with a refused action. */
  async dismiss(key: string) {
    await this.commit({ refusals: this.view.refusals.filter((r) => r.command.key !== key) })
  }
}

/** The key of the plain call that replaces a cloud-chosen call that couldn't be sent. Made from the first key, so `perform` can find it. */
const fallbackKey = (c: Command) => `${c.key}-own-pick`
