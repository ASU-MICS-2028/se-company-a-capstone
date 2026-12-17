// SIMULATED users (scripted personas, not real participants): each persona in personas.json does its whole visit
// against the local stack from stack.sh, all of them at once. Measures task completion, steps, time, errors, layout
// problems and request latency. It cannot measure what real people find confusing, and it gives no SUS score.
//   experiment/simulated-users/stack.sh start TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR=100000 TWEN_WEB_READS_PER_ADDRESS_PER_MINUTE=100000
//   node experiment/simulated-users/run.mjs            -> results/run/{tasks,requests,layout}.csv
import { createHmac } from 'node:crypto'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { tmpdir } from 'node:os'

const require = createRequire(new URL('../../frontend/e2e/package.json', import.meta.url))
const { chromium } = require('@playwright/test')

const WEB = process.env.SIM_WEB ?? 'http://localhost:4173'
const API = process.env.SIM_API ?? 'http://localhost:8000'
const SECRETS = Object.fromEntries(
  readFileSync(`${process.env.TMPDIR ?? tmpdir()}/twen-sim/secrets`, 'utf8').trim().split('\n').map((l) => l.split('=')),
)
const everyone = JSON.parse(readFileSync(new URL('./personas.json', import.meta.url), 'utf8'))
// SIM_SAMPLE=3 keeps the first 3 patients of each kind (and all staff): a quick check of the script itself.
const sample = Number(process.env.SIM_SAMPLE ?? 0)
// SIM_IDS=P071,P072 runs only those patients (and all staff), e.g. again on another build; SIM_OUT names the folder.
const ids = process.env.SIM_IDS?.split(',')
const personas = everyone.filter((p) => p.kind === 'staff' || (ids ? ids.includes(p.id) : !sample || everyone.filter((q) => q.kind === p.kind).indexOf(p) < sample))
const OUT = new URL(`./results/${process.env.SIM_OUT ?? (sample ? 'smoke' : 'run')}/`, import.meta.url)
const DEADLINE_MS = Number(process.env.SIM_DEADLINE_MS ?? 8 * 60_000)

