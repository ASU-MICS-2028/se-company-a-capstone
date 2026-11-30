// Where the board keeps its local copy, so it survives a reload or a flat laptop battery
// (decision PR #77, point 2). In the browser that is IndexedDB. Tests use the in-memory store.
import type { Clinic, QueueEvent, Ticket } from '../api/types'
import type { Command } from './commands'

/** The last queue the board got from the API. */
export interface Snapshot {
  clinic: Clinic
  tickets: Ticket[]
  events: QueueEvent[]
  /** `generatedAt` of that queue: when the API last answered. */
  savedAt: string
}

/** A command the API refused when it was replayed, kept for staff to sort out (decision PR #77, point 6). */
export interface Refusal {
  command: Command
  reason: string
}

export interface Saved {
  snapshot: Snapshot | null
  /** Commands not yet sent, oldest first. */
  outbox: Command[]
  refusals: Refusal[]
}

export interface BoardStore {
  load(): Promise<Saved>
  save(part: Partial<Saved>): Promise<void>
}

const EMPTY: Saved = { snapshot: null, outbox: [], refusals: [] }

export function memoryStore(start: Partial<Saved> = {}): BoardStore {
  let data: Saved = structuredClone({ ...EMPTY, ...start })
  return {
    load: async () => structuredClone(data),
    save: async (part) => {
      data = { ...data, ...structuredClone(part) }
    },
  }
}

const STORE = 'board'

function openDb(name: string): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(name, 1)
    req.onupgradeneeded = () => req.result.createObjectStore(STORE)
    req.onsuccess = () => resolve(req.result)
    req.onerror = () => reject(req.error)
  })
}

/**
 * One IndexedDB database with three entries: snapshot, outbox, refusals. Each save is one
 * transaction, so a tap's command is either fully saved or not saved at all.
 * Falls back to memory where IndexedDB doesn't exist (very old browsers, some private windows).
 */
export function indexedDbStore(name = 'twen-staff-board'): BoardStore {
  if (typeof indexedDB === 'undefined') return memoryStore()
  let db: Promise<IDBDatabase> | null = null
  const getDb = () => (db ??= openDb(name))

  return {
    async load() {
      const d = await getDb()
      return new Promise<Saved>((resolve, reject) => {
        const tx = d.transaction(STORE, 'readonly')
        const os = tx.objectStore(STORE)
        const out: Saved = { ...EMPTY }
        for (const k of Object.keys(EMPTY) as (keyof Saved)[]) {
          const r = os.get(k)
          r.onsuccess = () => {
            if (r.result !== undefined) (out as unknown as Record<string, unknown>)[k] = r.result
          }
        }
        tx.oncomplete = () => resolve(out)
        tx.onerror = () => reject(tx.error)
      })
    },
    async save(part) {
      const d = await getDb()
      return new Promise<void>((resolve, reject) => {
        const tx = d.transaction(STORE, 'readwrite')
        const os = tx.objectStore(STORE)
        for (const [k, v] of Object.entries(part)) os.put(v, k)
        tx.oncomplete = () => resolve()
        tx.onerror = () => reject(tx.error)
      })
    },
  }
}
