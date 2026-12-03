// One board per laptop at a time. Two tabs of the board would each keep their own outbox and send
// them in parallel, so the API could get "call" from one tab before "check in" from the other.
// The browser's Web Locks let only one tab hold the board; a second tab waits, and takes over when
// the first one closes (review of PR #78).

export type TabState = 'checking' | 'here' | 'elsewhere'

const NAME = 'twen-staff-board'

/** The browser's lock manager, where it has one (every current browser; not jsdom). */
const lockManager = (): LockManager | undefined => (typeof navigator !== 'undefined' ? navigator.locks : undefined)

/** Where there are no Web Locks, the board just runs: one tab is then a rule for staff, not a lock. */
export const firstTabState = (): TabState => (lockManager() ? 'checking' : 'here')

/**
 * Hold the board's lock for as long as this tab is open. Calls `onChange('here')` once this tab holds
 * it, or `onChange('elsewhere')` while another tab does. Returns a function that lets it go.
 */
export function holdBoard(onChange: (s: TabState) => void, locks = lockManager(), name = NAME): () => void {
  if (!locks) {
    onChange('here')
    return () => {}
  }
  let letGo = () => {}
  const held = new Promise<void>((resolve) => (letGo = resolve))
  const stop = new AbortController()
  let stopped = false
  const take = () => {
    if (stopped) return Promise.resolve()
    onChange('here')
    return held // the lock stays ours until this promise settles
  }
  locks
    .request(name, { ifAvailable: true }, (lock) => {
      if (lock) return take()
      if (stopped) return
      onChange('elsewhere')
      // Wait in line for the other tab to close, then take over.
      locks.request(name, { signal: stop.signal }, take).catch(() => {})
    })
    .catch(() => onChange('here'))
  return () => {
    stopped = true
    stop.abort()
    letGo()
  }
}