const T0 = Date.now()
const since = () => ((Date.now() - T0) / 1000).toFixed(2)
// The first line of an error, plus Playwright's reason when a tap was blocked ("... intercepts pointer events").
const why = (e) => {
  const l = String(e?.message ?? e).split('\n')
  const log = l.filter((x) => x.trim().startsWith('-')).slice(-3).map((x) => x.trim())
  return [l[0], l.find((x) => /intercepts|not visible|not stable|outside of the viewport/.test(x))?.trim(), ...log].filter(Boolean).join(' / ').slice(0, 400)
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const tasks = [] // persona, archetype, task, ok, ms, steps, note
const requests = [] // persona, kind, endpoint, status, ms, throttled, t
const layout = [] // persona, page, width, overflowPx, smallTargets
const task = (p, name, ok, ms, steps, note = '') =>
  tasks.push({ persona: p.id, archetype: p.archetype, task: name, ok: ok ? 1 : 0, ms: Math.round(ms), steps, note })

// Throwaway numbers, made here and never written out: +233 20 then 7 digits from the persona's index.
const nationalOf = (p) => `20${String(1_000_000 + Number(p.id.slice(1)) * 7919).slice(-7)}`
function typed(p) {
  const n = nationalOf(p)
  return { e164: `+233${n}`, '233': `233${n}`, local: `0${n}`, 'local-spaced': `0${n.slice(0, 2)} ${n.slice(2, 5)} ${n.slice(5)}` }[p.phoneFormat]
}

// Shared between patients and the front desk: who has come to the desk, and when they were checked in.
const arrivals = []
const checkedInAt = new Map()
const offline = new Set() // staff whose laptop is cut off right now: their failed requests are expected
let patientsLeft = personas.filter((p) => p.kind !== 'staff').length
const patientDone = () => void patientsLeft--
const travelMs = { under_15: 4_000, '15_30': 8_000, '30_60': 12_000, over_60: 16_000 } // scaled down: minutes become seconds

const endpoint = (url) =>
  new URL(url).pathname.replace(/^\/api/, '').replace(/[0-9a-f-]{36}/g, ':id').replace(/\/clinics\/[^/]+/, '/clinics/:c')

function watchRequests(page, p, throttled) {
  page.on('requestfinished', async (req) => {
    if (!req.url().includes('/api/')) return
    const res = await req.response()
    requests.push({ persona: p.id, kind: p.kind, endpoint: `${req.method()} ${endpoint(req.url())}`, status: res?.status() ?? 0,
      ms: Math.round(req.timing().responseEnd), throttled: throttled ? 1 : 0, t: since() })
  })
  page.on('requestfailed', (req) => {
    if (!req.url().includes('/api/')) return
    requests.push({ persona: p.id, kind: p.kind, endpoint: `${req.method()} ${endpoint(req.url())}`, status: offline.has(p.id) ? 'offline' : 0, ms: '',
      throttled: throttled ? 1 : 0, t: since() })
  })
}

async function checkLayout(page, p, name) {
  const r = await page.evaluate(() => {
    const W = document.documentElement.clientWidth
    const small = [...document.querySelectorAll('a,button,input,select,[role=button]')]
      .filter((e) => {
        const box = (e.type === 'radio' || e.type === 'checkbox') && e.closest('label') ? e.closest('label') : e
        const r = box.getBoundingClientRect()
        return r.width > 0 && r.height > 0 && (r.width < 24 || r.height < 24) // WCAG 2.2 AA target size
      })
      .map((e) => (e.getAttribute('aria-label') || e.textContent || e.name || e.type).trim().slice(0, 30))
    return { over: Math.max(0, document.documentElement.scrollWidth - W), small }
  })
  layout.push({ persona: p.id, page: name, width: page.viewportSize().width, overflowPx: r.over, smallTargets: r.small.join(' | ') })
}

// --- Web patients ----------------------------------------------------------------------------------------
async function webPatient(browser, p) {
  const [w, h] = p.viewport
  const context = await browser.newContext({ viewport: { width: Math.round(w / p.zoom), height: Math.round(h / p.zoom) }, isMobile: true, hasTouch: true })
  const page = await context.newPage()
  watchRequests(page, p, p.slowNetwork)
  if (p.slowNetwork) {
    const cdp = await context.newCDPSession(page)
    await cdp.send('Network.enable')
    // 400 ms round trip and 400 kbit/s each way: a weak mobile signal (our MTN probe's median was 189 ms).
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 400, downloadThroughput: 50_000, uploadThroughput: 50_000 })
  }
  try {
    let t = Date.now()
    await page.goto(`${WEB}/join`)
    await page.getByRole('heading', { name: 'Join today’s queue' }).waitFor({ timeout: 60_000 })
    task(p, 'open the join page', true, Date.now() - t, 1)
    await checkLayout(page, p, 'join')
    await sleep(p.thinkMs)

    t = Date.now()
    let steps = 0
    const phone = page.getByLabel('Your phone number')
    const band = page.getByRole('radio', { name: { under_15: 'Under 15 min', '15_30': '15 to 30 min', '30_60': '30 to 60 min', over_60: 'Over 1 hour' }[p.band] })
    const consent = page.getByRole('checkbox')
    const submit = page.getByRole('button', { name: 'Get my ticket' })
    const errorsShown = []
    const expectError = async (what) => {
      const shown = await page.locator('[aria-invalid="true"]').first().waitFor({ timeout: 5_000 }).then(() => true, () => false)
      errorsShown.push(`${what}:${shown ? 'shown' : 'NOT shown'}`)
    }
    if (p.keyboardOnly) {
      // Tab from the top of the page to the phone box, as someone with no mouse or touch would.
      let tabs = 0
      while (tabs < 20 && !(await phone.evaluate((e) => e === document.activeElement))) { await page.keyboard.press('Tab'); tabs++ }
      steps += tabs
      if (p.typo) { await page.keyboard.type('024400'); await page.keyboard.press('Enter'); steps += 2; await expectError('short number'); await phone.focus(); await page.keyboard.press('ControlOrMeta+a'); steps += 2 }
      await page.keyboard.type(typed(p)); steps++
      await page.keyboard.press('Tab'); steps++ // the first band
      const idx = ['under_15', '15_30', '30_60', 'over_60'].indexOf(p.band)
      await page.keyboard.press('Space'); steps++
      for (let i = 0; i < idx; i++) { await page.keyboard.press('ArrowDown'); steps++ }
      await page.keyboard.press('Tab'); steps++ // consent
      if (!p.skipsConsent) { await page.keyboard.press('Space'); steps++ }
      await page.keyboard.press('Tab'); steps++ // the button
      await page.keyboard.press('Enter'); steps++
      if (p.skipsConsent) { await expectError('no consent'); await consent.focus(); await page.keyboard.press('Space'); await submit.focus(); await page.keyboard.press('Enter'); steps += 4 }
      task(p, 'reach the phone box by keyboard', tabs < 20, 0, tabs, `${tabs} tab presses`)
    } else {
      if (p.typo) { await phone.fill('024400'); await submit.click(); steps += 2; await expectError('short number') }
      await phone.fill(typed(p)); steps++
      await sleep(p.thinkMs / 2)
      await band.check(); steps++
      if (!p.skipsConsent) { await consent.check(); steps++ }
      await submit.click(); steps++
      if (p.skipsConsent) { await expectError('no consent'); await consent.check(); await submit.click(); steps += 2 }
    }
    await page.waitForURL(/\/ticket\//, { timeout: 60_000 })
    const code = (await page.locator('h1.ticket-code').textContent({ timeout: 60_000 })).trim()
    task(p, 'join on the web', true, Date.now() - t, steps, [p.keyboardOnly ? 'keyboard only' : '', ...errorsShown].filter(Boolean).join('; '))
    await checkLayout(page, p, 'ticket')
    const placeShown = await page.getByText(/in line today/).isVisible()
    task(p, 'see place in line', placeShown, 0, 0)

    if (p.arrives) {
      await sleep(travelMs[p.band] + p.thinkMs)
      arrivals.push({ p, code, at: Date.now() })
      // How long until the open ticket page says "Checked in" (it refreshes every 30 s).
      const until = Date.now() + 120_000
      while (!checkedInAt.has(code) && Date.now() < until) await sleep(250)
      if (checkedInAt.has(code)) {
        // Past "Leave home": Booked and Leave home are done, whether the page now says checked in, at the desk or seen.
        const seen = await page.waitForFunction(() => document.querySelectorAll('.progress__step--done').length >= 2, null,
          { timeout: 90_000 }).then(() => true, () => false)
        task(p, 'ticket page shows the check-in', seen, Date.now() - checkedInAt.get(code), 0)
      } else task(p, 'checked in at the desk', false, 0, 0, 'front desk never checked this code in')
    }
  } catch (e) {
    task(p, 'web journey', false, 0, 0, why(e))
  } finally {
    await context.close()
    patientDone()
  }
}

