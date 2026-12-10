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

/** "10:30 to 10:45". A range, never one time, as the contract asks. No dashes (style rule). */
export const formatRange = (fromIso: string, toIso: string) => `${formatTime(fromIso)} to ${formatTime(toIso)}`

/** The masked form the contract uses for a phone number: "+233 24*****11". The full number is never shown or stored on the board. */
export const maskPhone = (e164: string) => `${e164.slice(0, 4)} ${e164.slice(4, 6)}*****${e164.slice(-2)}`
