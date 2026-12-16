import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router'
import { AppRoutes } from '../../App'
import { STAFF_PROFILE_KEY, STAFF_TOKEN_KEY, type TwenApi } from '../../api/client'
import { createMockApi } from '../../api/mock'
import { QueuePage } from '../QueuePage'
import { saveSignIn } from '../session'
import { SignInPage } from '../SignInPage'

const NOW = Date.parse('2026-11-30T10:00:00Z')
const now = () => NOW

afterEach(() => localStorage.clear())

function renderSignIn(api: TwenApi = createMockApi({ delayMs: 0, now })) {
  return render(
    <MemoryRouter initialEntries={['/staff/sign-in']}>
      <Routes>
        <Route path="/staff/sign-in" element={<SignInPage api={api} />} />
        <Route path="/staff" element={<h1>The board</h1>} />
      </Routes>
    </MemoryRouter>,
  )
}

async function signInAs(role: 'nurse' | 'records' | 'admin') {
  saveSignIn(await createMockApi({ delayMs: 0, now }).login(role, role))
}

function renderBoard(api: TwenApi = createMockApi({ delayMs: 0, now })) {
  return render(
    <MemoryRouter>
      <QueuePage api={api} refreshMs={0} now={now} />
    </MemoryRouter>,
  )
}

describe('sign in (#91)', () => {
  it('a good sign-in saves the token and the account, then opens the board', async () => {
    const user = userEvent.setup()
    renderSignIn()
    await user.type(screen.getByLabelText('Account'), 'nurse')
    await user.type(screen.getByLabelText('Password'), 'nurse') // the mock's password is the account's name
    await user.click(screen.getByRole('button', { name: 'Sign in' }))
    expect(await screen.findByRole('heading', { name: 'The board' })).toBeInTheDocument()
    expect(localStorage.getItem(STAFF_TOKEN_KEY)).toBe('mock-nurse')
    expect(JSON.parse(localStorage.getItem(STAFF_PROFILE_KEY)!)).toMatchObject({ id: 'nurse', role: 'nurse' })
  })

  it('a wrong password says so under the password and keeps the page', async () => {
    const user = userEvent.setup()
    renderSignIn()
    await user.type(screen.getByLabelText('Account'), 'nurse')
    await user.type(screen.getByLabelText('Password'), 'wrong')
    await user.click(screen.getByRole('button', { name: 'Sign in' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('That didn’t work. Check the account and password.')
    expect(screen.getByLabelText('Password')).toHaveAttribute('aria-invalid', 'true')
    expect(localStorage.getItem(STAFF_TOKEN_KEY)).toBeNull()
  })

  it('with no connection it says a signed-in board still works offline', async () => {
    const user = userEvent.setup()
    const api = { ...createMockApi({ delayMs: 0, now }), login: () => Promise.reject(new TypeError('Failed to fetch')) }
    renderSignIn(api)
    await user.type(screen.getByLabelText('Account'), 'nurse')
    await user.type(screen.getByLabelText('Password'), 'nurse')
    await user.click(screen.getByRole('button', { name: 'Sign in' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('keeps working offline')
  })

  it('on the real API, the board asks for sign-in when this laptop has no token, and opens when it has one', () => {
    vi.stubEnv('VITE_API_BASE_URL', '/api')
    const first = render(
      <MemoryRouter initialEntries={['/staff']}>
        <AppRoutes />
      </MemoryRouter>,
    )
    expect(screen.getByRole('heading', { name: 'Sign in' })).toBeInTheDocument()
    first.unmount()
    localStorage.setItem(STAFF_TOKEN_KEY, 'a-token-from-before-login')
    render(
      <MemoryRouter initialEntries={['/staff']}>
        <AppRoutes />
      </MemoryRouter>,
    )
    expect(screen.getByRole('heading', { name: 'Today’s queue' })).toBeInTheDocument()
    vi.unstubAllEnvs()
  })

  it('the sidebar names the signed-in role, or a link token when there is no account', async () => {
    await signInAs('records')
    const records = renderBoard()
    await screen.findByRole('table')
    const nav = screen.getByRole('navigation', { name: 'Main' })
    expect(nav).toHaveTextContent('Records')
    expect(nav).toHaveTextContent('Account: records')
    expect(nav).not.toHaveTextContent('Ama B.')
    records.unmount()
    localStorage.clear()
    localStorage.setItem(STAFF_TOKEN_KEY, 'a-token-from-before-login')
    renderBoard()
    await screen.findByRole('table')
    expect(screen.getByRole('navigation', { name: 'Main' })).toHaveTextContent('Signed in with a link')
  })

  it('records sees no call, move-up or service buttons; the nurse does', async () => {
    await signInAs('records')
    const records = renderBoard()
    await screen.findByRole('table')
    expect(screen.queryByRole('button', { name: 'Call next patient' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Change today’s service' })).toBeNull()
    expect(screen.queryByRole('button', { name: /^Move up/ })).toBeNull()
    expect(screen.getByRole('button', { name: 'New walk-in' })).toBeInTheDocument()
    expect(screen.getAllByRole('button', { name: /^Check in/ }).length).toBeGreaterThan(0)
    records.unmount()
    await signInAs('nurse')
    renderBoard()
    await screen.findByRole('table')
    expect(screen.getByRole('button', { name: 'Call next patient' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Change today’s service' })).toBeInTheDocument()
  })
})

describe('today’s service (#54)', () => {
  it('the nurse sets the prescriber away with a note, and the board and the log show it', async () => {
    const user = userEvent.setup()
    await signInAs('nurse')
    renderBoard()
    await screen.findByRole('table')
    expect(screen.getByText('Prescriber in today')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Change today’s service' }))
    const dialog = screen.getByRole('dialog', { name: 'Today’s service' })
    await user.click(within(dialog).getByRole('switch', { name: 'Prescriber in today' }))
    await user.type(within(dialog).getByLabelText(/Note for patients/), 'Nurses are in.')
    expect(dialog).toHaveTextContent('Doctor away today. Nurses are in.')
    await user.click(within(dialog).getByRole('button', { name: 'Save' }))
    expect(await screen.findByText('Prescriber away today')).toBeInTheDocument()
    expect(screen.queryByRole('dialog')).toBeNull()
    expect(await screen.findByText(/Today’s service: prescriber away\. Note: Nurses are in\./)).toBeInTheDocument()
  })

  it('offline, it says the change needs the connection and keeps the dialog open', async () => {
    const user = userEvent.setup()
    const api = { ...createMockApi({ delayMs: 0, now }), setServiceStatus: () => Promise.reject(new TypeError('Failed to fetch')) }
    renderBoard(api)
    await screen.findByRole('table')
    await user.click(screen.getByRole('button', { name: 'Change today’s service' }))
    await user.click(screen.getByRole('button', { name: 'Save' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('needs the internet')
    expect(screen.getByRole('dialog')).toBeInTheDocument()
  })
})
