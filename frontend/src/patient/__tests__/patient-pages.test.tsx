import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router'
import type { TwenApi } from '../../api/client'
import { createMockApi } from '../../api/mock'
import { ApiError } from '../../api/types'
import { ordinal } from '../../lib/format'
import { JoinPage } from '../JoinPage'
import { TicketPage } from '../TicketPage'

const NOW = Date.parse('2026-11-30T10:00:00Z')
const now = () => NOW

function renderApp(api: TwenApi, path = '/join') {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route path="/join" element={<JoinPage api={api} />} />
        <Route path="/ticket/:ticketId" element={<TicketPage api={api} refreshMs={0} now={now} />} />
      </Routes>
    </MemoryRouter>,
  )
}

async function fillAndSend(user: ReturnType<typeof userEvent.setup>, phone = '024 400 0111') {
  await user.type(screen.getByLabelText('Your phone number'), phone)
  // A short trip, so with the mock's short queue there is still time before leaving.
  await user.click(screen.getByRole('radio', { name: 'Under 15 min' }))
  await user.click(screen.getByRole('checkbox'))
  await user.click(screen.getByRole('button', { name: 'Get my ticket' }))
}

beforeEach(() => {
  try {
    localStorage.clear()
  } catch {
    /* ignore */
  }
})

describe('join page', () => {
  it('has a labelled field for everything it asks, and no health questions', () => {
    renderApp(createMockApi({ delayMs: 0, now }))
    expect(screen.getByLabelText('Your phone number')).toBeInTheDocument()
    expect(screen.getByRole('group', { name: 'How long does it take you to get here?' })).toBeInTheDocument()
    expect(screen.getAllByRole('radio')).toHaveLength(4)
    expect(screen.getByRole('checkbox', { name: /delete it after 30 days/ })).toBeInTheDocument()
    expect(document.body.textContent).not.toMatch(/symptom|pain|sick|illness|reason for visit/i)
  })

  it('explains every missing answer and moves focus to the first one', async () => {
    const user = userEvent.setup()
    renderApp(createMockApi({ delayMs: 0, now }))
    await user.click(screen.getByRole('button', { name: 'Get my ticket' }))
    expect(screen.getByText('Enter a Ghana mobile number, like 024 400 0111.')).toBeInTheDocument()
    expect(screen.getByText('Choose how long it takes you to get here.')).toBeInTheDocument()
    expect(screen.getByText('Tick the box so we can text you about this visit.')).toBeInTheDocument()
    expect(screen.getByLabelText('Your phone number')).toHaveFocus()
    expect(screen.getByLabelText('Your phone number')).toHaveAttribute('aria-invalid', 'true')
  })

  it('gives a ticket and shows when to leave home and the place in line, as on USSD', async () => {
    const user = userEvent.setup()
    renderApp(createMockApi({ delayMs: 0, now }))
    await fillAndSend(user)
    expect(await screen.findByRole('heading', { name: /B-\d{3}/ })).toBeInTheDocument()
    expect(screen.getByText('Leave home around')).toBeInTheDocument()
    expect(screen.getByText(/Based on under 15 min travel/)).toBeInTheDocument()
    expect(screen.getByText('+233 24*****11')).toBeInTheDocument()
    expect(screen.getByText(/^\d+(st|nd|rd|th) in line today$/)).toBeInTheDocument()
  })

  it('is English only: no Twi switch, and texts are asked for in English', async () => {
    const user = userEvent.setup()
    const api = createMockApi({ delayMs: 0, now })
    let sent = ''
    const spy: TwenApi = { ...api, joinFromWeb: (c, input, k) => ((sent = input.language), api.joinFromWeb(c, input, k)) }
    localStorage.setItem('twen.lang', 'tw') // an old choice on this phone must not leak through
    renderApp(spy)
    expect(screen.queryByRole('button', { name: 'Twi' })).toBeNull()
    expect(screen.queryByRole('group', { name: 'Language for your texts' })).toBeNull()
    await fillAndSend(user)
    await screen.findByText('Leave home around')
    expect(sent).toBe('en')
    localStorage.removeItem('twen.lang')
  })

  it('explains a phone that already has a ticket', async () => {
    const user = userEvent.setup()
    const api = createMockApi({ delayMs: 0, now })
    await api.joinFromWeb('demo-opd', { phone: '+233244000111', travelBand: '15_30', language: 'en' })
    renderApp(api)
    await fillAndSend(user)
    expect(await screen.findByRole('alert')).toHaveTextContent('This number is already in the queue. Dial the USSD code and choose Check my ticket.')
  })

  it('retries with the same key after a lost answer, so the patient gets one ticket', async () => {
    const user = userEvent.setup()
    const api = createMockApi({ delayMs: 0, now })
    const keys: (string | undefined)[] = []
    let first = true
    const lossy: TwenApi = {
      ...api,
      joinFromWeb: async (c, input, k) => {
        keys.push(k)
        const t = await api.joinFromWeb(c, input, k)
        if (first) {
          first = false
          throw new TypeError('Failed to fetch')
        }
        return t
      },
    }
    renderApp(lossy)
    await fillAndSend(user)
    expect(await screen.findByRole('alert')).toHaveTextContent('You won’t get two tickets.')
    await user.click(screen.getByRole('button', { name: 'Get my ticket' }))
    expect(await screen.findByText('Leave home around')).toBeInTheDocument()
    expect(keys[0]).toBe(keys[1])
  })

  it('says so when there are too many tries (429)', async () => {
    const user = userEvent.setup()
    const api = createMockApi({ delayMs: 0, now })
    renderApp({ ...api, joinFromWeb: () => Promise.reject(new ApiError({ type: 'about:blank', title: 'Too many', status: 429 })) })
    await fillAndSend(user)
    expect(await screen.findByRole('alert')).toHaveTextContent('Too many tries')
  })

  it('works with the keyboard alone', async () => {
    const user = userEvent.setup()
    renderApp(createMockApi({ delayMs: 0, now }))
    await user.tab() // Back
    expect(screen.getByRole('button', { name: 'Back' })).toHaveFocus()
    await user.tab() // phone
    expect(screen.getByLabelText('Your phone number')).toHaveFocus()
    await user.keyboard('0244000111')
    await user.tab() // radio group
    await user.keyboard('{ArrowRight}')
    expect(screen.getByRole('radio', { name: '15 to 30 min' })).toBeChecked()
    await user.tab() // consent
    await user.keyboard(' ')
    await user.tab()
    expect(screen.getByRole('button', { name: 'Get my ticket' })).toHaveFocus()
    await user.keyboard('{Enter}')
    expect(await screen.findByRole('heading', { name: /B-\d{3}/ })).toBeInTheDocument()
  })
})

