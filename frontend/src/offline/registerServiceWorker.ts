// Starts the service worker (public/sw.js) so the app opens with no internet (decision #77, point 1).
// Only in the built app: in `npm run dev` a cached copy would hide code changes.

export async function registerServiceWorker(): Promise<void> {
  if (!('serviceWorker' in navigator)) return
  try {
    const registration = await navigator.serviceWorker.register('/sw.js')
    await navigator.serviceWorker.ready
    // Files the page loaded before the worker was in charge: ask it to save them too.
    const urls = performance
      .getEntriesByType('resource')
      .map((e) => e.name)
      .filter((u) => new URL(u).origin === location.origin)
    registration.active?.postMessage({ type: 'cache', urls })
  } catch {
    // No service worker (old browser, private window): the board still works online, and its
    // saved queue still works offline once the page is open. Nothing to tell staff.
  }
}
