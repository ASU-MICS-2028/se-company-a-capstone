// Run from a folder where `npm i @axe-core/playwright` was done (Playwright must be installed).
// Start the frontend first: cd frontend && npx vite --port 5199
// Then: node check.cjs http://localhost:5199 ./out
// Accessibility check of the Twɛn frontend (mock API). Usage: node check.cjs <baseUrl> <outDir>
const { chromium } = require('playwright');
const { AxeBuilder } = require('@axe-core/playwright');
const fs = require('fs');
const base = process.argv[2], out = process.argv[3];
fs.mkdirSync(out, { recursive: true });
const TAGS = ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice'];
const results = [];
async function axe(page, name) {
  const r = await new AxeBuilder({ page }).withTags(TAGS).analyze();
  const v = r.violations.map(x => ({ id: x.id, impact: x.impact, help: x.help, nodes: x.nodes.length, targets: x.nodes.slice(0,3).map(n => n.target.join(' ')) }));
  results.push({ state: name, url: page.url(), passes: r.passes.length, violations: v, incomplete: r.incomplete.map(x => ({ id: x.id, nodes: x.nodes.length })) });
  await page.screenshot({ path: `${out}/${name}.png`, fullPage: true });
}
async function focusInfo(page) {
  return page.evaluate(() => {
    const e = document.activeElement; if (!e || e === document.body) return null;
    const cs = getComputedStyle(e);
    const visible = (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0) || (cs.boxShadow && cs.boxShadow !== 'none');
    const label = (e.getAttribute('aria-label') || e.innerText || e.value || e.name || e.id || '').trim().slice(0,40);
    return { tag: e.tagName.toLowerCase(), type: e.type || '', label, focusVisible: visible };
  });
}
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } });
  const p = await ctx.newPage();
  // Staff board
  await p.goto(base + '/staff'); await p.getByRole('button', { name: 'Call next patient' }).waitFor();
  await axe(p, 'staff-board');
  await p.getByRole('button', { name: 'New walk-in' }).click(); await p.waitForTimeout(400);
  await axe(p, 'staff-walkin-dialog'); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  const walkinClosedByEsc = !(await p.getByRole('dialog').isVisible().catch(() => false));
  await p.getByRole('button', { name: /^Move up/ }).first().click(); await p.waitForTimeout(400);
  await axe(p, 'staff-moveup-dialog'); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  await p.getByRole('button', { name: /^Mark missed/ }).first().click(); await p.waitForTimeout(400);
  await axe(p, 'staff-missed-confirm'); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  // Keyboard only on the staff board: Tab order and focus ring
  await p.goto(base + '/staff'); await p.getByRole('button', { name: 'Call next patient' }).waitFor();
  const staffTabs = [];
  for (let i = 0; i < 16; i++) { await p.keyboard.press('Tab'); staffTabs.push(await focusInfo(p)); }
  // Call next with the keyboard only
  await p.goto(base + '/staff'); await p.getByRole('button', { name: 'Call next patient' }).waitFor();
  const atDeskBefore = await p.getByRole('button', { name: /^At desk/ }).innerText();
  let reached = false;
  for (let i = 0; i < 20; i++) { await p.keyboard.press('Tab'); const f = await focusInfo(p); if (f && f.label.startsWith('Call next')) { reached = true; break; } }
  if (reached) { await p.keyboard.press('Enter'); await p.waitForTimeout(800); }
  const atDeskAfter = await p.getByRole('button', { name: /^At desk/ }).innerText();
  // Patient join: errors, then keyboard-only join
  await p.goto(base + '/join'); await p.getByRole('button', { name: 'Get my ticket' }).click(); await p.waitForTimeout(400);
  await axe(p, 'patient-join-errors');
  const errFocus = await focusInfo(p);
  await p.goto(base + '/join'); await p.waitForTimeout(500);
  await axe(p, 'patient-join');
  const joinTabs = [];
  await p.keyboard.press('Tab'); joinTabs.push(await focusInfo(p));
  await p.keyboard.type('0241234567');
  for (let i = 0; i < 8; i++) { await p.keyboard.press('Tab'); const f = await focusInfo(p); joinTabs.push(f); if (f && f.type === 'radio') { await p.keyboard.press('Space'); } if (f && f.type === 'checkbox') { await p.keyboard.press('Space'); } if (f && f.tag === 'button') break; }
  await p.keyboard.press('Enter'); await p.waitForURL(/\/ticket\//, { timeout: 5000 }).catch(() => {});
  const keyboardJoinWorked = /\/ticket\//.test(p.url());
  await p.waitForTimeout(800);
  await axe(p, 'patient-ticket');
  // 200% zoom: same CSS at half the width (1280 -> 640)
  const zoom = {};
  for (const [name, path] of [['staff', '/staff'], ['join', '/join'], ['ticket', new URL(p.url()).pathname]]) {
    const z = await b.newPage({ viewport: { width: 640, height: 400 } });
    await z.goto(base + path); await z.waitForTimeout(1000);
    zoom[name] = await z.evaluate(() => ({ pageScrollsSideways: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1, scrollWidth: document.documentElement.scrollWidth }));
    await z.screenshot({ path: `${out}/zoom200-${name}.png`, fullPage: true }); await z.close();
  }
  const summary = { base, when: new Date().toISOString(), axeVersion: require('axe-core/package.json').version, results, keyboard: { staffTabs, callNextByKeyboard: { reached, atDeskBefore, atDeskAfter }, walkinClosedByEsc, joinErrorFocus: errFocus, joinTabs, keyboardJoinWorked }, zoom200: zoom };
  fs.writeFileSync(`${out}/results.json`, JSON.stringify(summary, null, 2));
  for (const r of results) console.log(r.state, 'passes', r.passes, 'violations', JSON.stringify(r.violations));
  console.log(JSON.stringify(summary.keyboard, null, 1)); console.log(JSON.stringify(zoom));
  await b.close();
})();
