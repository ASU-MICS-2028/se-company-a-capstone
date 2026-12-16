// New walk-in at the desk, online and offline (decision #77, point 5).
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router'
import { createMockApi } from '../../api/mock'
import { failWhenOffline } from '../../offline/failWhenOffline'
import { setFrontDesk } from '../../offline/frontDesk'
import { memoryStore } from '../../offline/store'
import { QueuePage } from '../QueuePage'

const NOW = Date.parse('2026-11-30T10:00:00Z')
const now = () => NOW

// These run on the front desk's laptop unless a test says otherwise.
beforeEach(() => setFrontDesk(true))
afterEach(() => localStorage.clear())

async function setup() {
  const server = createMockApi({ delayMs: 0, now })
  const net = { up: true }
  const user = userEvent.setup()
  render(
    <MemoryRouter>
      <QueuePage api={failWhenOffline(server, () => net.up)} store={memoryStore()} refreshMs={0} now={now} />
    </MemoryRouter>,
  )
  await screen.findByRole('table')
  return { user, net, server }
}

const row = (code: string) => screen.getByRole('rowheader', { name: new RegExp(code) }).closest('tr')!
const feedback = () => screen.getAllByRole('status').find((el) => el.classList.contains('feedback'))!

describe('new walk-in', () => {
  it('online: the cloud gives the next number, and the patient joins as Arrived', async () => {
    const { user } = await setup()
    await user.click(screen.getByRole('button', { name: 'New walk-in' }))
    const dialog = screen.getByRole('dialog', { name: 'New walk-in' })
    expect(within(dialog).getByLabelText('Phone (optional)')).toHaveFocus()
    await user.click(within(dialog).getByRole('button', { name: 'Issue ticket' }))
    expect(await screen.findByText('B-015 issued. Give the patient this number.', { selector: '.feedback' })).toBeInTheDocument()
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    expect(within(row('B-015')).getByText('Walk-in')).toBeInTheDocument()
    expect(within(row('B-015')).getByText('Arrived')).toBeInTheDocument()
    expect(screen.getByRole('complementary', { name: 'Logged today' })).toHaveTextContent('B-015 issued at the desk.')
  })

  it('offline: the ticket gets B-901 from the reserved block, shown before issuing, and is sent later', async () => {
    const { user, net, server } = await setup()
    net.up = false
    await user.click(screen.getByRole('button', { name: 'New walk-in' }))
    let dialog = screen.getByRole('dialog')
    // The board learns it is offline from the browser or from its next call. Here the test's network
    // switch doesn't touch the browser, so a tap finds out first.
    await user.click(within(dialog).getByRole('button', { name: 'Cancel' }))
    await user.click(screen.getByRole('button', { name: 'Check in B-011' }))
    await user.click(screen.getByRole('button', { name: 'New walk-in' }))
    dialog = screen.getByRole('dialog')
    expect(dialog).toHaveTextContent('Offline: this ticket will be B-901.')
    await user.type(within(dialog).getByLabelText('Phone (optional)'), '024 400 0177')
    await user.click(within(dialog).getByRole('button', { name: 'Issue ticket' }))
    expect(feedback()).toHaveTextContent('B-901 issued. Give the patient this number. Saved on this laptop.')
    expect(within(row('B-901')).getByText('+233 24*****77')).toBeInTheDocument()
    // A screen reader hears the row as "number ending 77", not five stars.
    expect(row('B-901')).toHaveAccessibleName(/number ending 77/)
    expect(row('B-901')).not.toHaveAccessibleName(/\*/)

    net.up = true
    window.dispatchEvent(new Event('online'))
    expect(await screen.findByText('Back online. 2 changes sent.')).toBeInTheDocument()
    expect((await server.getQueue('demo-opd')).tickets.map((t) => t.code)).toContain('B-901')
  })

  it('offline on a laptop that isn’t the front desk: no number is issued, and staff are told where to go', async () => {
    setFrontDesk(false)
    const { user, net, server } = await setup()
    net.up = false
    await user.click(screen.getByRole('button', { name: 'Check in B-011' })) // the board finds out it is offline
    await user.click(screen.getByRole('button', { name: 'New walk-in' }))
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    expect(feedback()).toHaveTextContent('Offline, only the front desk’s laptop can issue walk-in numbers. Send the patient there.')
    net.up = true
    expect((await server.listEvents('demo-opd')).filter((e) => e.type === 'joined')).toHaveLength(0)
  })

  it('checks the form: a bad phone, and waiting away needs a phone and a travel time', async () => {
    const { user } = await setup()
    await user.click(screen.getByRole('button', { name: 'New walk-in' }))
    const dialog = screen.getByRole('dialog')
    await user.type(within(dialog).getByLabelText('Phone (optional)'), '12345')
    await user.click(within(dialog).getByRole('button', { name: 'Issue ticket' }))
    expect(within(dialog).getByRole('alert')).toHaveTextContent('That phone number doesn’t look right.')
    await user.clear(within(dialog).getByLabelText('Phone (optional)'))
    await user.click(within(dialog).getByLabelText('They’ll wait away and come back when texted'))
    await user.click(within(dialog).getByRole('button', { name: 'Issue ticket' }))
    expect(within(dialog).getByRole('alert')).toHaveTextContent('needs a phone')
    await user.type(within(dialog).getByLabelText('Phone (optional)'), '0244000177')
    await user.click(within(dialog).getByRole('button', { name: 'Issue ticket' }))
    expect(within(dialog).getByRole('alert')).toHaveTextContent('Choose how long')
    await user.selectOptions(within(dialog).getByLabelText('Time to get back here'), '15_30')
    await user.click(within(dialog).getByRole('button', { name: 'Issue ticket' }))
    expect(await screen.findByText('B-015 issued. Give the patient this number.', { selector: '.feedback' })).toBeInTheDocument()
    expect(within(row('B-015')).getByText('Booked')).toBeInTheDocument()
  })

  it('closes with Escape and gives focus back to New walk-in', async () => {
    const { user } = await setup()
    const opener = screen.getByRole('button', { name: 'New walk-in' })
    await user.click(opener)
    await user.keyboard('{Escape}')
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    expect(opener).toHaveFocus()
  })

  it('if the connection drops during an online walk-in, says plainly that the number comes later', async () => {
    const { user, net } = await setup()
    net.up = false // the board still thinks it is online
    await user.click(screen.getByRole('button', { name: 'New walk-in' }))
    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Issue ticket' }))
    expect(feedback()).toHaveTextContent('Walk-in saved on this laptop. Its number comes when the connection is back.')
    expect(screen.getByText('New walk-in', { selector: '.ticket' })).toBeInTheDocument()
  })
})
