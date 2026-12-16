import { useId, useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router'
import { api as defaultApi, type TwenApi } from '../api/client'
import { ApiError } from '../api/types'
import { saveSignIn } from './session'
import './staff.css'
import { BackButton } from '../lib/BackButton'
import { Loader } from '../lib/Loader'

/** Staff sign in with their role's account (#91; Figma "Sign in" and its wrong-password state). */
export function SignInPage({ api = defaultApi }: { api?: TwenApi }) {
  const navigate = useNavigate()
  const ids = { error: useId() }
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<{ text: string; wrongPassword: boolean } | null>(null)
  const [busy, setBusy] = useState(false)

  const submit = async (e: FormEvent) => {
    e.preventDefault()
    if (busy) return
    if (!username.trim() || !password) return setError({ text: 'Enter the account and the password.', wrongPassword: false })
    setBusy(true)
    setError(null)
    try {
      saveSignIn(await api.login(username, password))
      navigate('/staff', { replace: true })
    } catch (e) {
      setBusy(false)
      if (e instanceof ApiError && e.status === 401) setError({ text: 'That didn’t work. Check the account and password.', wrongPassword: true })
      else if (e instanceof ApiError && e.status === 429) setError({ text: 'Too many tries. Wait a minute, then try again.', wrongPassword: false })
      else if (e instanceof ApiError) setError({ text: `That didn’t work. ${e.message}`, wrongPassword: false })
      else setError({ text: 'No connection. Signing in needs the internet. A board that is already signed in keeps working offline.', wrongPassword: false })
    }
  }

  return (
    <div className="sign-in">
      <div className="sign-in__brand" aria-hidden="true">
        Twɛn
      </div>
      <main className="sign-in__main">
        <div className="sign-in__col">
        <BackButton />
        <form className="card sign-in__card form" onSubmit={(e) => void submit(e)} noValidate>
          <h1>Sign in</h1>
          <p className="muted">Use your role’s account: nurse, records or administrator.</p>
          <label>
            Account
            <input type="text" name="username" autoComplete="username" autoCapitalize="none" spellCheck={false} value={username} onChange={(e) => setUsername(e.target.value)} />
          </label>
          <label>
            Password
            <input
              type="password"
              name="password"
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              aria-invalid={error?.wrongPassword || undefined}
              aria-describedby={error ? ids.error : undefined}
            />
          </label>
          {error && (
            <p id={ids.error} role="alert" className="sign-in__error">
              {error.text}
            </p>
          )}
          <button type="submit" className="btn btn--primary btn--big" aria-disabled={busy}>
            {busy ? (
              <>
                <Loader inline />
                Signing in…
              </>
            ) : (
              'Sign in'
            )}
          </button>
        </form>
        </div>
      </main>
    </div>
  )
}