describe('join page focus', () => {
  it('when only the consent box is unticked, focuses that box and links its error', async () => {
    const user = userEvent.setup()
    renderApp(createMockApi({ delayMs: 0, now }))
    await user.type(screen.getByLabelText('Your phone number'), '024 400 0111')
    await user.click(screen.getByRole('radio', { name: 'Under 15 min' }))
    await user.click(screen.getByRole('button', { name: 'Get my ticket' }))
    const box = screen.getByRole('checkbox')
    expect(box).toHaveFocus()
    expect(box).toHaveAccessibleDescription('Tick the box so we can text you about this visit.')
  })

  it('when only the travel time is missing, focuses the first choice', async () => {
    const user = userEvent.setup()
    renderApp(createMockApi({ delayMs: 0, now }))
    await user.type(screen.getByLabelText('Your phone number'), '024 400 0111')
    await user.click(screen.getByRole('checkbox'))
    await user.click(screen.getByRole('button', { name: 'Get my ticket' }))
    expect(screen.getByRole('radio', { name: 'Under 15 min' })).toHaveFocus()
  })

  it('focuses the phone field again on a second failed send, with its error read out', async () => {
    const user = userEvent.setup()
    renderApp(createMockApi({ delayMs: 0, now }))
    await user.click(screen.getByRole('button', { name: 'Get my ticket' }))
    await user.click(screen.getByRole('button', { name: 'Get my ticket' }))
    const phone = screen.getByLabelText('Your phone number')
    expect(phone).toHaveFocus()
    expect(phone).toHaveAccessibleDescription(/Enter a Ghana mobile number/)
  })
})

