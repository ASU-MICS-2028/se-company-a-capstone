// The mock lives inside the page, so it never notices a lost connection the way a real API call does.
// This wraps it so that every call fails like a real fetch when the browser is offline. Then the
// offline board can be tried in the demo by ticking "Offline" in the browser's developer tools.
// The real HTTP client (#18) won't need it: its fetch calls fail by themselves.
import type { TwenApi } from '../api/client'

export function failWhenOffline(api: TwenApi, isOnline = () => typeof navigator === 'undefined' || navigator.onLine): TwenApi {
  const wrapped = {} as Record<string, unknown>
  for (const [name, fn] of Object.entries(api) as [string, (...a: unknown[]) => Promise<unknown>][]) {
    wrapped[name] = (...args: unknown[]) => (isOnline() ? fn(...args) : Promise.reject(new TypeError('Failed to fetch')))
  }
  return wrapped as unknown as TwenApi
}
