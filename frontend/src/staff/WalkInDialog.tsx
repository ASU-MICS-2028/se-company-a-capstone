import { useEffect, useId, useRef, useState, type FormEvent, type KeyboardEvent } from 'react'
import type { DeskTicketInput } from '../api/types'
import { toE164 } from '../patient/phone'
import { BANDS } from '../patient/travel'

interface Props {
  /** Offline: the number this ticket will get (B-901...), shown before issuing. Online: null, the cloud numbers it. */
  offlineCode: string | null
  /** Offline and the reserved block is used up. */
  noNumbersLeft: boolean
  busy: boolean
  onSubmit: (input: DeskTicketInput) => void
  onClose: () => void
}

/** Any E.164 number at the desk (contract), with Ghana numbers typed the usual way ("024 400 0111"). */
function deskPhone(typed: string): string | null {
  const compact = typed.replace(/[\s\-().]/g, '')
  if (/^\+[1-9][0-9]{7,14}$/.test(compact)) return compact
  return toE164(typed)
}

/** Issue a ticket for a patient at the desk, including one with no phone (contract: createTicket). */
export function WalkInDialog({ offlineCode, noNumbersLeft, busy, onSubmit, onClose }: Props) {
  const titleId = useId()
  const errorId = useId()
  const box = useRef<HTMLDivElement>(null)
  const first = useRef<HTMLInputElement>(null)
  const [phone, setPhone] = useState('')
  const [language, setLanguage] = useState<DeskTicketInput['language']>('en')
  const [offSite, setOffSite] = useState(false)
  const [band, setBand] = useState('')
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    first.current?.focus()
  }, [])

  const submit = (e: FormEvent) => {
    e.preventDefault()
    const typed = phone.trim()
    const e164 = typed ? deskPhone(typed) : null
    if (typed && !e164) return setError('That phone number doesn’t look right. Try 024 400 0111, or leave it empty.')
    if (offSite && !e164) return setError('To wait away and come back when texted, the patient needs a phone.')
    if (offSite && !band) return setError('Choose how long it takes them to get back here.')
    setError(null)
    onSubmit({
      phone: e164,
      language,
      waitOffSite: offSite,
      travelBand: offSite ? (band as DeskTicketInput['travelBand']) : null,
    })
  }

  // Escape closes. Tab stays inside the dialog.
  const onKeyDown = (e: KeyboardEvent) => {
    if (e.key === 'Escape') {
      e.stopPropagation()
      if (!busy) onClose()
      return
    }
    if (e.key !== 'Tab' || !box.current) return
    const items = box.current.querySelectorAll<HTMLElement>('input, select, button:not([disabled])')
    const firstItem = items[0]
    const lastItem = items[items.length - 1]
    if (e.shiftKey && document.activeElement === firstItem) {
      e.preventDefault()
      lastItem.focus()
    } else if (!e.shiftKey && document.activeElement === lastItem) {
      e.preventDefault()
      firstItem.focus()
    }
  }

  return (
    <div className="backdrop">
      <div ref={box} className="dialog" role="dialog" aria-modal="true" aria-labelledby={titleId} onKeyDown={onKeyDown}>
        <h2 id={titleId}>New walk-in</h2>
        {noNumbersLeft ? (
          <p className="notice--urgent" role="alert">
            All offline numbers (901 to 999) are used today. Give paper numbers until the connection is back.
          </p>
        ) : (
          <p className="muted">
            {offlineCode ? (
              <>
                Offline: this ticket will be <span className="mono">{offlineCode}</span>. It joins the queue when the connection is back.
              </>
            ) : (
              'They join the end of the queue.'
            )}
          </p>
        )}
        <form onSubmit={submit} noValidate className="form">
          <label>
            Phone (optional)
            <input
              ref={first}
              type="tel"
              inputMode="tel"
              autoComplete="off"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              aria-describedby={error ? errorId : undefined}
            />
          </label>
          <label>
            Language for texts
            <select value={language} onChange={(e) => setLanguage(e.target.value as DeskTicketInput['language'])}>
              <option value="en">English</option>
              <option value="tw">Twi</option>
            </select>
          </label>
          <label className="check">
            <input type="checkbox" checked={offSite} onChange={(e) => setOffSite(e.target.checked)} />
            They’ll wait away and come back when texted
          </label>
          {offSite && (
            <label>
              Time to get back here
              <select value={band} onChange={(e) => setBand(e.target.value)}>
                <option value="">Choose a time</option>
                {BANDS.map((b) => (
                  <option key={b.value} value={b.value}>
                    {b.label}
                  </option>
                ))}
              </select>
            </label>
          )}
          {error && (
            <p id={errorId} role="alert" className="notice--urgent">
              {error}
            </p>
          )}
          <div className="dialog__buttons">
            <button type="submit" className="btn btn--primary" disabled={busy || noNumbersLeft}>
              Issue ticket
            </button>
            <button type="button" className="btn btn--ghost" aria-disabled={busy} onClick={() => !busy && onClose()}>
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
