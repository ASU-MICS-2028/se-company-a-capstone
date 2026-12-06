// The tap log: every staff action the board saved, with its idempotency key. Joseph's oracle checks
// (docs/quality/oracle-checks.sql) compare this log with the run's database (experiment plan, "Measures").
//
// How it captures taps without changing the board: an init script wraps IndexedDB's `put`. The board
// saves its whole outbox (decision PR #77) to the `board` store under the key `outbox` every time staff
// tap, before anything is sent. Each command in it that we haven't seen before is one tap. This works
// online and offline, and doesn't depend on catching the command before it is sent and removed.
import { writeFile } from 'node:fs/promises'
import type { Page } from '@playwright/test'

export interface Tap {
  key: string
  action: string
  ticket_id: string
  /** The ticket number shown on screen (A-012, B-901). Helps a person read the log. */
  code: string
  occurred_at: string
}

/** Runs in the browser before the board's own code. Keep it plain JS: it is serialised as a string. */
function captureOutboxWrites() {
  const w = window as unknown as { __twenTaps?: unknown[]; __twenSeen?: Set<string> }
  if (w.__twenTaps) return
  w.__twenTaps = []
  w.__twenSeen = new Set()
  const put = IDBObjectStore.prototype.put
  IDBObjectStore.prototype.put = function (value: unknown, key?: IDBValidKey) {
    if (this.name === 'board' && key === 'outbox' && Array.isArray(value)) {
      for (const c of value as Record<string, unknown>[]) {
        const k = String(c.key)
        if (!w.__twenSeen!.has(k)) {
          w.__twenSeen!.add(k)
          w.__twenTaps!.push({ key: k, action: c.kind, ticket_id: c.ticketId, code: c.code, occurred_at: c.occurredAt })
        }
      }
    }
    return put.call(this, value, key)
  }
}

export class TapLog {
  readonly taps: Tap[] = []
  private seen = new Set<string>()

  /** Call once per page, before the board loads. */
  static async attach(page: Page) {
    await page.addInitScript(captureOutboxWrites)
  }

  /**
   * Copy new taps out of the page. Call before a reload or close (the page's copy is lost then)
   * and at the end of the run. Safe to call as often as you like.
   */
  async collect(page: Page): Promise<Tap[]> {
    const fresh = (await page.evaluate(() => (window as unknown as { __twenTaps?: Tap[] }).__twenTaps ?? [])) as Tap[]
    const added: Tap[] = []
    for (const t of fresh) {
      if (this.seen.has(t.key)) continue
      this.seen.add(t.key)
      this.taps.push(t)
      added.push(t)
    }
    return added
  }

  toCsv(): string {
    const esc = (v: string) => (/[",\n]/.test(v) ? `"${v.replaceAll('"', '""')}"` : v)
    const rows = this.taps.map((t) => [t.key, t.action, t.ticket_id, t.occurred_at].map((v) => esc(String(v ?? ''))).join(','))
    return ['key,action,ticket_id,occurred_at', ...rows].join('\n') + '\n'
  }

  async save(path: string) {
    await writeFile(path, this.toCsv())
  }
}
