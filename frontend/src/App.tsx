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
      <h1 className="wordmark">Twɛn</h1>
      <p>
        <Link to="/staff">Open the staff board</Link>
      </p>
      <p>
        <Link to="/join">Open the patient page</Link>
      </p>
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
