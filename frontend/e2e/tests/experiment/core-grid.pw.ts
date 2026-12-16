// The core grid (experiment plan #92): for each cell, each run:
//   fresh database → healthy link → board through Toxiproxy → a few taps online → fault on →
//   N taps during the outage → fault off → wait for the outbox to empty → save the tap log and timings.
// Then the same seed again with no fault: the reference run for the "silent differences" measure.
// Skips itself, saying what is missing, until the backend, Toxiproxy and the board's HTTP client exist.
import { expect, test } from '@playwright/test'
import { execSync, spawn } from 'node:child_process'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { Board } from '../../lib/board'
import { makeFault } from '../../lib/faults'
import { buildOracleLog, oracleCsv } from '../../lib/oracleLog'
import { rng, RUNS_PER_CELL, seedFor, selectedCells, type Cell } from '../../lib/grid'
import { planTaps, tapPlan } from '../../lib/script'
import { env, healthyLink, missingPieces } from '../../lib/stack'
import { failureStarts, parseTrace } from '../../lib/trace'

const runs = Number(process.env.TWEN_RUNS ?? RUNS_PER_CELL)
const gapMs = Number(process.env.TWEN_GAP_MS ?? 1_000)
// S9, real-time outages: a longer gap between taps during the outage of the fault run only. The warm-up and
// the reference run keep TWEN_GAP_MS, so the reference stays quick (its final queue does not depend on time).
const outageGapMs = Number(process.env.TWEN_OUTAGE_GAP_MS ?? gapMs)
// Share of planned taps that are desk walk-ins (0 in the plan's grid). Walk-ins are what a repeated request
// can duplicate, so the lost-replies-many cells use them to test A1 (#13, round 3).
const walkInShare = Number(process.env.TWEN_WALKIN_SHARE ?? 0)
const outDir = process.env.TWEN_OUT ?? 'runs'
const WARMUP_TAPS = 5

let missing: string[] = []
test.beforeAll(async () => {
  missing = await missingPieces()
})

