import { useEffect, useMemo, useState } from 'react'
import { api as defaultApi, CLINIC_ID, type TwenApi } from '../api/client'
import type { BoardStore } from '../offline/store'
import { indexedDbStore } from '../offline/store'
import { BoardSync, type BoardView } from '../offline/sync'
import { isFrontDesk } from '../offline/frontDesk'
import { firstTabState, holdBoard, type TabState } from '../offline/oneTab'

/**
 * The staff board's data: the local copy, kept in step with the API (decision PR #77).
 * Refreshes every `refreshMs`, and at once when the browser says the connection has gone or is back.
 * On `offline` the refresh fails straight away, so the board says it is offline at once instead of at the
 * next refresh (up to 15 s late in the simulated-users run).
 */
export function useBoard(api: TwenApi = defaultApi, refreshMs = 15_000, store?: BoardStore, now: () => number = Date.now) {
  // One sync engine per page. A test passes its own store; the app uses IndexedDB.
  const sync = useMemo(() => new BoardSync(api, store ?? indexedDbStore(), CLINIC_ID, now, isFrontDesk), [api, store, now])
  const [view, setView] = useState<BoardView>(sync.current)
  // Only one tab runs the board, so two outboxes never send at once.
  const [tab, setTab] = useState<TabState>(firstTabState)
  useEffect(() => holdBoard(setTab), [])

  useEffect(() => {
    if (tab !== 'here') return
    setView(sync.current)
    const off = sync.subscribe(setView)
    void sync.refresh()
    const back = () => void sync.refresh()
    window.addEventListener('online', back)
    window.addEventListener('offline', back)
    const id = refreshMs > 0 ? setInterval(back, refreshMs) : undefined
    return () => {
      off()
      window.removeEventListener('online', back)
      window.removeEventListener('offline', back)
      if (id) clearInterval(id)
    }
  }, [sync, refreshMs, tab])

  return { view, sync, tab }
}
