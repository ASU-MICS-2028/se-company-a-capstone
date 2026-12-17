// What staff see when the connection drops and comes back (decision PR #77).
import { act, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router'
import type { TwenApi } from '../../api/client'
import { createMockApi } from '../../api/mock'
import { ApiError } from '../../api/types'
import { failWhenOffline } from '../../offline/failWhenOffline'
import { memoryStore } from '../../offline/store'
import { QueuePage } from '../QueuePage'

const NOW = Date.parse('2026-11-30T10:00:00Z')
const now = () => NOW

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
const log = () => screen.getByRole('complementary', { name: 'Logged today' })
const feedback = () => screen.getAllByRole('status').find((el) => el.classList.contains('feedback'))!
const bar = () => screen.getAllByRole('status').find((el) => el.classList.contains('sync-bar'))!
const backOnline = () => act(async () => void window.dispatchEvent(new Event('online')))

describe('offline staff board', () => {
  it('when the login runs out, keeps the tap and asks staff to sign in again', async () => {
    const server = createMockApi({ delayMs: 0, now })
    const expired: TwenApi = {
      ...server,
      markArrived: () => Promise.reject(new ApiError({ type: 'about:blank', title: 'Unauthorized', status: 401, detail: 'Sign in again.' })),
    }
    const user = userEvent.setup()
    render(
      <MemoryRouter>
        <QueuePage api={expired} store={memoryStore()} refreshMs={0} now={now} />
      </MemoryRouter>,
    )
    await screen.findByRole('table')
    await user.click(screen.getByRole('button', { name: 'Check in B-011' }))
    expect(feedback()).toHaveTextContent('B-011 checked in. Saved on this laptop. It will be sent when you sign in again.')
    expect(bar()).toHaveTextContent('Signed out. Sign in again to send 1 change. They are saved on this laptop.')
    expect(screen.queryByRole('heading', { name: /Couldn’t apply/ })).not.toBeInTheDocument()
  })

  it('keeps working offline, shows what is waiting, and sends it when the connection is back', async () => {
    const { user, net, server } = await setup()
    expect(bar()).toBeEmptyDOMElement()

    net.up = false
    await user.click(screen.getByRole('button', { name: 'Check in B-011' }))
    expect(feedback()).toHaveTextContent('B-011 checked in. Saved on this laptop. It will be sent when the connection is back.')
    expect(within(row('B-011')).getByText('Arrived')).toBeInTheDocument()
    expect(bar()).toHaveTextContent('Offline since 10:00. You can keep working: changes are saved on this laptop. 1 change waiting to send.')
    expect(within(log()).getByRole('list', { name: 'Waiting to send' })).toHaveTextContent('B-011 checked in. Not sent yet')

    await user.click(screen.getByRole('button', { name: 'Call next patient' }))
    expect(feedback()).toHaveTextContent('B-006 called to the desk. Saved on this laptop.')
    expect(bar()).toHaveTextContent('2 changes waiting to send.')

    net.up = true
    await backOnline()
    expect(await screen.findByText('Back online. 2 changes sent.')).toBeInTheDocument()
    expect(within(log()).queryByRole('list', { name: 'Waiting to send' })).not.toBeInTheDocument()
    expect(log()).toHaveTextContent('B-011 checked in. By Ama B.')
    expect(log()).toHaveTextContent('B-006 called to the desk. By Ama B.')
    const events = await server.listEvents('demo-opd')
    expect(events.map((e) => e.type)).toEqual(['arrived', 'called'])
  })

  it('says it is offline as soon as the browser loses the connection, without waiting for a refresh', async () => {
    const { net } = await setup() // refreshMs 0: no timer, so only the offline event can show it
    expect(bar()).toBeEmptyDOMElement()
    net.up = false
    await act(async () => void window.dispatchEvent(new Event('offline')))
    expect(bar()).toHaveTextContent('Offline since 10:00.')
  })

  it('says who called each patient at a desk, so two rooms on one board can tell theirs apart', async () => {
    const { user } = await setup()
    await user.click(screen.getByRole('button', { name: 'Call next patient' }))
    expect(await within(row('B-006')).findByText('Called by Ama B.')).toBeInTheDocument()
  })

  it('lists an action that no longer fits after the outage, until staff mark it sorted', async () => {
    const { user, net, server } = await setup()
    net.up = false
    await user.click(screen.getByRole('button', { name: 'Check in B-011' }))
    // During the outage, B-011 cancels by USSD in the cloud.
    const b011 = (await server.getQueue('demo-opd')).tickets.find((t) => t.code === 'B-011')!
    await server.cancelTicket(b011.id)

    net.up = true
    await backOnline()
    const list = await screen.findByRole('region', { name: 'Couldn’t apply after the outage' })
    expect(list).toHaveTextContent("B-011 checked in. Ticket B-011 is 'cancelled'; cannot check in.")
    await user.click(within(list).getByRole('button', { name: 'Sorted: B-011 checked in.' }))
    expect(screen.queryByRole('region', { name: 'Couldn’t apply after the outage' })).not.toBeInTheDocument()
  })

  it('says plainly when there is no connection and nothing saved yet', async () => {
    const server = createMockApi({ delayMs: 0, now })
    render(
      <MemoryRouter>
        <QueuePage api={failWhenOffline(server, () => false)} store={memoryStore()} refreshMs={0} now={now} />
      </MemoryRouter>,
    )
    expect(await screen.findByRole('alert')).toHaveTextContent('There is no connection, and this laptop has no saved copy of today’s queue yet.')
  })
})
