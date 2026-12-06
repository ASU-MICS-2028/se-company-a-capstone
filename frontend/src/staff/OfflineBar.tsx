// What staff see about the connection (decision PR #77, points 2 and 6).
import { formatTime } from '../lib/format'
import { describeCommand } from '../offline/commands'
import type { Refusal } from '../offline/store'
import type { BoardView } from '../offline/sync'

const changes = (n: number) => (n === 1 ? '1 change' : `${n} changes`)

/**
 * Offline: since when, and how many changes wait on this laptop. Back online: how many went out.
 * Always in the page as a live region, so a screen reader hears when the connection drops or returns.
 */
export function OfflineBar({ view }: { view: BoardView }) {
  let text: string | null = null
  let offline = false
  if (view.online && view.signedOut) {
    // The API answered 401 or 403. Taps are kept, in order, until staff sign in again.
    offline = true
    const waiting = view.outbox.length
    text =
      waiting === 0
        ? 'Signed out. Sign in again to keep the board up to date.'
        : `Signed out. Sign in again to send ${changes(waiting)}. They are saved on this laptop.`
  } else if (!view.online && view.offlineSince) {
    offline = true
    const waiting = view.outbox.length
    text = `Offline since ${formatTime(view.offlineSince)}. You can keep working: changes are saved on this laptop. ${
      waiting === 0 ? 'Nothing waiting to send.' : `${changes(waiting)} waiting to send.`
    } New USSD and web patients show up when the connection is back.`
  } else if (view.sentAfterOutage > 0) {
    text = `Back online. ${changes(view.sentAfterOutage)} sent.`
  }
  return (
    <p role="status" aria-live="polite" className={offline ? 'sync-bar sync-bar--offline' : text ? 'sync-bar' : 'sync-bar sync-bar--empty'}>
      {text}
    </p>
  )
}

/** Actions the API turned down after an outage. Nothing is dropped silently: staff sort each one out. */
export function Refusals({ refusals, onDismiss }: { refusals: Refusal[]; onDismiss: (key: string) => void }) {
  if (refusals.length === 0) return null
  return (
    <section className="card refusals" aria-labelledby="refusals-title">
      <h2 id="refusals-title">Couldn’t apply after the outage</h2>
      <p className="muted">The queue changed while this laptop was offline. Check each one with the patient.</p>
      <ul>
        {refusals.map((r) => (
          <li key={r.command.key}>
            <span>
              <span className="mono muted">{formatTime(r.command.occurredAt)}</span> {describeCommand(r.command)} {r.reason}
            </span>
            <button type="button" className="btn btn--small btn--ghost" onClick={() => onDismiss(r.command.key)} aria-label={`Sorted: ${describeCommand(r.command)}`}>
              Sorted
            </button>
          </li>
        ))}
      </ul>
    </section>
  )
}
