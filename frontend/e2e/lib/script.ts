// The "nurse": taps the board like a clinic morning, about one action a second.
// The choice of who to tap comes from a seeded random generator, so the same seed on the same starting
// queue gives the same taps. That is what lets a no-outage reference run be compared with an outage run.
import type { Board } from './board'

export interface ScriptOptions {
  /** Pause between taps. The plan uses about 1 s ("compressed time"); 0 for smoke tests. */
  gapMs?: number
  /** Share of taps that are walk-ins at the desk (needs #84). */
  walkInShare?: number
}

/**
 * Do `n` staff actions. Each step looks at the buttons on screen and picks one, weighted towards
 * the common path: check in → call next → done. Missed and recall are rarer, as in a real clinic.
 * Returns how many actions it actually did (fewer if the queue ran dry).
 */
export async function tapActions(board: Board, n: number, random: () => number, opts: ScriptOptions = {}): Promise<number> {
  const { gapMs = 1_000, walkInShare = 0 } = opts
  let done = 0
  for (let i = 0; i < n; i++) {
    const r = random()
    const atDesk = await board.codesWith('Mark done')
    const canCheckIn = await board.codesWith('Check in')
    const pick = <T>(xs: T[]) => xs[Math.floor(random() * xs.length)]

    if (r < walkInShare) await board.walkIn()
    else if (atDesk.length > 0 && r < 0.55) {
      const code = pick(atDesk)
      const r2 = random()
      if (r2 < 0.85) await board.markDone(code)
      else if (r2 < 0.93) await board.recall(code)
      else await board.markMissed(code)
    } else if (canCheckIn.length > 0 && r < 0.8) await board.checkIn(pick(canCheckIn))
    else if ((await board.callNext()) === null) {
      if (canCheckIn.length === 0 && atDesk.length === 0) break // nobody left to act on
      if (canCheckIn.length > 0) await board.checkIn(pick(canCheckIn))
      else await board.markDone(pick(atDesk))
    }
    done++
    if (gapMs > 0) await board.page.waitForTimeout(gapMs)
  }
  return done
}
