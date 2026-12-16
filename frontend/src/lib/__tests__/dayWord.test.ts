// The leave-home time says which day when it isn't today (Eric's note on #10, 10 Dec).
import { dayWord } from '../format'

describe('dayWord', () => {
  const evening = Date.parse('2026-11-30T19:00:00Z') // 19:00 in Accra (UTC+0)

  it('says nothing for later today', () => {
    expect(dayWord(new Date('2026-11-30T21:30:00Z'), evening)).toBeNull()
    expect(dayWord(new Date('2026-11-30T23:59:00Z'), evening)).toBeNull()
  })

  it('says nothing for a time already past today (the page shows "leave soon" then)', () => {
    expect(dayWord(new Date('2026-11-30T08:00:00Z'), evening)).toBeNull()
  })

  it('says tomorrow from midnight on, even a minute after', () => {
    expect(dayWord(new Date('2026-12-01T00:00:00Z'), evening)).toBe('tomorrow')
    expect(dayWord(new Date('2026-12-01T07:10:00Z'), evening)).toBe('tomorrow')
  })

  it('names the day when it is further off, across a month end', () => {
    expect(dayWord(new Date('2026-12-02T07:10:00Z'), evening)).toBe('on Wed 2 Dec')
  })

  it('counts days in Accra, not by 24 hours: 23:50 to 00:10 is tomorrow, 00:10 to 23:50 is today', () => {
    expect(dayWord(new Date('2026-12-01T00:10:00Z'), Date.parse('2026-11-30T23:50:00Z'))).toBe('tomorrow')
    expect(dayWord(new Date('2026-12-01T23:50:00Z'), Date.parse('2026-12-01T00:10:00Z'))).toBeNull()
  })
})