describe('ticket page', () => {
  it('opened from a text-message link, says when to leave from the ticket itself, and stores nothing on the phone', async () => {
    const user = userEvent.setup()
    const api = createMockApi({ delayMs: 0, now })
    const first = renderApp(api)
    await fillAndSend(user)
    expect(await screen.findByText('Leave home around')).toBeInTheDocument()
    first.unmount()
    const t = (await api.getQueue('demo-opd', ['waiting'])).tickets.find((x) => x.channel === 'web' && x.code === 'B-015')!
    renderApp(api, `/ticket/${t.id}`)
    expect(await screen.findByText('Leave home around')).toBeInTheDocument()
    expect(screen.getByText(/Based on under 15 min travel/)).toBeInTheDocument()
    expect(Object.keys(localStorage).filter((k) => k.startsWith('twen.band'))).toEqual([])
  })

  it('stops asking once the ticket is not found', async () => {
    const base = createMockApi({ delayMs: 0, now })
    let calls = 0
    const api: TwenApi = { ...base, getWebTicket: (id) => (calls++, base.getWebTicket(id)) }
    render(
      <MemoryRouter initialEntries={['/ticket/nope']}>
        <Routes>
          <Route path="/ticket/:ticketId" element={<TicketPage api={api} refreshMs={20} now={now} />} />
        </Routes>
      </MemoryRouter>,
    )
    await screen.findByRole('heading', { name: 'We can’t find this ticket' })
    // No text carries a link, so the page points to the USSD menu (Liza's proposal 2a).
    expect(screen.getByRole('alert')).toHaveTextContent('dial *920*260# and choose 2')
    expect(screen.getByRole('alert')).not.toHaveTextContent('link')
    await new Promise((r) => setTimeout(r, 120))
    expect(calls).toBe(1)
  })

  it('announces the card when it changes, not the refresh time', async () => {
    const api = createMockApi({ delayMs: 0, now })
    const t = await api.joinFromWeb('demo-opd', { phone: '+233244000111', travelBand: 'under_15', language: 'en' })
    renderApp(api, `/ticket/${t.id}?band=under_15`)
    const card = await screen.findByText('Leave home around')
    expect(card.closest('[aria-live="polite"]')).not.toBeNull()
    expect(screen.queryByRole('status')).toBeNull()
  })

  it('says tomorrow under the leave-home time when the expected range starts tomorrow (Eric, 10 Dec)', async () => {
    const api = createMockApi({ delayMs: 0, now })
    const t = await api.joinFromWeb('demo-opd', { phone: '+233244000111', travelBand: 'under_15', language: 'en' })
    const at = (iso: string) => ({ ...t, predictedWait: { ...t.predictedWait!, expectedFrom: iso, expectedTo: iso } })
    const tomorrow: TwenApi = { ...api, getWebTicket: async () => at('2026-12-01T07:30:00Z') }
    const first = renderApp(tomorrow, `/ticket/${t.id}?band=under_15`)
    expect(await screen.findByText('Leave home around')).toBeInTheDocument()
    expect(screen.getByText('07:15')).toBeInTheDocument()
    expect(screen.getByText('Tomorrow')).toBeInTheDocument()
    expect(screen.getByText('07:30 to 07:30 tomorrow')).toBeInTheDocument()
    first.unmount()

    const today: TwenApi = { ...api, getWebTicket: async () => at('2026-11-30T11:30:00Z') }
    renderApp(today, `/ticket/${t.id}?band=under_15`)
    expect(await screen.findByText('11:15')).toBeInTheDocument()
    expect(screen.queryByText('Tomorrow')).not.toBeInTheDocument()
    expect(screen.getByText('11:30 to 11:30')).toBeInTheDocument()
  })

  it('follows the ticket through the visit', async () => {
    const api = createMockApi({ delayMs: 0, now })
    const t = await api.joinFromWeb('demo-opd', { phone: '+233244000111', travelBand: 'under_15', language: 'en' })
    const { unmount } = renderApp(api, `/ticket/${t.id}?band=under_15`)
    expect(await screen.findByText('Leave home around')).toBeInTheDocument()
    unmount()

    await api.markArrived(t.id)
    const second = renderApp(api, `/ticket/${t.id}?band=under_15`)
    expect(await screen.findByText('You’re checked in')).toBeInTheDocument()
    second.unmount()

    // Call everyone ahead who has arrived, until this ticket is called.
    while ((await api.getWebTicket(t.id)).status !== 'called') await api.callNext('demo-opd')
    renderApp(api, `/ticket/${t.id}`)
    expect(await screen.findByText('Go to the desk now')).toBeInTheDocument()
    // Once called, the contract sends no position, so no place in line is shown.
    expect(screen.queryByText(/in line today$/)).toBeNull()
  })

  it('shows the exact place the API sends, worded as on USSD', async () => {
    const api = createMockApi({ delayMs: 0, now })
    const t = await api.joinFromWeb('demo-opd', { phone: '+233244000111', travelBand: 'under_15', language: 'en' })
    const { position } = await api.getWebTicket(t.id)
    renderApp(api, `/ticket/${t.id}`)
    expect(await screen.findByText(`${ordinal(position!)} in line today`)).toBeInTheDocument()
  })

  it('says leave soon, not leave now, when the trip is longer than the wait but no text has gone out', async () => {
    const api = createMockApi({ delayMs: 0, now })
    const t = await api.joinFromWeb('demo-opd', { phone: '+233244000111', travelBand: 'over_60', language: 'en' })
    renderApp(api, `/ticket/${t.id}?band=over_60`)
    expect(await screen.findByText('Leave soon')).toBeInTheDocument()
    expect(screen.queryByText('Leave now')).not.toBeInTheDocument()
  })

  it('says leave now once the text has gone out, with the hold time', async () => {
    const api = createMockApi({ delayMs: 0, now })
    const notified = (await api.getQueue('demo-opd', ['notified'])).tickets.find((t) => t.channel === 'web')!
    renderApp(api, `/ticket/${notified.id}`)
    expect(await screen.findByText('Leave now')).toBeInTheDocument()
    expect(screen.getByText(/We hold your place until/)).toBeInTheDocument()
  })

  it('shows a plain message for an unknown or non-web ticket', async () => {
    renderApp(createMockApi({ delayMs: 0, now }), '/ticket/nope')
    expect(await screen.findByRole('heading', { name: 'We can’t find this ticket' })).toBeInTheDocument()
  })

  it('without a wait estimate yet, still tells the patient they are in the queue', async () => {
    const base = createMockApi({ delayMs: 0, now })
    const t = await base.joinFromWeb('demo-opd', { phone: '+233244000111', travelBand: '30_60', language: 'en' })
    const api: TwenApi = { ...base, getWebTicket: async (id) => ({ ...(await base.getWebTicket(id)), predictedWait: null }) }
    renderApp(api, `/ticket/${t.id}`)
    expect(await screen.findByText('You’re in the queue')).toBeInTheDocument()
  })

  it('shows Missed with what to do next', async () => {
    const api = createMockApi({ delayMs: 0, now })
    const t = (await api.getQueue('demo-opd', ['notified'])).tickets.find((x) => x.channel === 'web')!
    await api.markNoShow(t.id)
    renderApp(api, `/ticket/${t.id}`)
    expect(await screen.findByText('You missed your turn')).toBeInTheDocument()
    expect(screen.getByText(/ask at the front desk/)).toBeInTheDocument()
  })

  it('keeps the last ticket when a refresh fails, and says so', async () => {
    const api = createMockApi({ delayMs: 0, now })
    const t = await api.joinFromWeb('demo-opd', { phone: '+233244000111', travelBand: 'under_15', language: 'en' })
    let calls = 0
    const flaky: TwenApi = { ...api, getWebTicket: (id) => (++calls > 1 ? Promise.reject(new TypeError('offline')) : api.getWebTicket(id)) }
    render(
      <MemoryRouter initialEntries={[`/ticket/${t.id}?band=under_15`]}>
        <Routes>
          <Route path="/ticket/:ticketId" element={<TicketPage api={flaky} refreshMs={30} now={now} />} />
        </Routes>
      </MemoryRouter>,
    )
    expect(await screen.findByText(/No connection. Showing your ticket from/)).toBeInTheDocument()
    expect(screen.getByText('Leave home around')).toBeInTheDocument()
  })
})

