import { useEffect, useMemo, useRef, useState } from 'react'
import { api as defaultApi, CLINIC_ID, newIdempotencyKey, type TwenApi } from '../api/client'
import { ApiError, type Channel, type DeskTicketInput, type OverrideInput, type ServiceStatusInput, type Ticket } from '../api/types'
import { formatDay, formatRange, formatTime } from '../lib/format'
import { describeCommand, nextOfflineCode, nextToCall, type Command } from '../offline/commands'
import type { Outcome } from '../offline/sync'
import type { BoardStore } from '../offline/store'
import { calledBy, describeEvent, rowActions } from './actions'
import { FrontDeskSwitch } from './FrontDeskSwitch'
import { isFrontDesk } from '../offline/frontDesk'
import { MoveUpDialog } from './MoveUpDialog'
import { OfflineBar, Refusals } from './OfflineBar'
import { ServiceDialog } from './ServiceDialog'
import { can, type StaffAction } from './session'
import { boardOrder, CHANNEL_LABEL, STATUS_FILTERS, STATUS_LABEL, ticketNote } from './status'
import { StaffLayout } from './StaffLayout'
import { Loader } from '../lib/Loader'
import { MaskedPhone } from '../lib/MaskedPhone'
import { useBoard } from './useBoard'
import { WalkInDialog } from './WalkInDialog'

/** Rows that are finished for today: shown in muted text. */
const PAST: Ticket['status'][] = ['seen', 'no_show', 'cancelled']

type FilterLabel = (typeof STATUS_FILTERS)[number]['label']

const STATUS_CLASS: Record<string, string> = {
  Booked: 'tag--booked',
  Arrived: 'tag--arrived',
  'At desk': 'tag--desk',
  Done: 'tag--done',
  Missed: 'tag--missed',
  Cancelled: 'tag--booked',
}

interface Props {
  api?: TwenApi
  refreshMs?: number
  now?: () => number
  /** Where the local copy is kept. Tests pass a memory store; the app uses IndexedDB. */
  store?: BoardStore
}

/** A command before it gets its key and time. (Omit on each kind of command, not on their union.) */
type WithoutKeyAndTime<C> = C extends unknown ? Omit<C, 'key' | 'occurredAt'> : never
type Action = WithoutKeyAndTime<Command>

type Feedback = { text: string; urgent: boolean }

/** The staff action behind each row button, for hiding what this role may not do (#91). */
const ROW_ACTION: Record<ReturnType<typeof rowActions>[number], StaffAction> = {
  checkIn: 'arrived',
  moveUp: 'override',
  done: 'seen',
  recall: 'recall',
  missed: 'no_show',
}

