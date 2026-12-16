import { useCallback, useEffect, useState } from 'react'
import { useParams } from 'react-router'
import { api as defaultApi, type TwenApi } from '../api/client'
import { ApiError, type PublicTicket } from '../api/types'
import { dayWord, formatRange, formatTime, ordinal } from '../lib/format'
import { MaskedPhone } from '../lib/MaskedPhone'
import { PatientLayout } from './PatientLayout'
import { USSD_CODE } from './ussd'
import { BANDS, leaveAdvice, type Band } from './travel'

const CLOSED = ['seen', 'no_show', 'cancelled']

type State = { kind: 'loading' } | { kind: 'missing' } | { kind: 'error' } | { kind: 'ready'; ticket: PublicTicket; at: number; stale: boolean }

interface Props {
  api?: TwenApi
  /** The contract asks the page to poll at most every 30 s. */
  refreshMs?: number
  now?: () => number
}

/** The patient's ticket page. It refreshes itself, and stops once the visit is over. */
export function TicketPage({ api = defaultApi, refreshMs = 30_000, now = Date.now }: Props) {
  const { ticketId = '' } = useParams()
  const [state, setState] = useState<State>({ kind: 'loading' })

  const load = useCallback(async () => {
    try {
      const ticket = await api.getWebTicket(ticketId)
      setState({ kind: 'ready', ticket, at: now(), stale: false })
    } catch (e) {
      if (e instanceof ApiError && e.status === 404) return setState({ kind: 'missing' })
      setState((s) => (s.kind === 'ready' ? { ...s, stale: true } : { kind: 'error' }))
    }
  }, [api, ticketId, now])

  const closed = state.kind === 'ready' && CLOSED.includes(state.ticket.status)
  // Nothing more to fetch once the visit is over, or the ticket doesn't exist.
  const stop = closed || state.kind === 'missing'

  useEffect(() => {
    void load()
  }, [load])

  useEffect(() => {
    if (stop || refreshMs <= 0) return
    const id = setInterval(() => void load(), refreshMs)
    return () => clearInterval(id)
  }, [load, refreshMs, stop])

  return (
    <PatientLayout>
      {state.kind === 'loading' && <p role="status">Loading your ticket…</p>}
      {state.kind === 'missing' && (
        <div className="card-p card-p--plain" role="alert">
          <h1>We can’t find this ticket</h1>
          <p>To see your ticket, dial {USSD_CODE} on the phone you joined with and choose 2, “Check my ticket”.</p>
        </div>
      )}
      {state.kind === 'error' && (
        <div className="card-p card-p--plain" role="alert">
          <h1>We couldn’t load your ticket</h1>
          <p>Check your connection.</p>
          <button type="button" className="pbtn" onClick={() => void load()}>
            Try again
          </button>
        </div>
      )}
      {state.kind === 'ready' && <TicketView ticket={state.ticket} now={now()} />}
      {state.kind === 'ready' && (
        <p className="muted small">
          {state.stale ? 'No connection. Showing your ticket from ' : 'Updated '}
          <span className="mono">{formatTime(new Date(state.at))}</span>
          {closed ? '.' : '. This page updates by itself.'}
        </p>
      )}
    </PatientLayout>
  )
}

function TicketView({ ticket: t, now }: { ticket: PublicTicket; now: number }) {
  // The ticket carries the travel band (contract), so a text-message link works on any phone.
  const band: Band = t.travelBand
  const bandLabel = BANDS.find((b) => b.value === band)?.label
  const closed = CLOSED.includes(t.status)
  const active = ['waiting', 'notified', 'arrived'].includes(t.status)
  return (
    <>
      <div className="ticket-head">
        <span className="ticket-head__label">Your ticket</span>
        <h1 className="ticket-code">{t.code}</h1>
        {/* Place in line, worded as on USSD (FR04). The contract sends null once the ticket is called or closed. */}
        {t.position != null && <p className="ticket-head__place">{ordinal(t.position)} in line today</p>}
      </div>
      {active && (
        <dl className="summary">
          <div>
            <dt>Expected at the desk</dt>
            <dd>{t.predictedWait ? withDay(formatRange(t.predictedWait.expectedFrom, t.predictedWait.expectedTo), t.predictedWait.expectedFrom, now) : 'Not known yet'}</dd>
          </div>
          <div>
            <dt>Your travel time</dt>
            <dd>{bandLabel}</dd>
          </div>
          <div>
            <dt>Texts go to</dt>
            <dd>{t.phoneMasked && <MaskedPhone masked={t.phoneMasked} />}</dd>
          </div>
        </dl>
      )}
      {/* Read out when the card changes (e.g. "Leave now"), not on every 30-second refresh. */}
      <div aria-live="polite">
        <Status ticket={t} band={band} bandLabel={bandLabel?.toLowerCase()} now={now} />
      </div>
      {t.status !== 'no_show' && t.status !== 'cancelled' && <Progress step={stepOf(t, band, now)} />}
      <p className="ticket-foot">
        {closed ? (
          <>
            Texts go to {t.phoneMasked && <MaskedPhone className="mono" masked={t.phoneMasked} />}.
          </>
        ) : (
          'Show this ticket number at the front desk when you arrive.'
        )}
      </p>
    </>
  )
}