describe('Cancel my ticket (v0.2.7)', () => {
  it('asks first, keeps the place on "Keep my place", and cancels on "Yes, cancel"', async () => {
    const user = userEvent.setup()
    const api = createMockApi({ delayMs: 0, now })
    const t = await api.joinFromWeb('demo-opd', { phone: '+233244000111', travelBand: 'under_15', language: 'en' })
    renderApp(api, `/ticket/${t.id}`)
    await user.click(await screen.findByRole('button', { name: 'Cancel my ticket' }))
    const dialog = screen.getByRole('alertdialog', { name: `Cancel ticket ${t.code}?` })
    expect(screen.getByRole('button', { name: 'Keep my place' })).toHaveFocus()
    await user.click(screen.getByRole('button', { name: 'Keep my place' }))
    expect(dialog).not.toBeInTheDocument()
    expect((await api.getWebTicket(t.id)).status).toBe('waiting')
    await user.click(screen.getByRole('button', { name: 'Cancel my ticket' }))
    await user.click(screen.getByRole('button', { name: 'Yes, cancel' }))
    expect(await screen.findByText('This ticket was cancelled')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Cancel my ticket' })).toBeNull()
    expect((await api.getWebTicket(t.id)).status).toBe('cancelled')
  })

  it('says to ask at the desk if staff checked the patient in first', async () => {
    const user = userEvent.setup()
    const api = createMockApi({ delayMs: 0, now })
    const t = await api.joinFromWeb('demo-opd', { phone: '+233244000111', travelBand: 'under_15', language: 'en' })
    renderApp(api, `/ticket/${t.id}`)
    await user.click(await screen.findByRole('button', { name: 'Cancel my ticket' }))
    await api.markArrived(t.id) // the nurse taps check-in while the patient is deciding
    await user.click(screen.getByRole('button', { name: 'Yes, cancel' }))
    expect(await screen.findByText(/Please ask at the front desk/)).toBeInTheDocument()
    expect(await screen.findByText('You’re checked in')).toBeInTheDocument()
    expect((await api.getWebTicket(t.id)).status).toBe('arrived')
  })
})
