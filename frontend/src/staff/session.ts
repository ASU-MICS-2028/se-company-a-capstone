// Who is signed in on this laptop, and what their role may do (#91, contract v0.2.5).
// The token and the profile stay in localStorage, so a board that is signed in keeps working offline:
// nothing here asks the network. Only an API answer of 401 or 403 (the board's "Signed out" bar) asks staff to sign in again.
import { STAFF_PROFILE_KEY, STAFF_TOKEN_KEY, staffToken } from '../api/client'
import type { LoginResult, StaffProfile, StaffRole } from '../api/types'

export type StaffAction = 'create' | 'arrived' | 'call' | 'seen' | 'no_show' | 'recall' | 'cancel' | 'override' | 'status' | 'settings'

/** The same table as the backend's (backend/app/staff_api.py, MAY). The backend still answers 403; this only hides buttons. */
const MAY: Record<StaffRole, StaffAction[]> = {
  nurse: ['create', 'arrived', 'call', 'seen', 'no_show', 'recall', 'cancel', 'override', 'status'],
  records: ['create', 'arrived', 'cancel'],
  admin: ['create', 'arrived', 'call', 'seen', 'no_show', 'recall', 'cancel', 'override', 'status', 'settings'],
}

export const ROLE_LABEL: Record<StaffRole, string> = { nurse: 'Nurse', records: 'Records', admin: 'Administrator' }

export const isSignedIn = () => Boolean(staffToken())

/**
 * The board asks for sign-in only when it talks to the real API with no token on this laptop. On the in-memory
 * mock (no VITE_API_BASE_URL) it opens as before, so the mock demo and the harness's mock smoke test still run.
 */
export const needsSignIn = () => Boolean(import.meta.env.VITE_API_BASE_URL) && !isSignedIn()

export function currentStaff(): StaffProfile | null {
  try {
    return JSON.parse(localStorage.getItem(STAFF_PROFILE_KEY) ?? 'null') as StaffProfile | null
  } catch {
    return null
  }
}

/**
 * A token from before login (the `#token=` link or VITE_STAFF_TOKEN) has no profile here. The backend treats
 * those as admin, so nothing is hidden.
 */
export const can = (action: StaffAction, staff = currentStaff()) => !staff || MAY[staff.role].includes(action)

export function saveSignIn(result: LoginResult) {
  localStorage.setItem(STAFF_TOKEN_KEY, result.token)
  localStorage.setItem(STAFF_PROFILE_KEY, JSON.stringify(result.staff))
}

/** Forget this laptop's sign-in. Taps still waiting to send stay saved and go out after the next sign-in. */
export function clearSignIn() {
  localStorage.removeItem(STAFF_TOKEN_KEY)
  localStorage.removeItem(STAFF_PROFILE_KEY)
}
