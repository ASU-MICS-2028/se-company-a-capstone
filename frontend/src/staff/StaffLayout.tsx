import type { ReactNode } from 'react'
import { api as defaultApi, type TwenApi } from '../api/client'
import { clearSignIn, currentStaff, ROLE_LABEL } from './session'
import './staff.css'
import { BackButton } from '../lib/BackButton'
import queueIcon from './assets/queue.svg'
// The board's own faces, from Liza's Figma: Poppins for text, JetBrains Mono for codes, times and phones.
// Bundled, not loaded from Google, so the board still looks right offline.
import '@fontsource/poppins/400.css'
import '@fontsource/poppins/500.css'
import '@fontsource/poppins/600.css'
import '@fontsource/jetbrains-mono/400.css'
import '@fontsource/jetbrains-mono/700.css'

/**
 * Sign out ends the session on the server if it can, then forgets it here. Offline, it only forgets it here: the
 * server's session then runs out by itself. Taps still waiting to send stay on the laptop for the next sign-in.
 */
async function signOut(api: TwenApi) {
  try {
    await api.logout()
  } catch {
    // offline or already signed out: nothing more to do on the server
  }
  clearSignIn()
  window.location.assign('/staff/sign-in')
}

export function StaffLayout({ children, api = defaultApi }: { children: ReactNode; api?: TwenApi }) {
  // The branch comes with the account, so there is no clinic picker.
  const staff = currentStaff()
  return (
    <div className="staff">
      <a className="skip-link" href="#main">
        Skip to the queue
      </a>
      <nav className="staff-nav" aria-label="Main">
        <BackButton light />
        <span className="staff-nav__logo">Twɛn</span>
        <ul>
          <li>
            <a href="/staff" aria-current="page">
              <img src={queueIcon} width="18" height="18" alt="" />
              Live queue
            </a>
          </li>
        </ul>
        <div className="staff-nav__me">
          {/* A token from a link or the build (before login) has no account to name. */}
          <b>{staff ? ROLE_LABEL[staff.role] : 'Staff'}</b>
          <span>{staff ? `Account: ${staff.id}` : 'Signed in with a link'}</span>
          <button type="button" onClick={() => void signOut(api)}>
            Sign out
          </button>
        </div>
      </nav>
      <main id="main" className="staff-main" tabIndex={-1}>
        {children}
      </main>
    </div>
  )
}