// --- Button-phone patients on USSD (signed as the class's shared gateway signs) ----------------------------
async function ussd(p, session, path) {
  const body = JSON.stringify({ session_id: session, phone: `+233${nationalOf(p)}`, path, simulated: false })
  const ts = String(Math.floor(Date.now() / 1000))
  const sig = createHmac('sha256', SECRETS.USSD).update(`${ts}.${body}`).digest('hex')
  const t = performance.now()
  const res = await fetch(`${API}/ussd/shared`, { method: 'POST', body, headers: { 'content-type': 'application/json', 'X-USSD-Timestamp': ts, 'X-USSD-Signature': sig } })
  const out = res.ok ? await res.json() : { message: '', end: true }
  requests.push({ persona: p.id, kind: 'ussd', endpoint: `USSD step ${path.length}`, status: res.status, ms: Math.round(performance.now() - t), throttled: 0, t: since() })
  return out
}

async function ussdPatient(p) {
  try {
    let t = Date.now()
    const session = `sim-${p.id}-${T0}`
    const path = []
    let steps = 0
    let screen = await ussd(p, session, path); steps++
    const notes = []
    if (p.wrongKey) {
      await sleep(p.thinkMs); path.push('9'); screen = await ussd(p, session, [...path]); steps++
      notes.push(screen.message.startsWith('Please reply 1 or 2.') ? 'wrong key: told what to press' : 'wrong key: NOT told')
    }
    await sleep(p.thinkMs); path.push('1'); screen = await ussd(p, session, [...path]); steps++
    await sleep(p.thinkMs); path.push(String(['under_15', '15_30', '30_60', 'over_60'].indexOf(p.band) + 1))
    screen = await ussd(p, session, [...path]); steps++
    const code = screen.message.match(/[A-Z]-\d{3}/)?.[0]
    const fits = screen.message.length + 4 <= 160
    task(p, 'join by USSD', !!code && screen.end, Date.now() - t, steps, [...notes, fits ? '' : 'screen over 160 characters'].filter(Boolean).join('; '))
    if (!code) return

    if (p.checksTicket || p.cancels) {
      await sleep(p.thinkMs)
      t = Date.now()
      const s2 = `sim-${p.id}-check-${T0}`
      const check = await ussd(p, s2, ['2'])
      task(p, 'check ticket by USSD', check.message.includes(code), Date.now() - t, 2)
      if (p.cancels) {
        await sleep(p.thinkMs)
        const done = await ussd(p, s2, ['2', '1'])
        task(p, 'cancel by USSD', /is cancelled/.test(done.message), Date.now() - t, 3, done.message.slice(0, 60))
        return
      }
    }
    if (p.arrives) {
      await sleep(travelMs[p.band] + p.thinkMs)
      arrivals.push({ p, code, at: Date.now() })
    }
  } catch (e) {
    task(p, 'USSD journey', false, 0, 0, why(e))
  } finally {
    patientDone()
  }
}

