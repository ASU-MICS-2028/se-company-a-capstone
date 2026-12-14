import { describe, expect, it } from 'vitest'
import { ordinal } from '../format'

// Must match the backend's `ordinal` in backend/app/ussd_api.py, so web and USSD read the same.
describe('ordinal', () => {
  it.each([
    [1, '1st'], [2, '2nd'], [3, '3rd'], [4, '4th'], [10, '10th'],
    [11, '11th'], [12, '12th'], [13, '13th'], [21, '21st'], [22, '22nd'], [23, '23rd'],
    [101, '101st'], [111, '111th'], [112, '112th'], [113, '113th'], [121, '121st'],
  ])('%i is %s', (n, word) => expect(ordinal(n)).toBe(word))
})
