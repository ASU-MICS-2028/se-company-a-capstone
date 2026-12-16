import { BrowserRouter, Link, Navigate, Route, Routes } from 'react-router'
import { JoinPage } from './patient/JoinPage'
import { TicketPage } from './patient/TicketPage'
import { QueuePage } from './staff/QueuePage'
import { needsSignIn } from './staff/session'
import { SignInPage } from './staff/SignInPage'
import './App.css'

export function Start() {
  return (
    <main className="start">
      <header className="start__brand">
        <h1 className="wordmark">Twɛn</h1>
        <p className="start__tagline">Wait at home, not on the clinic bench.</p>
      </header>
      <nav className="start__choices" aria-label="Who are you?">
        <Link className="start__choice start__choice--primary" to="/join">
          <span className="start__who">I am a patient</span>
          <span className="start__what">Join today's queue</span>
        </Link>
        <Link className="start__choice" to="/staff">
          <span className="start__who">I work at the clinic</span>
          <span className="start__what">Open the staff board</span>
        </Link>
      </nav>
      <p className="start__foot">No smartphone? The front desk can give you a ticket.</p>
    </main>
  )
}

/**
 * No token on this laptop: sign in first. With one, the board opens, offline too (#91). A component, so the
 * check runs on each visit, not once when the routes were first drawn.
 */
function StaffBoard() {
  return needsSignIn() ? <Navigate to="/staff/sign-in" replace /> : <QueuePage />
}

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Start />} />
      <Route path="/staff" element={<StaffBoard />} />
      <Route path="/staff/sign-in" element={<SignInPage />} />
      <Route path="/join" element={<JoinPage />} />
      <Route path="/ticket/:ticketId" element={<TicketPage />} />
    </Routes>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  )
}
