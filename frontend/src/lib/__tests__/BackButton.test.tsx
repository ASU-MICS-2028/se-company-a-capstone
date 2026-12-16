import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, it, vi } from 'vitest'
import { BackButton } from '../BackButton'

afterEach(() => vi.restoreAllMocks())

it('goes back when the app has a page before this one', async () => {
  window.history.replaceState({ idx: 1 }, '')
  const back = vi.spyOn(window.history, 'back').mockImplementation(() => {})
  render(<BackButton />)
  await userEvent.click(screen.getByRole('button', { name: 'Back' }))
  expect(back).toHaveBeenCalled()
})

it('opened straight from a link, goes to the fallback page instead of leaving the app', async () => {
  window.history.replaceState({ idx: 0 }, '')
  const assign = vi.fn()
  vi.spyOn(window, 'location', 'get').mockReturnValue({ ...window.location, assign })
  render(<BackButton fallback="/" />)
  await userEvent.click(screen.getByRole('button', { name: 'Back' }))
  expect(assign).toHaveBeenCalledWith('/')
})
