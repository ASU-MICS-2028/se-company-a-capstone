// The "nurse": taps the board like a clinic morning, about one action a second.
// Who gets tapped is decided before the run (#13, fixed tickets): a seeded plan worked out from the
// starting queue, not from what is on screen at the time. The same seed gives the same tickets in the
// outage run and in its no-outage reference run, even when the cloud changes the list during one of them,
// so a difference in the final queue is the board's, not the script's.
import type { Board } from './board'

export interface ScriptOptions {
  /** Pause between taps. The plan uses about 1 s ("compressed time"); 0 for smoke tests. */
  gapMs?: number
}

export interface Step {
  action: 'arrived' | 'call' | 'seen' | 'recall' | 'no_show' | 'walk_in'
  /** The ticket to tap. Null for "call next" (the board picks) and for a walk-in (the board numbers it). */
  code: string | null
}

/**
 * `n` steps from a queue where `waiting` can be checked in, weighted towards the common path:
 * check in → call next → done. Missed and recall are rarer, as in a real clinic. The plan follows the
 * queue as it would be with nothing else happening: the board calls the first one checked in (by code),
 * and a recall goes to the back of those who are here. Fewer than `n` steps if the queue runs dry.
 */
export function planTaps(n: number, random: () => number, waiting: readonly string[], { walkInShare = 0 } = {}): Step[] {
  const canCheckIn = [...waiting]
  const here: string[] = [] // checked in, in the order the board calls them
  const atDesk: string[] = []
  const steps: Step[] = []
  const take = (xs: string[]) => xs.splice(Math.floor(random() * xs.length), 1)[0]
  const checkIn = () => {
    const code = take(canCheckIn)
    here.splice(here.filter((c) => c < code).length, 0, code) // ponytail: line order by code; recalls make it approximate
    steps.push({ action: 'arrived', code })
  }
  for (let i = 0; i < n; i++) {
    const r = random()
    // Walk-ins: off unless asked for, and then the same random draw decides, so plans without them don't change.
    if (r < walkInShare) steps.push({ action: 'walk_in', code: null })
    else if (atDesk.length > 0 && r < 0.55) {
      const code = take(atDesk)
      const r2 = random()
      if (r2 < 0.85) steps.push({ action: 'seen', code })
      else if (r2 < 0.93) {
        steps.push({ action: 'recall', code })
        here.push(code)
      } else steps.push({ action: 'no_show', code })
    } else if (canCheckIn.length > 0 && r < 0.8) checkIn()
    else if (here.length > 0) {
      atDesk.push(here.shift()!)
      steps.push({ action: 'call', code: null })
    } else if (canCheckIn.length > 0) checkIn()
    else if (atDesk.length > 0) steps.push({ action: 'seen', code: take(atDesk) })
    else break // nobody left to act on
  }
  return steps
}

const BUTTON = { arrived: 'Check in', seen: 'Mark done', recall: 'Recall', no_show: 'Mark missed', walk_in: '' } as const

/**
 * Do the planned steps. A step whose ticket has no matching button on screen (the cloud cancelled it, or
 * the board called someone else) is skipped and counted, never swapped for another ticket.
 */
export async function tapPlan(board: Board, steps: readonly Step[], { gapMs = 1_000 }: ScriptOptions = {}) {
  let done = 0
  let skipped = 0
  for (const step of steps) {
    if (step.action === 'call') {
      await board.callNext()
    } else if (step.action === 'walk_in') {
      await board.walkIn()
    } else if (!(await board.codesWith(BUTTON[step.action])).includes(step.code!)) {
      skipped++
      continue
    } else if (step.action === 'arrived') await board.checkIn(step.code!)
    else if (step.action === 'seen') await board.markDone(step.code!)
    else if (step.action === 'recall') await board.recall(step.code!)
    else await board.markMissed(step.code!)
    done++
    if (gapMs > 0) await board.page.waitForTimeout(gapMs)
  }
  return { done, skipped }
}

/** Plan from the queue on screen now, then tap. For the smoke test; the experiment plans the whole run up front. */
export async function tapActions(board: Board, n: number, random: () => number, opts: ScriptOptions = {}): Promise<number> {
  return (await tapPlan(board, planTaps(n, random, await board.codesWith('Check in')), opts)).done
}
