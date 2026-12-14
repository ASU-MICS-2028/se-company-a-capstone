// The staff token reaches the deployed board by a link, `/staff#token=...`, never by the bundle (#113).
import { afterEach, describe, expect, it } from 'vitest'
import { STAFF_TOKEN_KEY, saveTokenFromLink } from '../client'

afterEach(() => {
  localStorage.clear()
  history.replaceState(null, '', '/')
})

describe('staff token from the link', () => {
  it('saves the token and takes it out of the address bar', () => {
    history.replaceState(null, '', '/staff?view=all#token=abc-123_XYZ')
    saveTokenFromLink()
    expect(localStorage.getItem(STAFF_TOKEN_KEY)).toBe('abc-123_XYZ')
    expect(location.hash).toBe('')
    expect(location.pathname + location.search).toBe('/staff?view=all')
  })

  it('replaces a token saved earlier', () => {
    localStorage.setItem(STAFF_TOKEN_KEY, 'old')
    history.replaceState(null, '', '/staff#token=new')
    saveTokenFromLink()
    expect(localStorage.getItem(STAFF_TOKEN_KEY)).toBe('new')
  })

  it('changes nothing when the page opens without one', () => {
    localStorage.setItem(STAFF_TOKEN_KEY, 'kept')
    history.replaceState(null, '', '/staff#section-2')
    saveTokenFromLink()
    expect(localStorage.getItem(STAFF_TOKEN_KEY)).toBe('kept')
    expect(location.hash).toBe('#section-2')
  })
})
