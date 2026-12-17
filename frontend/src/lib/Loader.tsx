import './nav.css'

/**
 * Twɛn's loading mark: a short line of dots that steps forward, the one at the front turning gold as it is called.
 * `label` is read out and shown; `inline` is the small version for inside a busy button.
 */
export function Loader({ label, inline = false }: { label?: string; inline?: boolean }) {
  const dots = (
    <span className={inline ? 'queue-dots queue-dots--sm' : 'queue-dots'} aria-hidden="true">
      <i />
      <i />
      <i />
      <i />
      <i />
    </span>
  )
  if (inline) return dots
  return (
    <div className="loader" role="status">
      {dots}
      {label && <span className="loader__label">{label}</span>}
    </div>
  )
}
