// The service worker itself (public/sw.js) runs only in a real browser; it was checked in Chromium
// (load online, cut the network, reload: the board opens from the saved app and the saved queue).
// Here: starting it never breaks the page.
import { registerServiceWorker } from '../registerServiceWorker'

describe('registerServiceWorker', () => {
  it('does nothing where the browser has no service workers', async () => {
    expect('serviceWorker' in navigator).toBe(false) // jsdom, like an old browser
    await expect(registerServiceWorker()).resolves.toBeUndefined()
  })

  it('keeps the page working if registering fails', async () => {
    const register = vi.fn().mockRejectedValue(new Error('blocked'))
    Object.defineProperty(navigator, 'serviceWorker', { value: { register, ready: Promise.resolve() }, configurable: true })
    try {
      await expect(registerServiceWorker()).resolves.toBeUndefined()
      expect(register).toHaveBeenCalledWith('/sw.js')
    } finally {
      delete (navigator as unknown as Record<string, unknown>).serviceWorker
    }
  })
})