// --- Staff on the board -------------------------------------------------------------------------------------
async function signIn(browser, p) {
  const context = await browser.newContext({ viewport: { width: p.viewport[0], height: p.viewport[1] } })
  const page = await context.newPage()
  watchRequests(page, p, false)
  const t = Date.now()
  await page.goto(`${WEB}/staff/sign-in`)
  await page.getByLabel('Account').fill(p.role)
  await page.getByLabel('Password').fill(SECRETS[p.role.toUpperCase()])
  await page.getByRole('button', { name: 'Sign in' }).click()
  await page.getByRole('heading', { name: 'Today’s queue' }).waitFor({ timeout: 30_000 })
  task(p, 'sign in to the board', true, Date.now() - t, 3)
  await checkLayout(page, p, 'board')
  return { context, page }
}

// Ready for the next tap: no row or call button is held while a send is in flight. Records has no call button.
const idle = (page) => page.waitForFunction(() =>
  !document.querySelector('.queue button[aria-disabled="true"], .call button[aria-disabled="true"]'), null, { timeout: 60_000 })
const running = () => Date.now() - T0 < DEADLINE_MS

async function frontDesk(browser, p, deskPatients) {
  const { page } = await signIn(browser, p)
  await page.getByLabel('This is the front desk').setChecked(true)
  let walkIns = [...deskPatients]
  while (running() && (patientsLeft > 0 || arrivals.length)) {
    // A walk-in with no phone now and then (F13).
    if (walkIns.length && Math.random() < 0.3) {
      const w = walkIns.shift()
      const t = Date.now()
      try {
        await page.getByRole('button', { name: 'New walk-in', exact: true }).click()
        const dialog = page.getByRole('dialog', { name: 'New walk-in' })
        await dialog.getByRole('button', { name: 'Issue ticket' }).click()
        await dialog.waitFor({ state: 'hidden', timeout: 30_000 })
        await idle(page)
        task(w, 'get a paper code at the desk', true, Date.now() - t, 2)
      } catch (e) { task(w, 'get a paper code at the desk', false, Date.now() - t, 2, why(e)) }
      patientDone()
      continue
    }
    const a = arrivals.shift()
    if (!a) { await sleep(500); continue }
    const t = Date.now()
    const button = page.getByRole('button', { name: `Check in ${a.code}`, exact: true })
    // The board refreshes every 15 s: how long until a new arrival's row is there to tap.
    const there = await button.waitFor({ timeout: 40_000 }).then(() => true, () => false)
    if (!there) { task(a.p, 'checked in at the desk', false, Date.now() - t, 0, `no "Check in ${a.code}" on the board after 40 s`); continue }
    const waited = Date.now() - t
    try { await button.click(); await idle(page) } catch (e) { task(a.p, 'checked in at the desk', false, Date.now() - t, 1, why(e)); continue }
    checkedInAt.set(a.code, Date.now())
    task(p, 'check a patient in', true, Date.now() - t, 1, `row appeared after ${(waited / 1000).toFixed(1)} s`)
    task(a.p, 'checked in at the desk', true, Date.now() - a.at, 0)
  }
  for (const w of walkIns) { task(w, 'get a paper code at the desk', false, 0, 0, 'run ended first'); patientDone() }
}

