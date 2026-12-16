// Special scenarios S1–S8 of the experiment plan (docs/quality/offline-board-experiment.md). Each run starts on
// a fresh database and checks the plan's "Expected" column automatically. Every check is written to the run's
// checks.json (expected, observed, pass), with the tap log and the database export, whether it passes or not.
// TWEN_SCENARIOS=S1,S3a picks scenarios; TWEN_RUNS sets runs per scenario (default 5).
// Needs the same stack as the core grid, plus TWEN_HELPER_CMD (scripts/experiment.py) and TWEN_STAFF_TOKEN.
import { expect, test, type Browser, type BrowserContext, type Page } from '@playwright/test'
import { execSync, spawn } from 'node:child_process'
import { mkdir, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { Board } from '../../lib/board'
import { cut } from '../../lib/faults'
import { rng, seedFor } from '../../lib/grid'
import { buildOracleLog, oracleCsv } from '../../lib/oracleLog'
import { env, healthyLink, missingPieces } from '../../lib/stack'
import { TapLog } from '../../lib/tapLog'

const runs = Number(process.env.TWEN_RUNS ?? 5)
const outDir = process.env.TWEN_OUT ?? 'runs'
const only = process.env.TWEN_SCENARIOS?.split(',').map((s) => s.trim())
const helper = (args: string) => execSync(`${process.env.TWEN_HELPER_CMD} ${args}`, { encoding: 'utf8' }).trim()
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms))
const REFUSALS = 'Couldn’t apply after the outage'
const code = (i: number) => `B-${String(i + 1).padStart(3, '0')}` // seeded ticket i is B-(i+1), phone made_up_phone(i)

let missing: string[] = []
test.beforeAll(async () => {
  missing = await missingPieces()
  if (!process.env.TWEN_HELPER_CMD) missing.push('TWEN_HELPER_CMD is not set (scripts/experiment.py)')
})

// --- the API, read directly (never through Toxiproxy), with the board's staff token ---------------------------

async function api<T>(path: string): Promise<T> {
  const r = await fetch(new URL(path, env.apiDirect), { headers: { Authorization: `Bearer ${process.env.TWEN_STAFF_TOKEN}` } })
  return (await r.json()) as T
}
type Ticket = { id: string; code: string; status: string; channel: string }
type Event = { seq: number; type: string; ticketId: string | null; at: string; actor: string; data: Record<string, unknown> }
const ALL = 'waiting,notified,arrived,called,seen,no_show,cancelled'
const tickets = async () => (await api<{ tickets: Ticket[] }>(`/clinics/demo-opd/queue?status=${ALL}`)).tickets
const statusOf = async (c: string) => (await tickets()).find((t) => t.code === c)?.status ?? 'missing'
async function events(): Promise<Event[]> {
  const all: Event[] = []
  for (;;) {
    const page = (await api<{ events: Event[] }>(`/clinics/demo-opd/events?limit=500${all.length ? `&after=${all.at(-1)!.seq}` : ''}`)).events
    all.push(...page)
    if (page.length < 500) return all
  }
}

// --- one run -------------------------------------------------------------------------------------------------

interface Check {
  check: string
  expected: string
  observed: string
  pass: boolean
}

class Run {
  readonly checks: Check[] = []
  readonly boards: Board[] = []
  readonly contexts: BrowserContext[] = []
  readonly log = new TapLog()
  readonly random: () => number
  constructor(
    readonly id: string,
    readonly dir: string,
    readonly browser: Browser,
    readonly tp: Awaited<ReturnType<typeof healthyLink>>,
  ) {
    this.random = rng(seedFor(id, 0))
  }

  static async start(scenario: string, run: number, browser: Browser) {
    const id = `${scenario}/${String(run).padStart(2, '0')}`
    const dir = join(outDir, id)
    await mkdir(dir, { recursive: true })
    execSync(env.freshDbCommand!, { stdio: 'inherit' })
    return new Run(id, dir, browser, await healthyLink())
  }

  async context(opts: Parameters<Browser['newContext']>[0] = {}) {
    const ctx = await this.browser.newContext(opts)
    this.contexts.push(ctx)
    return ctx
  }

  async board(ctx: BrowserContext, frontDesk = true) {
    const b = await Board.open(ctx, this.log)
    if (frontDesk) await b.setFrontDesk(true)
    this.boards.push(b)
    return b
  }

  check(check: string, expected: unknown, observed: unknown, pass = JSON.stringify(expected) === JSON.stringify(observed)) {
    this.checks.push({ check, expected: String(expected), observed: String(observed), pass })
  }

