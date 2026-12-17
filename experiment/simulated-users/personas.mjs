// Makes personas.json: 100 SIMULATED users (scripted personas, not real participants) for the run in run.mjs.
// Seeded, so the same file comes out every time:  node experiment/simulated-users/personas.mjs
// The mix follows docs/ux/personas.md (Adwoa: button phone and USSD; Kwame and Maame Akosua: smartphone web and
// low vision; Nurse Comfort: the board) and docs/ux/research/findings.md (F5, F11, F13, F14).
// No names and no phone numbers: each persona has a synthetic id, and run.mjs makes a throwaway number at run time.
import { writeFileSync } from 'node:fs'

let seed = 530
const rand = () => ((seed = (seed * 1103515245 + 12345) % 2 ** 31) / 2 ** 31)
const pick = (xs) => xs[Math.floor(rand() * xs.length)]
const chance = (p) => rand() < p
const BANDS = ['under_15', '15_30', '30_60', 'over_60']

const people = []
const add = (p) => people.push({ id: `P${String(people.length + 1).padStart(3, '0')}`, ...p })

// 40 button-phone patients on USSD (Adwoa). Some press a wrong key, some check their ticket, some cancel.
for (let i = 0; i < 40; i++)
  add({
    kind: 'ussd', archetype: 'button phone, USSD (Adwoa)', grounded: 'personas.md Adwoa; F13; census [4]',
    band: pick(BANDS), wrongKey: chance(0.25), checksTicket: chance(0.35), cancels: chance(0.15),
    arrives: chance(0.6), thinkMs: 1500 + Math.floor(rand() * 4000),
  })

// 30 smartphone patients on the web join page (Kwame). Different phones, number formats, slips and networks.
for (let i = 0; i < 30; i++)
  add({
    kind: 'web', archetype: 'smartphone, web join (Kwame)', grounded: 'personas.md Kwame; survey A1-A14',
    band: pick(BANDS), viewport: pick([[360, 780], [375, 812], [390, 844], [412, 915]]),
    phoneFormat: pick(['local-spaced', 'local', 'e164', '233']), typo: chance(0.15), skipsConsent: chance(0.15),
    slowNetwork: chance(0.3), keyboardOnly: chance(0.15), zoom: 1, arrives: chance(0.6),
    thinkMs: 800 + Math.floor(rand() * 2500),
  })

// 8 low-vision views (Maame Akosua looking at her son's phone): 200% page zoom on a 360 px phone (ACC08).
for (let i = 0; i < 8; i++)
  add({
    kind: 'web', archetype: 'low vision, 200% zoom (Maame Akosua)', grounded: 'personas.md Maame Akosua; ACC08; [7]',
    band: pick(BANDS), viewport: [360, 780], phoneFormat: 'local-spaced', typo: chance(0.25), skipsConsent: chance(0.25),
    slowNetwork: chance(0.3), keyboardOnly: false, zoom: 2, arrives: chance(0.6), thinkMs: 3000 + Math.floor(rand() * 4000),
  })

// 5 small, cheap Android phones at 280 to 320 px.
for (let i = 0; i < 5; i++)
  add({
    kind: 'web', archetype: 'small Android, 280-320 px', grounded: 'QA of 17 Dec (PR #166)',
    band: pick(BANDS), viewport: pick([[280, 653], [320, 640]]), phoneFormat: pick(['local', 'local-spaced']),
    typo: chance(0.2), skipsConsent: chance(0.2), slowNetwork: true, keyboardOnly: false, zoom: 1, arrives: chance(0.6),
    thinkMs: 1500 + Math.floor(rand() * 3000),
  })

// 13 patients with no phone: the front desk gives them a paper code (F13, FR05).
for (let i = 0; i < 13; i++)
  add({ kind: 'desk', archetype: 'no phone, desk walk-in', grounded: 'F13; FR05; census [4]', arrives: true })

// 4 staff on the board (Nurse Comfort and colleagues; F5, F11, F14: desktop browser, weekly outages).
add({ kind: 'staff', role: 'records', archetype: 'records at the front desk', grounded: 'F5; F13; F14', viewport: [1366, 768], frontDesk: true })
add({ kind: 'staff', role: 'nurse', archetype: 'nurse calling patients', grounded: 'personas.md Comfort; F5; F9', viewport: [1440, 900] })
add({ kind: 'staff', role: 'nurse', archetype: 'nurse in a second room, loses the network', grounded: 'F11', viewport: [1280, 800], goesOffline: true })
add({ kind: 'staff', role: 'admin', archetype: 'administrator watching the board', grounded: 'F15', viewport: [1920, 1080] })

writeFileSync(new URL('./personas.json', import.meta.url), JSON.stringify(people, null, 1) + '\n')
const count = (k) => people.filter((p) => p.kind === k).length
console.log(`${people.length} personas: ussd ${count('ussd')}, web ${count('web')}, desk ${count('desk')}, staff ${count('staff')}`)
