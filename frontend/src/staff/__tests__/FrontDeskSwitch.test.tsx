// The one-time switch that makes this laptop the front desk's board.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { isFrontDesk } from '../../offline/frontDesk'
import { FrontDeskSwitch } from '../FrontDeskSwitch'

afterEach(() => localStorage.clear())

it('is off until staff turn it on, and stays on after a reload', async () => {
  const user = userEvent.setup()
  const { unmount } = render(<FrontDeskSwitch />)
  const box = screen.getByRole('checkbox', { name: 'This is the front desk' })
  expect(box).not.toBeChecked()
  await user.click(box)
  expect(isFrontDesk()).toBe(true)
  unmount()
  render(<FrontDeskSwitch />) // the page loads again
  expect(screen.getByRole('checkbox', { name: 'This is the front desk' })).toBeChecked()
  await user.click(screen.getByRole('checkbox', { name: 'This is the front desk' }))
  expect(isFrontDesk()).toBe(false)
})

it('stays off, without breaking the board, where the browser blocks storage', () => {
  const get = vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => {
    throw new DOMException('blocked', 'SecurityError')
  })
  render(<FrontDeskSwitch />)
  expect(screen.getByRole('checkbox', { name: 'This is the front desk' })).not.toBeChecked()
  get.mockRestore()
})

it('once on, tells staff to keep the laptop plugged in and awake (Eric, 10 Dec)', async () => {
  const user = userEvent.setup()
  render(<FrontDeskSwitch />)
  expect(screen.queryByText('Keep this laptop plugged in and awake.')).not.toBeInTheDocument()
  await user.click(screen.getByRole('checkbox', { name: 'This is the front desk' }))
  expect(screen.getByText('Keep this laptop plugged in and awake.')).toBeInTheDocument()
})
