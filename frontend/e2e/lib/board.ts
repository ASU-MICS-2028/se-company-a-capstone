// The staff board, driven the way a nurse uses it: by the button names a screen reader hears.
// Every method also writes what the harness *meant* to do into `intended`. If a tap never reaches the
// board's outbox (a UI bug), it shows up as an intended action with no tap: a lost action.
import { expect, type BrowserContext, type Page } from '@playwright/test'
import { TapLog } from './tapLog'

export type Action = 'call' | 'arrived' | 'seen' | 'no_show' | 'recall' | 'walk_in'

export interface Intended {
  seq: number
  action: Action
  /** Ticket number on screen. For "call" it is the code the board showed as called, for a walk-in the one it issued. */
  code: string | null
  at: string
}

export class Board {
  readonly intended: Intended[] = []
  private seq = 0

  constructor(
    readonly page: Page,
    readonly log = new TapLog(),
  ) {}

  /** Open the board in a fresh page of `context`, with the tap log attached. */
  static async open(context: BrowserContext, log = new TapLog()) {
    const page = await context.newPage()
    await TapLog.attach(page)
    const board = new Board(page, log)
    await board.goto()
    return board
  }

  async goto() {
    await this.page.goto('/staff')
    await this.ready()
  }

  /** The queue has loaded (from the API, or from the local copy when offline). */
  async ready() {
    await expect(this.page.getByRole('heading', { name: 'Today’s queue' })).toBeVisible()
    await expect(this.page.getByRole('button', { name: 'Call next patient' })).toBeVisible()
  }

  /** Wait until the board is ready for the next tap (buttons are aria-disabled while one is in flight). */
  async idle() {
    // 60 s, not Playwright's default 5 s: under lost replies the board holds its buttons while a send waits on the
    // dropped reply (first real Toxiproxy runs, 11 Dec), and a nurse would wait too. The wait is part of the run time.
    await expect(this.page.getByRole('button', { name: 'Call next patient' })).not.toHaveAttribute('aria-disabled', 'true', { timeout: 60_000 })
  }

  /** `at` is the harness's own clock, read just before the tap that makes the command. */
  private note(action: Action, code: string | null, at: Date) {
    this.intended.push({ seq: ++this.seq, action, code, at: at.toISOString() })
  }

  private button(name: string) {
    return this.page.getByRole('button', { name, exact: true })
  }

  async checkIn(code: string) {
    const at = new Date()
    await this.button(`Check in ${code}`).click()
    await this.idle()
    this.note('arrived', code, at)
  }

  /** Taps "Call next patient" and returns the code the board now shows at the desk, if any. */
  async callNext(): Promise<string | null> {
    // Whoever newly has a "Mark done" button is the one at the desk. This reads the screen, not the
    // feedback wording, so it keeps working if the words change.
    const before = new Set(await this.codesWith('Mark done'))
    const at = new Date()
    await this.page.getByRole('button', { name: 'Call next patient' }).click()
    let code: string | null = null
    await expect
      .poll(async () => (code = (await this.codesWith('Mark done')).find((c) => !before.has(c)) ?? null), { timeout: 3_000 })
      .not.toBeNull()
      .catch(() => undefined)
    await this.idle()
    // Nobody checked in: the board says so and makes no command, so there is nothing to log.
    if (code) this.note('call', code, at)
    return code
  }

  async markDone(code: string) {
    const at = new Date()
    await this.button(`Mark done ${code}`).click()
    await this.idle()
    this.note('seen', code, at)
  }

  async recall(code: string) {
    const at = new Date()
    await this.button(`Recall ${code}`).click()
    await this.idle()
    this.note('recall', code, at)
  }

  /** Mark missed asks "are you sure" first; this answers yes. */
  async markMissed(code: string) {
    await this.button(`Mark missed ${code}`).click()
    const at = new Date()
    await this.button(`Yes, mark ${code} missed`).click()
    await this.idle()
    this.note('no_show', code, at)
  }

  /** A walk-in at the desk (#84). Offline it gets B-901 onwards. */
  async walkIn({ phone }: { phone?: string } = {}) {
    await this.page.getByRole('button', { name: 'New walk-in', exact: true }).click()
    const dialog = this.page.getByRole('dialog', { name: 'New walk-in' })
    if (phone) await dialog.getByLabel('Phone (optional)').fill(phone)
    const at = new Date()
    await dialog.getByRole('button', { name: 'Issue ticket' }).click()
    await expect(dialog).toBeHidden()
    await this.idle()
    this.note('walk_in', null, at)
  }

  async setFrontDesk(on: boolean) {
    await this.page.getByLabel('This is the front desk').setChecked(on)
  }

  /** Codes of the tickets with a given action button showing, e.g. everyone who can be checked in. */
  async codesWith(action: 'Check in' | 'Mark done' | 'Recall' | 'Mark missed'): Promise<string[]> {
    const names = await this.page.getByRole('button', { name: new RegExp(`^${action} [A-Z]-\\d{3}$`) }).evaluateAll((els) =>
      els.map((e) => e.getAttribute('aria-label') ?? ''),
    )
    return names.map((n) => n.slice(action.length + 1))
  }

  /** Changes still waiting to send, read from the board's own IndexedDB copy. Null before #78 (no outbox). */
  async outboxSize(): Promise<number | null> {
    return this.page.evaluate(
      () =>
        new Promise<number | null>((resolve) => {
          const req = indexedDB.open('twen-staff-board')
          req.onerror = () => resolve(null)
          req.onsuccess = () => {
            const db = req.result
            if (!db.objectStoreNames.contains('board')) {
              db.close()
              return resolve(null)
            }
            const get = db.transaction('board', 'readonly').objectStore('board').get('outbox')
            get.onsuccess = () => {
              db.close()
              resolve(Array.isArray(get.result) ? get.result.length : 0)
            }
            get.onerror = () => resolve(null)
          }
        }),
    )
  }

  /** Wait until the outbox is empty; returns how long it took (the "catch-up time" measure). */
  async waitForEmptyOutbox(timeoutMs = 120_000): Promise<number> {
    const start = Date.now()
    await expect.poll(() => this.outboxSize(), { timeout: timeoutMs, intervals: [250] }).toBe(0)
    return Date.now() - start
  }

  /** Scenario S5: reload during the outage. Collect the tap log first: the page's copy is lost on reload. */
  async reload() {
    await this.log.collect(this.page)
    await this.page.reload()
    await this.ready()
  }

  async collect() {
    return this.log.collect(this.page)
  }
}
