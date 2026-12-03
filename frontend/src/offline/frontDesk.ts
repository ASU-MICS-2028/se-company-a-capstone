// Which laptop is the front desk's board (Kobina's choice, 3 Dec): a one-time switch on that
// device, saved in its browser. Only the front-desk board tells the cloud how many taps it still has
// to send (`pending`, contract v0.2.1), so the cloud holds "come now" texts for that board alone.
// Other laptops (a doctor's, say) leave it off. It is a per-device setting, so it lives in this
// browser's storage, and the board works the same if that storage is blocked (the switch is just off).

const KEY = 'twen-front-desk'

export function isFrontDesk(): boolean {
  try {
    return localStorage.getItem(KEY) === 'yes'
  } catch {
    return false
  }
}

export function setFrontDesk(on: boolean): void {
  try {
    if (on) localStorage.setItem(KEY, 'yes')
    else localStorage.removeItem(KEY)
  } catch {
    // Storage blocked (some private windows): the switch can't be kept, so it stays off.
  }
}