  /** Save the tap log, the oracle input and the checks, export the database, close the browsers. */
  async finish(extra: Record<string, unknown> = {}) {
    for (const b of this.boards) if (!b.page.isClosed()) await b.collect()
    const intended = this.boards.flatMap((b) => b.intended)
    const { rows, mismatches } = buildOracleLog(intended, this.log.taps)
    await writeFile(join(this.dir, 'taps.csv'), oracleCsv(rows))
    await this.log.save(join(this.dir, 'board-outbox.csv'))
    await writeFile(join(this.dir, 'intended.json'), JSON.stringify(intended, null, 2))
    await writeFile(join(this.dir, 'mismatches.json'), JSON.stringify(mismatches, null, 2))
    await writeFile(join(this.dir, 'checks.json'), JSON.stringify({ run: this.id, ...extra, checks: this.checks }, null, 2))
    if (env.exportCommand) execSync(env.exportCommand.replaceAll('{run}', this.id), { stdio: 'inherit' })
    for (const ctx of this.contexts) await ctx.close().catch(() => undefined)
    for (const c of this.checks) expect.soft(c.pass, `${this.id}: ${c.check} (expected ${c.expected}, got ${c.observed})`).toBe(true)
  }
}

const listed = async (page: Page) => page.getByRole('region', { name: REFUSALS }).getByRole('listitem').allInnerTexts()
/** Distinct seeded tickets for a run, from its own seed, away from the front of the line. */
const pick = (r: Run, n: number) => {
  const xs = new Set<number>()
  while (xs.size < n) xs.add(10 + Math.floor(r.random() * 120))
  return [...xs]
}

// --- the scenarios -------------------------------------------------------------------------------------------

type Scenario = { id: string; title: string; minutes?: number; body: (r: Run) => Promise<void> }

