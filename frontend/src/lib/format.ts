// The clinic's time zone. Ghana is UTC+0 all year, but naming it keeps this right if that changes.
const TIME_ZONE = 'Africa/Accra'

const timeFmt = new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', hour12: false, timeZone: TIME_ZONE })
const dayFmt = new Intl.DateTimeFormat('en-GB', { weekday: 'short', day: 'numeric', month: 'short', timeZone: TIME_ZONE })

/** 1st, 2nd, 3rd, 4th ... 11th, 12th, 13th ... 21st. Same as the USSD screen (backend `ordinal`). */
export const ordinal = (n: number) => `${n}${n % 100 >= 11 && n % 100 <= 13 ? 'th' : ({ 1: 'st', 2: 'nd', 3: 'rd' } as Record<number, string>)[n % 10] ?? 'th'}`

/** "09:40" */
export const formatTime = (iso: string | Date) => timeFmt.format(typeof iso === 'string' ? new Date(iso) : iso)

/** "Mon 30 Nov" */
export const formatDay = (d: Date) => dayFmt.format(d).replace(',', '')

const dateKeyFmt = new Intl.DateTimeFormat('en-CA', { year: 'numeric', month: '2-digit', day: '2-digit', timeZone: TIME_ZONE })
/** The calendar day in the clinic's time zone, as a whole number of days, so two days can be subtracted. */
const dayNumber = (d: Date) => Date.parse(`${dateKeyFmt.format(d)}T00:00:00Z`) / 86_400_000

/**
 * Which day a time falls on, said the way a patient would: null for today, "tomorrow", or "on Tue 1 Dec" for a
 * later day. Days are counted in the clinic's time zone, not the phone's (Eric's note on #10, 10 Dec: the
 * leave-home time must say "tomorrow" when the expected range starts tomorrow).
 */
export function dayWord(at: Date, now: number): string | null {
  const days = dayNumber(at) - dayNumber(new Date(now))
  if (days <= 0) return null
  if (days === 1) return 'tomorrow'
  return `on ${formatDay(at)}`
}

/** "10:30 to 10:45". A range, never one time, as the contract asks. No dashes (style rule). */
export const formatRange = (fromIso: string, toIso: string) => `${formatTime(fromIso)} to ${formatTime(toIso)}`

/** The masked form the contract uses for a phone number: "+233 24*****11". The full number is never shown or stored on the board. */
export const maskPhone = (e164: string) => `${e164.slice(0, 4)} ${e164.slice(4, 6)}*****${e164.slice(-2)}`

/** What a screen reader should say for a masked number: "number ending 11", not "star star star star star 1 1". */
export const spokenPhone = (masked: string) => `number ending ${masked.replace(/\D/g, '').slice(-2)}`