async function oneRun(cell: Cell, run: number, withFault: boolean, browser: import('@playwright/test').Browser) {
  const id = `${cell.id}/${String(run).padStart(2, '0')}${withFault ? '' : '-ref'}`
  const dir = join(outDir, id)
  await mkdir(dir, { recursive: true })
  execSync(env.freshDbCommand!, { stdio: 'inherit' }) // required: missingPieces() checks it
  const tp = await healthyLink()

  const context = await browser.newContext()
  const apiCalls: string[] = []
  context.on('request', (r) => {
    if (new URL(r.url()).pathname.startsWith('/api/')) apiCalls.push(r.url())
  })
  const board = await Board.open(context)
  test.skip(apiCalls.length === 0, 'the board made no /api call: it was built without VITE_API_BASE_URL, so it is on the mock API (#18)')
  await board.setFrontDesk(true)

  // The whole run's taps are fixed now, from the seeded queue, before the cloud or a fault can change it.
  const plan = planTaps(WARMUP_TAPS + cell.outageActions, rng(seedFor(cell.id, run)), await board.codesWith('Check in'), { walkInShare })
  const warmUp = await tapPlan(board, plan.slice(0, WARMUP_TAPS), { gapMs })

  const trace = process.env.TWEN_TRACE ? parseTrace(await readFile(process.env.TWEN_TRACE, 'utf8')) : undefined
  const seed = seedFor(cell.id, run)
  // measured-burst cells start the replay at a failure run (picked by seed), so the outage is a real one.
  const starts = trace && cell.id.startsWith('measured-burst') ? failureStarts(trace) : []
  const startAt = starts.length ? starts[seed % starts.length] : seed
  const fault = withFault ? makeFault(cell.fault, tp, { trace, speed: Number(process.env.TWEN_TRACE_SPEED ?? 1), startAt }) : null
  // A measured trace keeps playing while the board catches up (H4: "on measured MTN conditions"), and catch-up
  // counts from the later of the last tap and the link coming back. Other faults heal when the taps end.
  const throughCatchUp = withFault && cell.fault === 'measured'
  // The rest of the world keeps moving during the outage: USSD and web joins, cancels (cloud-side script, #92).
  const cloud = process.env.TWEN_CLOUD_CMD
    ? spawn(process.env.TWEN_CLOUD_CMD, { shell: true, stdio: 'inherit', env: { ...process.env, TWEN_SEED: String(seedFor(cell.id, run)) } })
    : null

  // TWEN_DRY_WORKER=1: the SMS worker's queue and hold steps run beside the pass, never its send step (no SMS),
  // so the run shows which "come now" texts would have gone out during the outage (A4, #13 round 3).
  const dryWorker = process.env.TWEN_DRY_WORKER === '1' ? spawn(`${process.env.TWEN_HELPER_CMD} dry-worker ${join(dir, 'dry-worker.csv')}`, { shell: true, stdio: 'inherit' }) : null
  const outageStart = new Date().toISOString()
  await fault?.start()
  const outage = await tapPlan(board, plan.slice(WARMUP_TAPS), { gapMs: withFault ? outageGapMs : gapMs })
  const tapsEnd = Date.now()
  if (!throughCatchUp) await fault?.stop()
  const outageEnd = new Date(tapsEnd).toISOString()
  cloud?.kill('SIGTERM')

  const waitedMs = await board.waitForEmptyOutbox(throughCatchUp ? 60 * 60_000 : 5 * 60_000)
  const linkUpAt = fault?.linkUpAt?.() ?? null
  if (throughCatchUp) await fault?.stop()
  const catchUpMs = throughCatchUp ? tapsEnd + waitedMs - Math.max(tapsEnd, linkUpAt ?? 0) : waitedMs
  dryWorker?.kill('SIGTERM')
  await board.collect()
  // The oracle's input comes from what the harness meant; the board only adds keys and ticket UUIDs.
  const { rows, mismatches } = buildOracleLog(board.intended, board.log.taps)
  await writeFile(join(dir, 'taps.csv'), oracleCsv(rows))
  await board.log.save(join(dir, 'board-outbox.csv')) // what the board itself saved, for checking by hand
  await writeFile(join(dir, 'mismatches.json'), JSON.stringify(mismatches, null, 2))
  const metrics = {
    run: id,
    cell: cell.id,
    fault: withFault ? cell.fault : 'none',
    seed: seedFor(cell.id, run),
    outageStart,
    outageEnd,
    actionsInOutage: outage.done,
    planned: plan.length,
    skipped: warmUp.skipped + outage.skipped,
    intended: board.intended.length,
    logged: board.log.taps.length,
    mismatches: mismatches.length,
    catchUpMs,
    ...(throughCatchUp ? { traceStartRow: startAt % trace!.length, linkUpAt: linkUpAt && new Date(linkUpAt).toISOString(), waitedAfterTapsMs: waitedMs } : {}),
    conflictsShown: await board.page.getByRole('region', { name: 'Couldn’t apply after the outage' }).getByRole('listitem').count(),
  }
  await writeFile(join(dir, 'intended.json'), JSON.stringify(board.intended, null, 2))
  await writeFile(join(dir, 'metrics.json'), JSON.stringify(metrics, null, 2))
  if (env.exportCommand) execSync(env.exportCommand.replaceAll('{run}', id), { stdio: 'inherit' })
  await context.close()

  // A tap the board never saved, or saved on the wrong ticket, action or time, fails the run.
  // Ablation runs are expected to break this (A2, A3): their data is kept and the analysis counts them.
  if (!process.env.TWEN_ABLATION) expect(mismatches, `${id}: the board's outbox disagrees with the taps`).toEqual([])
}

for (const cell of selectedCells()) {
  test.describe(cell.id, () => {
    // TWEN_RUN_FROM adds runs to a cell later (e.g. 6 to 10) without redoing the first ones: seeds follow the run number.
    for (let run = Number(process.env.TWEN_RUN_FROM ?? 1); run <= runs; run++) {
      test(`run ${run}`, async ({ browser }) => {
        test.skip(missing.length > 0, `Not ready: ${missing.join('; ')}`)
        await oneRun(cell, run, true, browser)
        await oneRun(cell, run, false, browser)
      })
    }
  })
}