const STEPS = ['Booked', 'Leave home', 'Checked in', 'At the desk']

/** Which step the patient is on: 0 booked (no leave time yet), 1 leave home, 2 checked in, 3 at the desk, 4 seen (all done). */
function stepOf(t: PublicTicket, band: Band | null, now: number): number {
  switch (t.status) {
    case 'waiting':
      return leaveAdvice(t, band, now).kind === 'unknown' ? 0 : 1
    case 'notified':
      return 1
    case 'arrived':
      return 2
    case 'called':
      return 3
    default:
      return 4
  }
}

function Progress({ step }: { step: number }) {
  return (
    <ol className="progress" aria-label="Your visit">
      {STEPS.map((label, i) => (
        <li key={label} className={i < step ? 'progress__step progress__step--done' : i === step ? 'progress__step progress__step--now' : 'progress__step'} aria-current={i === step ? 'step' : undefined}>
          {label}
        </li>
      ))}
    </ol>
  )
}

function Status({ ticket: t, band, bandLabel, now }: { ticket: PublicTicket; band: Band | null; bandLabel?: string; now: number }) {
  switch (t.status) {
    case 'waiting': {
      const advice = leaveAdvice(t, band, now)
      if (advice.kind === 'leaveAt')
        return (
          <section className="card-p card-p--gold" aria-label="When to leave">
            <p className="card-p__kicker">Leave home around</p>
            <p className="card-p__big">{formatTime(advice.at)}</p>
            <LeaveDay at={advice.at} now={now} />
            <p>Based on {bandLabel} travel. We’ll text you if this changes, and again when it’s time to leave.</p>
          </section>
        )
      // "Leave now" shows only once the come-now text has gone out (status `notified`), so the page and the phone never disagree.
      if (advice.kind === 'leaveNow')
        return (
          <section className="card-p card-p--gold" aria-label="When to leave">
            <p className="card-p__kicker">Get ready</p>
            <p className="card-p__big card-p__big--md">Leave soon</p>
            <p>Your turn is close. We’ll text you the moment it’s time to leave.</p>
          </section>
        )
      return (
        <section className="card-p card-p--gold" aria-label="When to leave">
          <p className="card-p__kicker">You’re in the queue</p>
          <p>We’ll text you when it’s time to leave.</p>
        </section>
      )
    }
    case 'notified':
      return <LeaveNow holdUntil={t.holdUntil} />
    case 'arrived':
      return (
        <section className="card-p card-p--plain" aria-label="Status">
          <p className="card-p__big card-p__big--md">You’re checked in</p>
          <p>Please wait nearby. Staff will call your ticket number.</p>
        </section>
      )
    case 'called':
      return (
        <section className="card-p card-p--turn" aria-label="Status">
          <p className="card-p__kicker">It’s your turn</p>
          <p className="card-p__big card-p__big--md">Go to the desk now</p>
        </section>
      )
    case 'seen':
      return (
        <section className="card-p card-p--plain" aria-label="Status">
          <p className="card-p__big card-p__big--md">You’ve been seen</p>
          <p>Thank you for using Twɛn. You can close this page.</p>
        </section>
      )
    case 'no_show':
      return (
        <section className="card-p card-p--missed" aria-label="Status">
          <p className="card-p__big card-p__big--md">You missed your turn</p>
          <p>If you still need to be seen today, ask at the front desk.</p>
        </section>
      )
    default:
      return (
        <section className="card-p card-p--plain" aria-label="Status">
          <p className="card-p__big card-p__big--md">This ticket was cancelled</p>
          <p>If this is a mistake, ask at the front desk.</p>
        </section>
      )
  }
}

function LeaveNow({ holdUntil }: { holdUntil?: string | null }) {
  return (
    <section className="card-p card-p--leave-now" aria-label="When to leave">
      <p className="card-p__kicker">It’s time</p>
      <p className="card-p__big">Leave now</p>
      <p>
        Head to the clinic and show your ticket number at the front desk.
        {holdUntil && (
          <>
            {' '}
            We hold your place until <span className="mono">{formatTime(holdUntil)}</span>.
          </>
        )}
      </p>
    </section>
  )
}

/** Says which day to leave when it isn't today, so "07:10" after an evening booking can't be read as this morning (Eric, 10 Dec). */
function LeaveDay({ at, now }: { at: Date; now: number }) {
  const day = dayWord(at, now)
  return day ? (
    <p>
      <strong>{day[0].toUpperCase() + day.slice(1)}</strong>
    </p>
  ) : null
}

/** "00:10 to 00:25 tomorrow": the range says its day too, when it starts on a later day than today. */
const withDay = (text: string, fromIso: string, now: number) => {
  const day = dayWord(new Date(fromIso), now)
  return day ? `${text} ${day}` : text
}
