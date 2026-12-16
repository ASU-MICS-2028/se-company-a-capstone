import { describe, expect, it } from 'vitest'
import { maskPhone, spokenPhone } from '../format'

describe('spokenPhone', () => {
  it('says the last two digits in words', () => {
    expect(spokenPhone('+233 24*****11')).toBe('number ending 11')
  })
  it('works on any number maskPhone makes', () => {
    expect(spokenPhone(maskPhone('+233201234507'))).toBe('number ending 07')
  })
})
