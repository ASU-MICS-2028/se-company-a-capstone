/**
 * A masked phone number ("+233 24*****11") that a screen reader says as "number ending 11",
 * instead of reading out every star (Liza's accessibility notes, #6).
 */
export function MaskedPhone({ masked }: { masked: string }) {
  return (
    <>
      <span aria-hidden="true">{masked}</span>
      <span className="visually-hidden">number ending {masked.slice(-2)}</span>
    </>
  )
}