const SCENARIOS: Scenario[] = [
  {
    id: 'S1',
    title: 'a patient cancels by USSD while the offline board marks them arrived',
    body: async (r) => {
      const [victim, a, b] = pick(r, 3)
      const board = await r.board(await r.context())
      const link = cut(r.tp)
      await link.start()
      await board.checkIn(code(victim))
      const reply = helper(`cancel ${victim}`)
      await board.checkIn(code(a))
      await board.checkIn(code(b))
      await link.stop()
      await board.waitForEmptyOutbox()
      const items = await listed(board.page)
      r.check('the USSD cancel went through', true, /cancelled/i.test(reply))
      r.check('the conflict is listed under "Couldn’t apply"', 1, items.filter((t) => t.includes(code(victim))).length)
      r.check('nothing else is listed', 1, items.length)
      r.check('the ticket stays cancelled', 'cancelled', await statusOf(code(victim)))
      r.check('the other check-ins went through', 'arrived,arrived', [await statusOf(code(a)), await statusOf(code(b))].join(','))
    },
  },
  {
    id: 'S2',
    title: 'two boards: the front desk offline, a consulting room online, both act on one patient',
    body: async (r) => {
      const [x] = pick(r, 1)
      const deskCtx = await r.context()
      const desk = await r.board(deskCtx)
      const room = await r.board(await r.context(), false)
      await desk.checkIn(code(x))
      r.check('the front desk calls the patient', code(x), await desk.callNext())
      await room.goto() // the room's board loads the patient at the desk
      await deskCtx.setOffline(true)
      await desk.markDone(code(x)) // offline: saved on the laptop
      await room.markMissed(code(x)) // online: reaches the cloud first
      await deskCtx.setOffline(false)
      await desk.waitForEmptyOutbox()
      const items = await listed(desk.page)
      r.check('one wins: the online board’s action stands', 'no_show', await statusOf(code(x)))
      r.check('the front desk lists its action as a conflict', 1, items.filter((t) => t.includes(code(x))).length)
      r.check('the online board lists nothing', 0, (await listed(room.page)).length)
    },
  },
  {
    id: 'X2',
    title: 'A2 test: a consulting room calls the next patient while the front desk is offline and does the same',
    body: async (r) => {
      // Not in the plan's list: added after round 2 so ablation A2 ("call next" replayed instead of "call this
      // ticket") has a case where the cloud's next patient differs from the board's (#13, round 3).
      // Checks are the full design's expectation; an A2 build is expected to fail them.
      const ps = pick(r, 3).sort((a, b) => a - b).map(code)
      const deskCtx = await r.context()
      const desk = await r.board(deskCtx)
      const room = await r.board(await r.context(), false)
      for (const p of ps) await desk.checkIn(p)
      await room.goto()
      await deskCtx.setOffline(true)
      const roomCalled = await room.callNext()
      const deskCalled = await desk.callNext() // the desk's copy doesn't know the room called first
      await deskCtx.setOffline(false)
      await desk.waitForEmptyOutbox()
      await desk.goto()
      const items = await listed(desk.page)
      r.check('both boards called the same patient on screen', true, roomCalled === deskCalled && roomCalled === ps[0])
      // "Call this ticket" on a patient already called is a repeat the API accepts with no change, so nothing is
      // listed and nothing else moves. "Call next" (A2) calls whoever is next in the cloud instead.
      r.check('the called patient is still the one at the desk', 'called', await statusOf(ps[0]))
      r.check('no other patient was called by the desk’s replay', 'arrived,arrived', [await statusOf(ps[1]), await statusOf(ps[2])].join(','))
      r.check('nothing listed', 0, items.length)
    },
  },
  ...(
    [
      ['S3a', 30_000, 'board clock 30 s fast', ['arrived', 'arrived'], 0],
      ['S3b', 120_000, 'board clock 2 min fast', ['waiting', 'waiting'], 2],
      ['S3c', -300_000, 'board clock 5 min slow', ['arrived', 'waiting'], 1],
    ] as const
  ).map(
    ([id, skewMs, title, want, refusals]): Scenario => ({
      id,
      title: `${title}: a check-in of a ticket issued 15 min ago or more and one issued just now`,
      body: async (r) => {
        // B-011..B-060 were issued 15 to 23 min before the run; pick() can reach tickets under 5 min old,
        // which a board 5 min slow stamps before issue (S3c run 9 of the first batch).
        const old = 10 + Math.floor(r.random() * 50)
        const fresh = /Ticket (B-\d{3})/.exec(helper(`join ${Math.floor(r.random() * 1000)}`))?.[1] ?? 'none'
        const ctx = await r.context()
        await ctx.clock.install({ time: Date.now() + skewMs }) // the laptop's clock, set wrong
        const board = await r.board(ctx)
        const link = cut(r.tp)
        await link.start()
        await board.checkIn(code(old))
        await board.checkIn(fresh)
        await link.stop()
        await board.waitForEmptyOutbox()
        const items = await listed(board.page)
        r.check('old ticket: final state', want[0], await statusOf(code(old)))
        r.check('just-issued ticket: final state', want[1], await statusOf(fresh))
        r.check('refusals listed', refusals, items.length)
        if (refusals) r.check('each refusal says why', true, items.every((t) => /future|before the ticket was issued/.test(t)))
      },
    }),
  ),
  {
    id: 'S4',
    title: 'outage across midnight (board clock moved past 00:00 Accra time)',
    body: async (r) => {
      const xs = pick(r, 3)
      const today = new Date().toISOString().slice(0, 10)
      const tomorrow = new Date(Date.parse(today) + 86_400_000).toISOString().slice(0, 10)
      const ctx = await r.context()
      await ctx.clock.install({ time: new Date(`${today}T23:59:20Z`) })
      const board = await r.board(ctx)
      const link = cut(r.tp)
      await link.start()
      for (const x of xs) await board.checkIn(code(x))
      await ctx.clock.setSystemTime(new Date(`${tomorrow}T00:00:30Z`)) // midnight passes during the outage
      await link.stop()
      await board.waitForEmptyOutbox()
      await sleep(20_000) // one more refresh: a second listing would show up now
      const items = await listed(board.page)
      const fromYesterday = items.filter((t) => t.includes('From yesterday'))
      r.check('yesterday’s actions listed as "from yesterday"', 3, fromYesterday.length)
      r.check('each listed once', 3, new Set(xs.map((x) => fromYesterday.filter((t) => t.includes(code(x))).length === 1)).has(false) ? -1 : 3)
      r.check('not sent: the tickets are still waiting', 'waiting,waiting,waiting', (await Promise.all(xs.map((x) => statusOf(code(x))))).join(','))
      r.check('no staff action reached the API', 0, (await events()).filter((e) => e.actor === 'staff').length)
    },
  },
  {
    id: 'S5',
    title: 'page reloaded during the outage',
    body: async (r) => {
      const xs = pick(r, 6)
      const board = await r.board(await r.context())
      const link = cut(r.tp)
      await link.start()
      for (const x of xs.slice(0, 3)) await board.checkIn(code(x))
      await board.reload()
      r.check('after the reload the outbox still holds the 3 taps', 3, await board.outboxSize())
      const canCheckIn = await board.codesWith('Check in')
      r.check('the local copy survived: the 3 show as checked in', 0, xs.slice(0, 3).filter((x) => canCheckIn.includes(code(x))).length)
      r.check('the queue is on screen', true, canCheckIn.length > 100)
      for (const x of xs.slice(3)) await board.checkIn(code(x))
      await link.stop()
      await board.waitForEmptyOutbox()
      const arrived = (await events()).filter((e) => e.type === 'arrived' && e.actor === 'staff')
      const ids = new Map((await tickets()).map((t) => [t.code, t.id]))
      r.check('all 6 check-ins reached the API exactly once', '1,1,1,1,1,1', xs.map((x) => arrived.filter((e) => e.ticketId === ids.get(code(x))).length).join(','))
    },
  },
  {
    id: 'S6',
    title: 'two tabs open on the front-desk laptop',
    body: async (r) => {
      const xs = pick(r, 5)
      const ctx = await r.context()
      const sends: { key: string | null; status: number; page: string }[] = []
      let pageA: Page | null = null
      ctx.on('requestfinished', async (req) => {
        if (req.method() !== 'POST' || !req.url().includes('/api/tickets/')) return
        let from = '?'
        try {
          from = req.frame().page() === pageA ? 'A' : 'B'
        } catch {
          // a request from a worker has no page
        }
        sends.push({ key: req.headers()['idempotency-key'] ?? null, status: (await req.response())?.status() ?? 0, page: from })
      })
      const tabA = await r.board(ctx)
      pageA = tabA.page
      const link = cut(r.tp)
      await link.start()
      for (const x of xs.slice(0, 3)) await tabA.checkIn(code(x))
      const pageB = await ctx.newPage()
      await TapLog.attach(pageB)
      await pageB.goto('/staff')
      const waiting = pageB.getByRole('heading', { name: 'The board is open in another tab' })
      r.check('the second tab waits while the first holds the board', true, await waiting.isVisible({ timeout: 10_000 }).catch(() => false))
      await tabA.collect()
      await tabA.page.close() // the nurse closes the first tab, taps still queued
      const tabB = new Board(pageB, r.log)
      await tabB.ready()
      r.boards.push(tabB)
      r.check('the second tab takes over with the 3 queued taps', 3, await tabB.outboxSize())
      for (const x of xs.slice(3)) await tabB.checkIn(code(x))
      await link.stop()
      await tabB.waitForEmptyOutbox()
      const ok = sends.filter((s) => s.status < 300)
      r.check('each tap accepted once', 5, new Set(ok.map((s) => s.key)).size === ok.length ? ok.length : -1)
      r.check('the first tab sent nothing (offline, then closed)', 0, ok.filter((s) => s.page === 'A').length)
      const arrived = (await events()).filter((e) => e.type === 'arrived' && e.actor === 'staff')
      r.check('5 check-ins in the cloud', 5, arrived.length)
    },
  },
  {
    id: 'S7',
    title: 'offline walk-ins B-901 onwards while the cloud is close to its 900 ceiling',
    body: async (r) => {
      helper('set-counter 895')
      const board = await r.board(await r.context())
      const link = cut(r.tp)
      await link.start()
      // Offline numbers are given only once the board knows it is offline (its next refresh, within 15 s).
      await expect(board.page.locator('.sync-bar--offline')).toBeVisible({ timeout: 30_000 })
      for (let i = 0; i < 3; i++) await board.walkIn()
      const replies = Array.from({ length: 7 }, (_, i) => helper(`join ${100 + i}`))
      await link.stop()
      await board.waitForEmptyOutbox()
      const cloudCodes = replies.map((t) => /Ticket B-(\d{3})/.exec(t)?.[1]).filter(Boolean).map(Number)
      const all = await tickets()
      const desk = all.filter((t) => t.channel === 'desk').map((t) => t.code).sort()
      r.check('the cloud stops at 900', true, cloudCodes.every((n) => n <= 900))
      r.check('cloud tickets issued (of 7 joins)', 5, cloudCodes.length)
      r.check('the 3 offline walk-ins kept B-901 to B-903', 'B-901,B-902,B-903', desk.join(','))
      r.check('no code clash: each code on one ticket', all.length, new Set(all.map((t) => t.code)).size)
      r.check('nothing listed', 0, (await listed(board.page)).length)
      await writeFile(join(r.dir, 'cloud-joins.txt'), replies.map((t) => t.replace(/\+?\d{9,}/g, '…')).join('\n') + '\n')
    },
  },
  {
    id: 'S8',
    title: 'front-desk laptop closed with actions still queued',
    minutes: 10,
    body: async (r) => {
      const worker = spawn(`${process.env.TWEN_HELPER_CMD} dry-worker ${join(r.dir, 'dry-worker.csv')}`, { shell: true, stdio: 'inherit' })
      try {
        const xs = pick(r, 6)
        const ctx = await r.context()
        const polls: { at: number; pending: string | null; ok: boolean }[] = []
        ctx.on('requestfinished', async (req) => {
          const u = new URL(req.url())
          if (u.pathname.endsWith('/events')) polls.push({ at: Date.now(), pending: u.searchParams.get('pending'), ok: ((await req.response())?.status() ?? 0) === 200 })
        })
        const board = await r.board(ctx)
        await board.checkIn(code(xs[0]))
        await board.checkIn(code(xs[1]))
        await board.callNext()
        await board.markDone((await board.codesWith('Mark done'))[0])
        await sleep(16_000) // a poll that reports pending=0
        const link = cut(r.tp)
        await link.start()
        const cutAt = Date.now()
        for (const x of xs.slice(2)) await board.checkIn(code(x))
        await board.collect()
        await board.page.close() // the laptop is closed with 4 taps queued
        await sleep(150_000)
        await link.stop()
        const reopenAt = Date.now()
        const again = new Board(await ctx.newPage(), r.log)
        await TapLog.attach(again.page)
        await again.goto()
        r.boards.push(again)
        await again.waitForEmptyOutbox()
        await sleep(20_000)
        const ev = await events()
        const held = ev.filter((e) => e.type === 'texts_held')
        const resumed = ev.filter((e) => e.type === 'texts_resumed')
        const lastSeen = Math.max(...polls.filter((p) => p.ok && p.pending !== null && p.at < cutAt).map((p) => p.at))
        const heldAfter = held.length ? (Date.parse(held[0].at) - lastSeen) / 1000 : NaN
        const firstZero = polls.find((p) => p.ok && p.at > reopenAt && p.pending === '0')?.at ?? NaN
        const resumedGap = resumed.length ? (Date.parse(resumed.at(-1)!.at) - firstZero) / 1000 : NaN
        r.check('texts held once, for going quiet', 'quiet', held.map((e) => e.data.reason).join(','))
        // The harness sees a poll finish a little after the server stamped it, hence 118 s, not 120.
        r.check('held about 2 min after the board went quiet (118–135 s)', true, heldAfter >= 118 && heldAfter <= 135)
        r.check('released by the first poll with pending=0 (within 3 s)', true, Math.abs(resumedGap) <= 3)
        r.check('all queued taps sent after reopening', 0, await again.outboxSize())
        await writeFile(join(r.dir, 'hold.json'), JSON.stringify({ heldAfterS: heldAfter, resumedAfterFirstZeroPollS: resumedGap, polls: polls.map((p) => ({ ...p, at: new Date(p.at).toISOString() })) }, null, 2))
      } finally {
        worker.kill('SIGTERM')
        await sleep(500)
      }
      // The dry worker's log: no message would go out while texts were held, and none was ever sent.
      const rows = (await import('node:fs')).readFileSync(join(r.dir, 'dry-worker.csv'), 'utf8').trim().split(/\r?\n/).slice(1).map((l) => l.split(','))
      r.check('no text due while held (dry worker)', 0, rows.filter((c) => c[1] === '1' && c[3] !== '0').length)
      r.check('no text sent (SMS off)', 0, rows.filter((c) => c[4] !== '0').length)
      r.check('texts were queued to test the hold', true, rows.some((c) => Number(c[2]) > 0))
    },
  },
]

for (const s of SCENARIOS.filter((x) => !only || only.includes(x.id))) {
  test.describe(`${s.id}: ${s.title}`, () => {
    for (let run = 1; run <= runs; run++) {
      test(`run ${run}`, async ({ browser }) => {
        test.skip(missing.length > 0, missing.join('; '))
        test.setTimeout((s.minutes ?? 5) * 60_000)
        const r = await Run.start(s.id, run, browser)
        try {
          await s.body(r)
        } finally {
          await r.finish({ scenario: s.id, title: s.title })
        }
      })
    }
  })
}
