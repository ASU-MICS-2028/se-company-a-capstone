import { spokenPhone } from './format'

/**
 * A masked phone number: the stars for the eye, words for a screen reader.
 * Screen readers read "+233 24*****11" symbol by symbol, so the stars are hidden from them
 * and they hear "number ending 11" instead (Liza's accessibility proposal 1, ACC05).
 */
export function MaskedPhone({ masked, className }: { masked: string; className?: string }) {
  return (
    <span className={className}>
      <span aria-hidden="true">{masked}</span>
      <span className="visually-hidden">{spokenPhone(masked)}</span>
    </span>
  )
}
