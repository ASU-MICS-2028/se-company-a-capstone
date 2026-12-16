import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { MaskedPhone } from '../MaskedPhone'

describe('MaskedPhone', () => {
  it('gives screen readers the last two digits, not the stars', () => {
    const { container } = render(<MaskedPhone masked="+233 24*****11" />)
    expect(screen.getByText('number ending 11')).toBeTruthy()
    expect(container.querySelector('[aria-hidden="true"]')?.textContent).toBe('+233 24*****11')
  })
})
