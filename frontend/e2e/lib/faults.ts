// The four network faults in the core grid (experiment plan, "Factors"). Each fault starts when the
// outage begins and stops when it ends. Stopping always leaves the link healthy (`reset`), so a
// failed run can't leak a broken network into the next one.
import { API_PROXY, Toxiproxy } from './toxiproxy'
import type { TraceSlot } from './trace'

export type FaultKind = 'cut' | 'lost-replies' | 'lost-replies-many' | 'flapping' | 'measured'

export interface Fault {
  readonly kind: FaultKind
  start(): Promise<void>
  stop(): Promise<void>
  /** Measured fault only: when the link last came back after a failed slot (ms since epoch), or null. */
  linkUpAt?(): number | null
}

const sleep = (ms: number, signal: AbortSignal) =>
  new Promise<void>((resolve) => {
    if (signal.aborted) return resolve()
    const t = setTimeout(resolve, ms)
    signal.addEventListener('abort', () => {
      clearTimeout(t)
      resolve()
    }, { once: true })
  })

/** A loop that runs until `stop`, and `stop` waits for it to finish its current step. */
function looping(kind: FaultKind, tp: Toxiproxy, body: (signal: AbortSignal) => Promise<void>): Fault {
  let ctrl: AbortController | null = null
  let running: Promise<void> | null = null
  return {
    kind,
    async start() {
      if (running) throw new Error(`${kind} fault already started`)
      ctrl = new AbortController()
      running = body(ctrl.signal)
    },
    async stop() {
      ctrl?.abort()
      try {
        await running
      } finally {
        running = null
        await tp.reset()
      }
    },
  }
}

/** Clean cut: the API can't be reached at all. */
export function cut(tp: Toxiproxy, proxy = API_PROXY): Fault {
  return {
    kind: 'cut',
    start: async () => void (await tp.disable(proxy)),
    stop: async () => void (await tp.reset()),
  }
}

/**
 * Lost replies: the request reaches the API and the API acts, but the connection is reset as soon as
 * the first byte of the reply comes back (`reset_peer` on the downstream stream, timeout 0). This is
 * the failure idempotency keys exist for: the board must resend, and the API must not act twice.
 */
export function lostReplies(tp: Toxiproxy, proxy = API_PROXY, toxicity = 1): Fault {
  return {
    kind: toxicity === 1 ? 'lost-replies' : 'lost-replies-many',
    start: async () =>
      void (await tp.addToxic(proxy, { name: 'lost-replies', type: 'reset_peer', stream: 'downstream', toxicity, attributes: { timeout: 0 } })),
    stop: async () => void (await tp.reset()),
  }
}

/** Flapping: up for `upMs`, down for `downMs`, starting down. 20 s each in the plan. */
export function flapping(tp: Toxiproxy, { upMs = 20_000, downMs = 20_000 } = {}, proxy = API_PROXY): Fault {
  return looping('flapping', tp, async (signal) => {
    while (!signal.aborted) {
      await tp.disable(proxy)
      await sleep(downMs, signal)
      if (signal.aborted) break
      await tp.enable(proxy)
      await sleep(upMs, signal)
    }
  })
}

/**
 * Measured mobile conditions: replay a probe trace (scripts/network_probe.py, #94). Each row becomes
 * one slot: a failed request takes the link down for that slot; a working one adds its round-trip
 * time as latency, split evenly between the two directions. `speed` > 1 replays the day faster.
 * `startAt` is the row to start from (wraps around).
 */
export function measured(tp: Toxiproxy, slots: TraceSlot[], { speed = 1, startAt = 0 } = {}, proxy = API_PROXY): Fault {
  if (slots.length === 0) throw new Error('measured fault needs at least one trace slot')
  let upAt: number | null = null
  const fault = looping('measured', tp, async (signal) => {
    let down = false
    let latencyOn = false
    // Start each run somewhere else in the day (from its seed), so 25 short outages sample the whole
    // trace rather than replaying its first few minutes 25 times.
    const first = ((startAt % slots.length) + slots.length) % slots.length
    for (let i = first; !signal.aborted; i = (i + 1) % slots.length) {
      const slot = slots[i]
      if (!slot.ok) {
        if (!down) await tp.disable(proxy)
        down = true
      } else {
        if (down) {
          await tp.enable(proxy)
          upAt = Date.now()
        }
        down = false
        const half = Math.round(slot.rttMs / 2)
        if (!latencyOn) {
          await tp.addToxic(proxy, { name: 'rtt-up', type: 'latency', stream: 'upstream', attributes: { latency: half, jitter: 0 } })
          await tp.addToxic(proxy, { name: 'rtt-down', type: 'latency', stream: 'downstream', attributes: { latency: half, jitter: 0 } })
          latencyOn = true
        } else {
          await tp.updateToxic(proxy, 'rtt-up', { latency: half, jitter: 0 })
          await tp.updateToxic(proxy, 'rtt-down', { latency: half, jitter: 0 })
        }
      }
      await sleep(slot.durationMs / speed, signal)
    }
  })
  return Object.assign(fault, { linkUpAt: () => upAt })
}

export function makeFault(kind: FaultKind, tp: Toxiproxy, opts: { trace?: TraceSlot[]; speed?: number; startAt?: number } = {}): Fault {
  switch (kind) {
    case 'cut':
      return cut(tp)
    case 'lost-replies':
      return lostReplies(tp)
    case 'lost-replies-many':
      // Half of the replies dropped after the API acted (#13, analysis of round 2): with every reply dropped the
      // board goes offline after its first send, so only one action per outage reached the API. With half, the
      // board keeps sending through the outage and many actions, walk-ins included, lose their reply.
      return lostReplies(tp, API_PROXY, 0.5)
    case 'flapping':
      return flapping(tp)
    case 'measured':
      if (!opts.trace) throw new Error('measured fault needs a trace (TWEN_TRACE=path/to/probe.csv)')
      return measured(tp, opts.trace, { speed: opts.speed, startAt: opts.startAt })
  }
}
