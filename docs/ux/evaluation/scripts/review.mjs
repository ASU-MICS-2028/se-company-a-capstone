// Expert review evidence for #30: screenshots, axe-core and target sizes on the mock API (no backend).
// Run: start the frontend on the mock (`cd frontend && npm run dev -- --port 5198 --strictPort`), then, in a folder
// with `npm i playwright-core axe-core` and this file: `node review.mjs <folder for the PNGs>`.
// It writes axe-raw.json next to that folder.
import { chromium } from 'playwright-core'
import fs from 'node:fs'

const BASE = 'http://localhost:5198'
const OUT = process.argv[2]
const AXE = fs.readFileSync(new URL('./node_modules/axe-core/axe.min.js', import.meta.url), 'utf8')
const id = (n) => `00000000-0000-4000-8000-${String(n).padStart(12, '0')}`
const axeResults = {}
const notes = {}

const GH = { timezoneId: 'Africa/Accra', locale: 'en-GB' }
const b = await chromium.launch()

async function shot(page, name, full = true) {
  await page.waitForTimeout(400)
  await page.screenshot({ path: `${OUT}/${name}.png`, fullPage: full })
}
async function axe(page, name) {
  await page.addScriptTag({ content: AXE })
  const r = await page.evaluate(async () => {
    const res = await window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] } })
    return {
      violations: res.violations.map((v) => ({ id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.length, targets: v.nodes.slice(0, 4).map((n) => n.target.join(' ')), summary: v.nodes[0]?.failureSummary })),
      passes: res.passes.length,
      incomplete: res.incomplete.map((v) => ({ id: v.id, nodes: v.nodes.length })),
    }
  })
  axeResults[name] = r
}
// Interactive elements smaller than 44 x 44 CSS px (the #143 house rule) and 24 x 24 (WCAG 2.5.8 / ACC09).
async function targets(page, name) {
  notes[name] = await page.evaluate(() => {
    const els = [...document.querySelectorAll('button, a[href], input, select, [role=switch]')].filter((e) => e.offsetParent !== null)
    const small = els.map((e) => {
      const r = e.getBoundingClientRect()
      const label = (e.getAttribute('aria-label') || e.textContent || e.getAttribute('type') || e.tagName).trim().slice(0, 40)
      return { label, tag: e.tagName.toLowerCase(), type: e.getAttribute('type'), w: Math.round(r.width), h: Math.round(r.height) }
    })
    return {
      under44: small.filter((s) => s.w < 44 || s.h < 44),
      under24: small.filter((s) => s.w < 24 || s.h < 24),
      scrollX: document.documentElement.scrollWidth > document.documentElement.clientWidth,
    }
  })
}

