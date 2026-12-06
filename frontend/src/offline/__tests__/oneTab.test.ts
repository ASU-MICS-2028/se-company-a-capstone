// Only one tab runs the board: a second tab waits, and takes over when the first one closes.
import { holdBoard, type TabState } from '../oneTab'

/** A small stand-in for the browser's Web Locks: one holder per name, others wait in line. */
function fakeLocks(): LockManager {
  let held = false
  const line: (() => void)[] = []
  const run = async (cb: LockGrantedCallback) => {
    held = true
    try {
      await cb({ name: 'x', mode: 'exclusive' } as Lock)
    } finally {
      held = false
      line.shift()?.()
    }
  }
  return {
    request: (async (_name: string, opts: LockOptions, cb: LockGrantedCallback) => {
      if (!held) return run(cb)
      if (opts.ifAvailable) return cb(null)
      return new Promise<void>((resolve, reject) => {
        const go = () => void run(cb).then(resolve)
        opts.signal?.addEventListener('abort', () => {
          line.splice(line.indexOf(go), 1)
          reject(new DOMException('Aborted', 'AbortError'))
        })
        line.push(go)
      })
    }) as LockManager['request'],
    query: async () => ({}),
  } as LockManager
}

const tick = () => new Promise((r) => setTimeout(r, 0))

it('the first tab holds the board; a second waits, and takes over when the first closes', async () => {
  const locks = fakeLocks()
  const first: TabState[] = []
  const second: TabState[] = []
  const closeFirst = holdBoard((s) => first.push(s), locks)
  await tick()
  const closeSecond = holdBoard((s) => second.push(s), locks)
  await tick()
  expect(first).toEqual(['here'])
  expect(second).toEqual(['elsewhere'])

  closeFirst()
  await tick()
  expect(second).toEqual(['elsewhere', 'here'])
  closeSecond()
})

it('a waiting tab that closes first never takes the board', async () => {
  const locks = fakeLocks()
  const second: TabState[] = []
  const closeFirst = holdBoard(() => {}, locks)
  await tick()
  const closeSecond = holdBoard((s) => second.push(s), locks)
  await tick()
  closeSecond()
  closeFirst()
  await tick()
  expect(second).toEqual(['elsewhere'])
})

it('where the browser has no Web Locks, the board just runs', () => {
  const seen: TabState[] = []
  holdBoard((s) => seen.push(s), undefined)
  expect(seen).toEqual(['here'])
})