async function nurse(browser, p) {
  const { context, page } = await signIn(browser, p)
  let offlineDone = !p.goesOffline
  let emptyCalls = 0 // stop after the last patients have left and two calls in a row found nobody
  while (running() && (patientsLeft > 0 || arrivals.length || emptyCalls < 2)) {
    if (!offlineDone && Date.now() - T0 > 60_000) {
      offlineDone = true
      await offlineSpell(context, page, p).catch(async (e) => {
        task(p, 'send offline taps after reconnecting', false, 0, 0, why(e))
        await context.setOffline(false)
        offline.delete(p.id)
      })
      continue
    }
    try {
      await serveOne(page, p).then((served) => { emptyCalls = served ? 0 : emptyCalls + (patientsLeft === 0 && !arrivals.length ? 1 : 0) })
    } catch (e) {
      // What the board showed instead: its headings, alerts and the status line.
      const shown = await page.locator('h1, h2, [role=alert], [role=status]').allInnerTexts().catch(() => [])
      const call = await page.getByRole('button', { name: 'Call next patient' }).evaluateAll((b) => b.map((x) => `aria-disabled=${x.getAttribute('aria-disabled')}`)).catch(() => [])
      shown.unshift(`t=${since()} s`, `call button: ${call.join(',') || 'missing'}`)
      task(p, 'call the next patient', false, 0, 1, `${why(e)} / board showed: ${shown.map((x) => x.trim()).filter(Boolean).join(' | ').slice(0, 200)}`)
      await sleep(3000)
    }
  }
}

async function offlineSpell(context, page, p) {
    const t = Date.now()
    await context.setOffline(true)
    offline.add(p.id)
    const bar = await page.getByText(/Offline since/).waitFor({ timeout: 30_000 }).then(() => true, () => false)
    task(p, 'see that the board is offline', bar, Date.now() - t, 0)
    let taps = 0
    for (let i = 0; i < 4; i++) {
      const mine = await callAndRead(page); taps++
      if (mine) { await page.getByRole('button', { name: `Mark done ${mine}`, exact: true }).click({ timeout: 15_000 }); taps++ }
      await sleep(1500)
    }
    await sleep(20_000)
    const back = Date.now()
    await context.setOffline(false)
    offline.delete(p.id)
    const empty = await page.waitForFunction(() => new Promise((resolve) => {
      const req = indexedDB.open('twen-staff-board')
      req.onsuccess = () => {
        const g = req.result.transaction('board', 'readonly').objectStore('board').get('outbox')
        g.onsuccess = () => { req.result.close(); resolve(Array.isArray(g.result) && g.result.length === 0) }
        g.onerror = () => resolve(false)
      }
      req.onerror = () => resolve(false)
    }), null, { timeout: 120_000, polling: 250 }).then(() => true, () => false)
    const refused = await page.locator('section.refusals li').count()
    task(p, 'send offline taps after reconnecting', empty, Date.now() - back, taps, `${taps} taps offline; ${refused} listed under "Couldn't apply"`)
}