// ---------- Patient web, 390 px phone ----------
const phone = await b.newContext({ viewport: { width: 390, height: 844 }, ...GH })
const p = await phone.newPage()
await p.goto(`${BASE}/join`)
await p.waitForSelector('h1')
await shot(p, 'web-01-join')
await axe(p, 'web join (empty)')
await targets(p, 'web join (empty)')
await p.click('button[type=submit]')
await shot(p, 'web-02-join-errors')
await axe(p, 'web join (errors)')
await p.fill('input[type=tel]', '024 400 0111')
await p.check('input[value="30_60"]')
await p.check('input[type=checkbox]')
await p.click('button[type=submit]')
await p.waitForURL(/\/ticket\//)
await p.waitForSelector('.ticket-code')
await shot(p, 'web-03-ticket-new')
await axe(p, 'web ticket (new, waiting)')
for (const [n, name] of [[12, 'waiting'], [9, 'notified-leave-now'], [5, 'called-your-turn'], [2, 'seen'], [1, 'not-found']]) {
  await p.goto(`${BASE}/ticket/${id(n)}`)
  await p.waitForSelector('h1, .ticket-code')
  await shot(p, `web-04-ticket-${name}`)
  await axe(p, `web ticket (${name})`)
  await targets(p, `web ticket (${name})`)
}
// The same join page at 320 px and at 200% zoom (390 px screen shown at half size)
const narrow = await b.newContext({ viewport: { width: 320, height: 700 }, ...GH })
const n1 = await narrow.newPage()
await n1.goto(`${BASE}/ticket/${id(9)}`)
await n1.waitForSelector('.ticket-code')
await targets(n1, 'web ticket at 320 px')
await shot(n1, 'web-05-ticket-320px')
const zoom = await b.newContext({ viewport: { width: 195, height: 422 }, deviceScaleFactor: 2, ...GH })
const z = await zoom.newPage()
await z.goto(`${BASE}/join`)
await z.waitForSelector('h1')
await targets(z, 'web join at 200% zoom')
await shot(z, 'web-06-join-200pc-zoom')
await narrow.close(); await zoom.close()

// ---------- Staff board, 1440 px desk ----------
const desk = await b.newContext({ viewport: { width: 1440, height: 900 }, ...GH })
const s = await desk.newPage()
await s.goto(`${BASE}/staff/sign-in`)
await s.waitForSelector('h1')
await shot(s, 'staff-01-sign-in', false)
await axe(s, 'staff sign-in')
await targets(s, 'staff sign-in')
await s.fill('input[name=username]', 'nurse')
await s.fill('input[name=password]', 'wrong')
await s.click('button[type=submit]')
await s.waitForSelector('[role=alert]')
await shot(s, 'staff-02-sign-in-wrong-password', false)
await s.fill('input[name=password]', 'nurse')
await s.click('button[type=submit]')
await s.waitForSelector('table')
await shot(s, 'staff-03-board')
await axe(s, 'staff board')
await targets(s, 'staff board')

// Today's service: set the prescriber away with a note
await s.click('button[aria-label="Change today’s service"]')
await s.waitForSelector('[role=dialog]')
await s.uncheck('[role=dialog] input[role=switch]')
await s.fill('[role=dialog] input[type=text]', 'Nurses are in. Doctor back Monday.')
await shot(s, 'staff-04-todays-service-away', false)
await axe(s, "staff today's service dialog")
await targets(s, "staff today's service dialog")
await s.click('[role=dialog] button[type=submit]')
await s.waitForSelector('.service-pill--away')

// Check in B-011, then call next
await s.click('button[aria-label="Check in B-011"]')
await s.waitForTimeout(600)
await s.click('text=Call next patient')
await s.waitForTimeout(600)
await shot(s, 'staff-05-after-check-in-and-call', false)

// Move up dialog
await s.click('button[aria-label="Move up B-013"]')
await s.waitForSelector('[role=dialog]')
await shot(s, 'staff-06-move-up', false)
await axe(s, 'staff move-up dialog')
await s.keyboard.press('Escape')

// Mark missed asks first
await s.click('button[aria-label="Mark missed B-004"]')
await s.waitForTimeout(300)
await shot(s, 'staff-07-mark-missed-confirm', false)
await s.click('text=Keep')

// Walk-in, online
await s.click('text=New walk-in')
await s.waitForSelector('[role=dialog]')
await shot(s, 'staff-08-walk-in-online', false)
await axe(s, 'staff walk-in dialog')
await targets(s, 'staff walk-in dialog')
await s.keyboard.press('Escape')

// Offline: not the front desk first, then the front desk
await desk.setOffline(true)
await s.evaluate(() => window.dispatchEvent(new Event('online'))) // makes the board refresh now; the refresh fails, so it goes offline
await s.waitForSelector('.sync-bar--offline', { timeout: 20000 })
await s.click('text=New walk-in')
await s.waitForTimeout(400)
await shot(s, 'staff-09-offline-walk-in-not-front-desk', false)
await s.check('text=This is the front desk')
await s.click('text=New walk-in')
await s.waitForSelector('[role=dialog]')
await s.fill('[role=dialog] input[type=tel]', '024 400 0222')
await shot(s, 'staff-10-offline-walk-in-dialog', false)
await s.click('[role=dialog] button[type=submit]')
await s.waitForTimeout(600)
await s.click('button[aria-label="Check in B-012"]')
await s.waitForTimeout(600)
await shot(s, 'staff-11-offline-board')
await axe(s, 'staff board (offline)')

// Reconnect
await desk.setOffline(false)
await s.evaluate(() => window.dispatchEvent(new Event('online')))
await s.waitForTimeout(2500)
await s.evaluate(() => window.scrollTo(0, 0))
await shot(s, 'staff-12-back-online', false)

// The board open in a second tab
const s2 = await desk.newPage()
await s2.goto(`${BASE}/staff`)
await s2.waitForSelector('h1')
await s2.waitForTimeout(800)
await shot(s2, 'staff-13-other-tab', false)
await axe(s2, 'staff other-tab notice')
await s2.close()

// Patient view of a web ticket the nurse checked in (same page, so the same mock): client-side route change
await s.evaluate((u) => { history.pushState({}, '', u); dispatchEvent(new PopStateEvent('popstate')) }, `/ticket/${id(12)}`)
await s.setViewportSize({ width: 390, height: 844 })
await s.waitForSelector('.ticket-code')
await shot(s, 'web-07-ticket-checked-in')
await axe(s, 'web ticket (checked in)')


// A conflict: a tap saved offline just before midnight and sent after it. The day has closed, so it is refused and listed.
const late = await b.newContext({ viewport: { width: 1440, height: 900 }, ...GH })
const c = await late.newPage()
const day = new Date(); day.setUTCHours(23, 40, 0, 0)
await c.clock.install({ time: day })
await c.goto(`${BASE}/staff/sign-in`)
await c.fill('input[name=username]', 'nurse'); await c.fill('input[name=password]', 'nurse'); await c.click('button[type=submit]')
await c.waitForSelector('table')
await late.setOffline(true)
await c.evaluate(() => window.dispatchEvent(new Event('online')))
await c.waitForSelector('.sync-bar--offline', { timeout: 20000 })
await c.click('button[aria-label="Check in B-013"]')
await c.waitForTimeout(500)
await c.clock.fastForward('30:00')
await late.setOffline(false)
await c.evaluate(() => window.dispatchEvent(new Event('online')))
await c.waitForSelector('.refusals', { timeout: 20000 })
await c.evaluate(() => window.scrollTo(0, 0))
await shot(c, 'staff-14-conflict-listed', false)
await axe(c, 'staff board (conflict listed)')
await targets(c, 'staff board (conflict listed)')
// Keyboard: first Tab on the join page shows the focus ring
await p.goto(`${BASE}/join`); await p.waitForSelector('h1'); await p.keyboard.press('Tab')
await shot(p, 'web-08-join-keyboard-focus', false)

fs.writeFileSync(`${OUT}/../axe-raw.json`, JSON.stringify({ axe: axeResults, targets: notes }, null, 2))
await b.close()
console.log('ok')
