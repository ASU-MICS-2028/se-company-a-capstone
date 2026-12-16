import { useEffect, useId, useRef, useState, type FormEvent, type KeyboardEvent } from 'react'
import type { ServiceStatus, ServiceStatusInput } from '../api/types'

interface Props {
  status: ServiceStatus | null | undefined
  busy: boolean
  error: string | null
  onSubmit: (input: ServiceStatusInput) => void
  onClose: () => void
}

/** What patients read in the USSD menu (and, when away, in their "come now" text): the backend's words (#54). */
const servicePreview = (prescriberIn: boolean, note: string) =>
  `${prescriberIn ? 'Doctor in today.' : 'Doctor away today.'}${note.trim() ? ` ${note.trim()}` : ''}`

/** Today's service (FR26; Figma "Today's service"): prescriber in or away, with a short note for patients. */
export function ServiceDialog({ status, busy, error, onSubmit, onClose }: Props) {
  const titleId = useId()
  const errorId = useId()
  const noteHint = useId()
  const box = useRef<HTMLDivElement>(null)
  const first = useRef<HTMLInputElement>(null)
  const [prescriberIn, setPrescriberIn] = useState(status?.prescriberIn ?? true)
  const [note, setNote] = useState(status?.note ?? '')

  useEffect(() => {
    first.current?.focus()
  }, [])

  const submit = (e: FormEvent) => {
    e.preventDefault()
    if (!busy) onSubmit({ prescriberIn, note: note.trim() || null })
  }

  // Escape closes. Tab stays inside the dialog (as in MoveUpDialog).
  const onKeyDown = (e: KeyboardEvent) => {
    if (e.key === 'Escape') {
      e.stopPropagation()
      if (!busy) onClose()
      return
    }
    if (e.key !== 'Tab' || !box.current) return
    const items = box.current.querySelectorAll<HTMLElement>('input, button:not([disabled])')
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
        <h2 id={titleId}>Today’s service</h2>
        <form onSubmit={submit} noValidate className="form">
          <label className="check">
            <input ref={first} type="checkbox" role="switch" checked={prescriberIn} onChange={(e) => setPrescriberIn(e.target.checked)} />
            Prescriber in today
          </label>
          <label>
            Note for patients (optional)
            <input type="text" maxLength={160} value={note} onChange={(e) => setNote(e.target.value)} aria-describedby={noteHint} />
            <small id={noteHint} className="muted">
              Up to 160 characters. Patients see as much as fits their screen.
            </small>
          </label>
          <p className="service-preview">
            Patients see this before they join, in the USSD menu{prescriberIn ? '' : ' and in their texts'}:
            <span className="mono">{servicePreview(prescriberIn, note)}</span>
          </p>
          {error && (
            <p id={errorId} role="alert" className="notice--urgent">
              {error}
            </p>
          )}
          <div className="dialog__buttons">
            <button type="submit" className="btn btn--primary" disabled={busy} aria-describedby={error ? errorId : undefined}>
              Save
            </button>
            <button type="button" className="btn btn--ghost" aria-disabled={busy} onClick={() => !busy && onClose()}>
              Cancel
            </button>
          </div>
        </form>
        <p className="muted dialog__foot">Saved changes are logged with your name.</p>
      </div>
    </div>
  )
}