// Tap "Call next patient" and return the code the status line then names, or null if nobody was called.
async function callAndRead(page) {
  const status = page.locator('p.feedback')
  const before = await status.innerText().catch(() => '')
  await page.getByRole('button', { name: 'Call next patient' }).click()
  for (let i = 0; i < 32; i++) {
    const said = await status.innerText().catch(() => '')
    if (said !== before && said.trim()) return said.match(/^([A-Z]-\d{3}) called to the desk/)?.[1] ?? null
    await sleep(250)
  }
  return null
}

async function serveOne(page, p) {
  // A nurse knows her own patient from the status line ("B-003 called to the desk."), so the script reads it too.
  // Both rooms see every called patient's "Mark done", and both sign in as "nurse": the line is the only sign of whose
  // call it was (an earlier version took the newest "Mark done" and sometimes picked the other room's patient).
  const t = Date.now()
  const mine = await callAndRead(page)
  await idle(page).catch(() => undefined)
  if (!mine) { await sleep(3000); return false }
  task(p, 'call the next patient', true, Date.now() - t, 1)
  await sleep(2000 + Math.random() * 3000) // the consultation, scaled down
  const t2 = Date.now()
  await page.getByRole('button', { name: `Mark done ${mine}`, exact: true }).click({ timeout: 15_000 })
  await idle(page).catch(() => undefined)
  task(p, 'mark a patient done', true, Date.now() - t2, 1)
  return true
}

async function admin(browser, p) {
  const { page } = await signIn(browser, p)
  while (running() && patientsLeft > 0) {
    const t = Date.now()
    await page.reload()
    const ok = await page.getByRole('heading', { name: 'Today’s queue' }).waitFor({ timeout: 30_000 }).then(() => true, () => false)
    task(p, 'reload the board', ok, Date.now() - t, 1)
    await sleep(15_000)
  }
}

// --- Run ------------------------------------------------------------------------------------------------------
const browser = await chromium.launch()
const staff = personas.filter((p) => p.kind === 'staff')
const desk = personas.filter((p) => p.kind === 'desk')
const jobs = [
  frontDesk(browser, staff.find((p) => p.frontDesk), desk),
  ...staff.filter((p) => p.role === 'nurse').map((p) => nurse(browser, p)),
  admin(browser, staff.find((p) => p.role === 'admin')),
  // Everyone starts within the first 20 s, so most of the 96 patients are in the app at the same time.
  ...personas.filter((p) => p.kind === 'web' || p.kind === 'ussd').map(async (p) => {
    await sleep(Math.random() * 20_000)
    return p.kind === 'web' ? webPatient(browser, p) : ussdPatient(p)
  }),
]
const settled = await Promise.allSettled(jobs)
for (const s of settled) if (s.status === 'rejected') console.error('job failed:', String(s.reason).slice(0, 300))
await browser.close()

mkdirSync(OUT, { recursive: true })
const csv = (rows) => {
  const cols = Object.keys(rows[0])
  const q = (v) => (/[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v))
  return [cols.join(','), ...rows.map((r) => cols.map((c) => q(r[c] ?? '')).join(','))].join('\n') + '\n'
}
writeFileSync(new URL('tasks.csv', OUT), csv(tasks))
writeFileSync(new URL('requests.csv', OUT), csv(requests))
writeFileSync(new URL('layout.csv', OUT), csv(layout))
console.log(`done in ${since()} s: ${tasks.length} task rows, ${requests.length} requests, ${layout.length} layout checks`)