export function QueuePage({ api = defaultApi, refreshMs, now = Date.now, store }: Props) {
  const { view, sync, tab } = useBoard(api, refreshMs, store, now)
  const state = useMemo(
    () =>
      view.snapshot
        ? ({ kind: 'ready', clinic: view.snapshot.clinic, tickets: view.tickets, events: view.snapshot.events, updatedAt: view.snapshot.savedAt } as const)
        : view.loadError
          ? ({ kind: 'error', message: view.loadError } as const)
          : view.started && !view.online
            ? ({ kind: 'error', message: 'There is no connection, and this laptop has no saved copy of today’s queue yet.' } as const)
            : ({ kind: 'loading' } as const),
    [view],
  )
  const reload = () => sync.refresh()
  const [filter, setFilter] = useState<FilterLabel>('All')
  const [channel, setChannel] = useState<Channel | 'all'>('all')
  const [busy, setBusy] = useState<string | null>(null)
  const [feedback, setFeedback] = useState<Feedback | null>(null)
  const [confirmMissed, setConfirmMissed] = useState<string | null>(null)
  const [moving, setMoving] = useState<Ticket | null>(null)
  const [walkIn, setWalkIn] = useState(false)
  const walkInOpener = useRef<HTMLButtonElement>(null)
  const opener = useRef<HTMLElement | null>(null)
  const feedbackRef = useRef<HTMLParagraphElement>(null)
  // True while an action is on its way. A ref, not state, so two taps in the same moment both see it.
  const inFlight = useRef(false)
  const confirmRef = useRef<HTMLButtonElement>(null)
  // After "Keep", focus goes back to that row's "Mark missed" button instead of being lost.
  const [returnTo, setReturnTo] = useState<string | null>(null)
  const [frontDesk, setFrontDesk] = useState(isFrontDesk)
  const [service, setService] = useState<{ busy: boolean; error: string | null } | null>(null)
  const serviceOpener = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    if (confirmMissed) confirmRef.current?.focus()
  }, [confirmMissed])
  useEffect(() => {
    if (!returnTo) return
    document.querySelector<HTMLElement>(`[data-missed-for="${returnTo}"]`)?.focus()
    setReturnTo(null)
  }, [returnTo])

  const all = useMemo(() => (state.kind === 'ready' ? state.tickets : []), [state])
  const byChannel = useMemo(() => all.filter((t) => channel === 'all' || t.channel === channel), [all, channel])
  const shown = useMemo(() => {
    const wanted = STATUS_FILTERS.find((f) => f.label === filter)!.statuses
    return boardOrder(byChannel.filter((t) => wanted.includes(t.status)))
  }, [byChannel, filter])
  const arrivedCount = all.filter((t) => t.status === 'arrived').length
  const lineLength = all.filter((t) => t.position !== null).length

  /**
   * Runs one staff action through the outbox (decision PR #77): it is saved on this laptop with its
   * own idempotency key, shown at once, and sent. Offline, it waits and is sent when the connection is back.
   */
  async function run(action: Action, done: (outcome: Outcome) => string | Promise<string>) {
    // Buttons stay focusable while busy (aria-disabled), so a second tap is ignored here instead.
    if (inFlight.current) return false
    inFlight.current = true
    setBusy(action.ticketId)
    setFeedback(null)
    try {
      const outcome = await sync.perform({ ...action, key: newIdempotencyKey(), occurredAt: new Date(now()).toISOString() } as Command)
      if (outcome.kind === 'refused') {
        setFeedback({ text: `That didn’t work. ${outcome.reason}`, urgent: true })
        return false
      }
      const later = sync.current.signedOut ? 'when you sign in again' : 'when the connection is back'
      if (outcome.kind === 'saved' && action.kind === 'create' && !action.input.code) {
        // Rare: the board thought it was online, but the connection dropped as the walk-in was sent.
        setFeedback({ text: `Walk-in saved on this laptop. Its number comes ${later}.`, urgent: true })
        return true
      }
      const text = await done(outcome)
      setFeedback(outcome.kind === 'saved' ? { text: `${text} Saved on this laptop. It will be sent ${later}.`, urgent: false } : { text, urgent: false })
      return true
    } finally {
      inFlight.current = false
      setBusy(null)
      setConfirmMissed(null)
      if (view.online) void reload()
      // The button that was pressed may be gone now, so keyboard users continue from the result message.
      if (!moving && !walkIn) feedbackRef.current?.focus()
    }
  }

  const callNext = () => {
    // The board shows its own pick at once. Online with nothing waiting, the cloud makes the real choice, so two
    // laptops tapping together call two patients, not one twice (Eric, 10 Dec). Offline, the board's pick is
    // the call, and is replayed as it is (decision #77).
    const t = nextToCall(sync.current.tickets)
    if (!t) {
      setFeedback({ text: 'Nobody has checked in yet.', urgent: false })
      feedbackRef.current?.focus()
      return
    }
    const live = sync.current
    const serverPicks = live.online && live.outbox.length === 0 && !(typeof navigator !== 'undefined' && navigator.onLine === false)
    return run({ kind: 'call', ticketId: t.id, code: t.code, serverPicks }, (outcome) => {
      if (outcome.kind !== 'sent' || outcome.called === undefined) return `${t.code} called to the desk.`
      if (outcome.called === null) return 'Nobody else has checked in. Another laptop called the last patient.'
      return `${outcome.called.code} called to the desk.`
    })
  }
  const checkIn = (t: Ticket) => run({ kind: 'arrived', ticketId: t.id, code: t.code }, () => `${t.code} checked in.`)
  const markDone = (t: Ticket) => run({ kind: 'seen', ticketId: t.id, code: t.code }, () => `${t.code} marked done.`)
  const recall = (t: Ticket) =>
    run({ kind: 'recall', ticketId: t.id, code: t.code }, () => `${t.code} recalled. They’re back behind those who are here.`)
  const markMissed = (t: Ticket) => run({ kind: 'no_show', ticketId: t.id, code: t.code }, () => `${t.code} marked missed.`)

  const openMove = (t: Ticket, button: HTMLElement) => {
    opener.current = button
    setMoving(t)
  }
  const closeMove = () => {
    setMoving(null)
    opener.current?.focus()
  }
  const submitMove = async (input: OverrideInput) => {
    const t = moving!
    const ok = await run({ kind: 'override', ticketId: t.id, code: t.code, input, fromPosition: t.position ?? null }, () => {
      const place = sync.current.tickets.find((x) => x.id === t.id)?.position
      return `${t.code} moved to place ${place}.`
    })
    if (ok) closeMove()
  }

  // Walk-ins. Offline (or with changes still waiting), the board numbers the ticket itself from the
  // reserved block B-901 to B-999 (decision #77). Online, the cloud gives the next number.
  const browserOffline = typeof navigator !== 'undefined' && navigator.onLine === false
  const numberOffline = !view.online || view.outbox.length > 0 || browserOffline
  const prefix = state.kind === 'ready' ? state.clinic.ticketPrefix : 'B'
  const offlineCode = numberOffline && frontDesk ? nextOfflineCode(view.tickets, prefix) : null
  // Offline numbers come only from the front desk's laptop (decision #77), so two laptops never give the same one.
  const notFrontDesk = () => {
    setFeedback({ text: 'Offline, only the front desk’s laptop can issue walk-in numbers. Send the patient there.', urgent: true })
    feedbackRef.current?.focus()
  }
  const openWalkIn = () => (numberOffline && !frontDesk ? notFrontDesk() : setWalkIn(true))
  const closeWalkIn = () => {
    setWalkIn(false)
    walkInOpener.current?.focus()
  }
  const issueWalkIn = async (input: DeskTicketInput) => {
    if (numberOffline && !frontDesk) {
      // The connection dropped while the form was open, on a laptop that isn't the front desk.
      closeWalkIn()
      return notFrontDesk()
    }
    const id = crypto.randomUUID()
    const code = offlineCode ?? 'New walk-in'
    const ok = await run(
      { kind: 'create', ticketId: id, code, clinicId: CLINIC_ID, input: offlineCode ? { ...input, id, code: offlineCode } : { ...input, id } },
      async () => {
        if (offlineCode) return `${offlineCode} issued. Give the patient this number.`
        await sync.refresh() // the cloud chose the number: show it
        const issued = sync.current.tickets.find((t) => t.id === id)?.code
        return issued && issued !== code ? `${issued} issued. Give the patient this number.` : 'Ticket issued.'
      },
    )
    if (ok) closeWalkIn()
  }

  // Today's service (#54) is sent straight away, not through the outbox: it needs the connection.
  const closeService = () => {
    setService(null)
    serviceOpener.current?.focus()
  }
  const saveService = async (input: ServiceStatusInput) => {
    setService({ busy: true, error: null })
    try {
      await api.setServiceStatus(CLINIC_ID, input, newIdempotencyKey())
    } catch (e) {
      const error =
        e instanceof ApiError
          ? `That didn’t work. ${e.message}`
          : 'No connection. Today’s service needs the internet: try again when the connection is back.'
      return setService({ busy: false, error })
    }
    closeService()
    setFeedback({ text: `Today’s service saved: prescriber ${input.prescriberIn ? 'in' : 'away'}.`, urgent: false })
    void reload()
  }

  const codeOf = (id: string) => all.find((t) => t.id === id)?.code
  // Two rooms can share a board: say who called each patient at a desk (simulated-users run, issue 5).
  const caller = calledBy(state.kind === 'ready' ? state.events : [])
  const today = new Date(now())

  if (tab === 'elsewhere')
    return (
      <StaffLayout api={api}>
        <header className="staff-header">
          <h1>Today’s queue</h1>
        </header>
        <div className="card notice" role="status">
          <h2>The board is open in another tab</h2>
          <p>Use that tab, so changes go out in the right order. If you close it, this tab takes over by itself.</p>
        </div>
      </StaffLayout>
    )

  return (
    <StaffLayout api={api}>
      <header className="staff-header">
        <div>
          <p className="staff-header__meta">
            {formatDay(today)}, {state.kind === 'ready' ? state.clinic.name : 'Loading clinic'}
          </p>
          <h1>Today’s queue</h1>
        </div>
        {/* Today's service (FR26, #54): from the clinic's status, which is null until staff set it today. */}
        {state.kind === 'ready' && (
          <div className="service">
            <p className={state.clinic.status?.prescriberIn === false ? 'service-pill service-pill--away' : 'service-pill'}>
              {!state.clinic.status ? 'Service not set today' : state.clinic.status.prescriberIn ? 'Prescriber in today' : 'Prescriber away today'}
            </p>
            {can('status') && (
              <button ref={serviceOpener} type="button" className="btn btn--ghost" aria-label="Change today’s service" onClick={() => setService({ busy: false, error: null })}>
                Change
              </button>
            )}
          </div>
        )}
      </header>

      <OfflineBar view={view} />
      <Refusals refusals={view.refusals} onDismiss={(key) => void sync.dismiss(key)} />

      {state.kind === 'loading' && <Loader label="Loading the queue…" />}

      {state.kind === 'error' && (
        <div className="card notice notice--urgent" role="alert">
          <p>Could not load the queue. {state.message}</p>
          <button type="button" className="btn btn--primary" onClick={() => void reload()}>
            Try again
          </button>
        </div>
      )}

      {/* Always in the page, so screen readers announce each result. */}
      <p ref={feedbackRef} tabIndex={-1} role="status" aria-live="polite" className={feedback?.urgent ? 'feedback notice--urgent' : 'feedback'}>
        {feedback?.text}
      </p>

      {state.kind === 'ready' && (
        <div className="board">
          <div className="board__main">
            <section className="card call" aria-label="Call the next patient">
              <p>
                <span className="mono call__count">{arrivedCount}</span> checked in and waiting
              </p>
              <div className="call__buttons">
                {/* Call next first: it is the main action, and the first one the keyboard reaches. */}
                {can('call') && (
                  <button type="button" className="btn btn--primary btn--big" onClick={() => void callNext()} aria-disabled={busy !== null}>
                    Call next patient
                  </button>
                )}
                {can('create') && (
                  <button ref={walkInOpener} type="button" className="btn btn--ghost btn--big" onClick={openWalkIn}>
                    New walk-in
                  </button>
                )}
              </div>
            </section>

            <section className="card queue" aria-labelledby="queue-title">
              <h2 id="queue-title" className="visually-hidden">
                Queue list
              </h2>
              <div className="queue__toolbar">
                <div className="queue__filters" role="group" aria-label="Show status">
                  {STATUS_FILTERS.map((f) => {
                    const count = byChannel.filter((t) => f.statuses.includes(t.status)).length
                    return (
                      <button key={f.label} type="button" className="chip" aria-pressed={filter === f.label} onClick={() => setFilter(f.label)}>
                        {f.label} <span className="mono">{count}</span>
                      </button>
                    )
                  })}
                </div>
                <label className="queue__channel">
                  Channel
                  <select value={channel} onChange={(e) => setChannel(e.target.value as Channel | 'all')}>
                    <option value="all">All</option>
                    <option value="ussd">USSD</option>
                    <option value="web">Web</option>
                    <option value="desk">Walk-in</option>
                  </select>
                </label>
              </div>

              {shown.length === 0 ? (
                <p className="queue__empty">No patients here right now.</p>
              ) : (
                <div className="queue__scroll">
                  <table className="queue__table">
                    <caption className="visually-hidden">
                      Patients, {filter === 'All' ? 'all statuses' : filter}, {shown.length} shown
                    </caption>
                    <thead>
                      <tr>
                        <th scope="col" className="q-place">Place</th>
                        <th scope="col" className="q-ticket">Ticket</th>
                        <th scope="col" className="q-phone">Phone</th>
                        <th scope="col" className="q-channel">Channel</th>
                        <th scope="col" className="q-expected">Expected</th>
                        <th scope="col" className="q-status">Status</th>
                        <th scope="col" className="q-actions">Action</th>
                      </tr>
                    </thead>
                    <tbody>
                      {shown.map((t) => (
                        <tr key={t.id} className={t.status === 'called' ? 'row--desk' : PAST.includes(t.status) ? 'row--past' : undefined}>
                          <QueueCells ticket={t} now={now()} by={t.status === 'called' ? caller.get(t.id) : undefined} />
                          <td className="q-actions">
                            <div className="actions">
                              {confirmMissed === t.id ? (
                                <>
                                  <button ref={confirmRef} type="button" className="btn btn--small btn--urgent" aria-disabled={busy !== null} onClick={() => void markMissed(t)}>
                                    Yes, mark {t.code} missed
                                  </button>
                                  <button type="button" className="btn btn--small btn--ghost" onClick={() => {
                                      setConfirmMissed(null)
                                      setReturnTo(t.id)
                                    }}
                                  >
                                    Keep
                                  </button>
                                </>
                              ) : (
                                rowActions(t, now()).filter((a) => can(ROW_ACTION[a])).map((a) => (
                                  <ActionButton
                                    key={a}
                                    action={a}
                                    ticket={t}
                                    disabled={busy !== null}
                                    onCheckIn={() => void checkIn(t)}
                                    onDone={() => void markDone(t)}
                                    onMissed={() => setConfirmMissed(t.id)}
                                    onRecall={() => void recall(t)}
                                    onMoveUp={(el) => openMove(t, el)}
                                  />
                                ))
                              )}
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
              <p className="queue__updated">
                Updated <span className="mono">{formatTime(state.updatedAt)}</span>
              </p>
            </section>
          </div>

          <div className="board__side">
          <aside className="card log" aria-labelledby="log-title">
            <h2 id="log-title">Logged today</h2>
            {view.outbox.length > 0 && (
              <ol className="log__pending" aria-label="Waiting to send">
                {[...view.outbox].reverse().map((c) => (
                  <li key={c.key}>
                    <span className="mono muted">{formatTime(c.occurredAt)}</span> <span>{describeCommand(c)}</span>{' '}
                    <span className="tag tag--pending">Not sent yet</span>
                  </li>
                ))}
              </ol>
            )}
            {state.events.length === 0 && view.outbox.length === 0 ? (
              <p className="muted">Nothing yet. Every staff action shows here.</p>
            ) : (
              <ol>
                {[...state.events].reverse().map((e) => {
                  const text = describeEvent(e, codeOf)
                  return text ? (
                    <li key={e.seq}>
                      <span className="mono muted">{formatTime(e.at)}</span> <span>{text}</span>
                    </li>
                  ) : null
                })}
              </ol>
            )}
          </aside>
          <FrontDeskSwitch onChange={setFrontDesk} />
          </div>
        </div>
      )}

      {walkIn && (
        <WalkInDialog
          offlineCode={offlineCode}
          noNumbersLeft={numberOffline && frontDesk && offlineCode === null}
          busy={busy !== null}
          onSubmit={(i) => void issueWalkIn(i)}
          onClose={closeWalkIn}
        />
      )}
      {service && state.kind === 'ready' && (
        <ServiceDialog status={state.clinic.status} busy={service.busy} error={service.error} onSubmit={(i) => void saveService(i)} onClose={closeService} />
      )}
      {moving && <MoveUpDialog ticket={moving} lineLength={lineLength} busy={busy !== null} onSubmit={(i) => void submitMove(i)} onClose={closeMove} />}
      {/* Once the board is up, the switch sits in the side column under "Logged today" (hi-fi). */}
      {state.kind !== 'ready' && <FrontDeskSwitch onChange={setFrontDesk} />}
    </StaffLayout>
  )
}

function QueueCells({ ticket: t, now, by }: { ticket: Ticket; now: number; by?: string }) {
  const label = STATUS_LABEL[t.status]
  const note = ticketNote(t, now)
  return (
    <>
      <td className="mono muted q-place">{t.position ?? ''}</td>
      <th scope="row" className="q-ticket">
        <span className="mono ticket">{t.code}</span>
        <small className="mono muted block">joined {formatTime(t.issuedAt)}</small>
      </th>
      <td className="mono q-phone">{t.phoneMasked ? <MaskedPhone masked={t.phoneMasked} /> : <span className="muted">No phone</span>}</td>
      <td className="q-channel">
        <span className="tag tag--channel">{CHANNEL_LABEL[t.channel]}</span>
      </td>
      <td className="mono q-expected">{t.predictedWait ? formatRange(t.predictedWait.expectedFrom, t.predictedWait.expectedTo) : ''}</td>
      <td className="q-status">
        <span className={`tag ${STATUS_CLASS[label]}`}>{label}</span>
        {note && <small className={note.urgent ? 'note note--urgent' : 'note'}>{note.text}</small>}
        {by && <small className="note">Called by {by}</small>}
      </td>
    </>
  )
}

interface ActionProps {
  action: ReturnType<typeof rowActions>[number]
  ticket: Ticket
  disabled: boolean
  onCheckIn: () => void
  onDone: () => void
  onMissed: () => void
  onRecall: () => void
  onMoveUp: (el: HTMLElement) => void
}

/** Each button names its ticket for screen readers ("Check in B-011"), since many rows share the same words. */
function ActionButton({ action, ticket, disabled, onCheckIn, onDone, onMissed, onRecall, onMoveUp }: ActionProps) {
  const label = { checkIn: 'Check in', moveUp: 'Move up', done: 'Mark done', recall: 'Recall', missed: 'Mark missed' }[action]
  const kind = { checkIn: 'btn--ok', moveUp: 'btn--ghost', done: 'btn--ok', recall: 'btn--ghost', missed: 'btn--ghost' }[action]
  const onClick = (el: HTMLButtonElement) =>
    action === 'checkIn'
      ? onCheckIn()
      : action === 'done'
        ? onDone()
        : action === 'recall'
          ? onRecall()
          : action === 'missed'
            ? onMissed()
            : onMoveUp(el)
  return (
    <button
      type="button"
      className={`btn btn--small ${kind}`}
      aria-disabled={disabled}
      aria-label={`${label} ${ticket.code}`}
      data-missed-for={action === 'missed' ? ticket.id : undefined}
      onClick={(e) => onClick(e.currentTarget)}
    >
      {label}
    </button>
  )
}
