import { expect, test } from '@playwright/test'
import { isTwenHealth } from '../../lib/stack'

test('only our own /health body counts: another app on the port answering 200 does not', () => {
  expect(isTwenHealth({ status: 'ok', database: 'ok' })).toBe(true)
  expect(isTwenHealth({ status: 'ok', database: 'down' })).toBe(false)
  expect(isTwenHealth({ status: 'UP' })).toBe(false)
  expect(isTwenHealth(null)).toBe(false)
  expect(isTwenHealth('ok')).toBe(false)
})
