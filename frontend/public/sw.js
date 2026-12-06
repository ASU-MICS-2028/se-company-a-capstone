// Twɛn service worker (decision #77, point 1): lets the staff board open with no internet.
// It caches only the app's own files, never API answers: queue data lives in IndexedDB,
// written by the board itself (src/offline/store.ts).
// - Pages (navigations): network first, so a new version shows when online; offline, the saved app.
// - Built files under /assets/ have a content hash in their name, so they never change: cache first.
// Bump VERSION to drop old caches.
const VERSION = 'twen-app-v1'

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(VERSION).then((cache) => cache.add('/')))
  self.skipWaiting()
})

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      for (const key of await caches.keys()) if (key !== VERSION) await caches.delete(key)
      await self.clients.claim()
    })(),
  )
})

// The page sends the files it loaded before this worker was in charge, so they are saved too.
self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'cache' && Array.isArray(event.data.urls)) {
    event.waitUntil(caches.open(VERSION).then((cache) => cache.addAll(event.data.urls.filter(isAppFile))))
  }
})

function isAppFile(href) {
  const url = new URL(href, self.location.origin)
  return url.origin === self.location.origin && (url.pathname.startsWith('/assets/') || url.pathname === '/favicon.svg')
}

self.addEventListener('fetch', (event) => {
  const request = event.request
  if (request.method !== 'GET') return
  if (request.mode === 'navigate') {
    event.respondWith(
      (async () => {
        try {
          const fresh = await fetch(request)
          if (fresh.ok) (await caches.open(VERSION)).put('/', fresh.clone())
          return fresh
        } catch {
          // Offline: every page is the same app, so the saved one serves /staff, /join and the rest.
          return (await caches.match('/', { ignoreVary: true })) ?? Response.error()
        }
      })(),
    )
    return
  }
  if (!isAppFile(request.url)) return // API calls and anything else go to the network as usual
  event.respondWith(
    (async () => {
      // ignoreVary: files saved from the worker were fetched without the page's Origin header, and
      // a server that answers "Vary: Origin" would otherwise make them never match.
      const saved = await caches.match(request, { ignoreVary: true })
      if (saved) return saved
      const fresh = await fetch(request)
      if (fresh.ok) (await caches.open(VERSION)).put(request, fresh.clone())
      return fresh
    })(),
  )
})
