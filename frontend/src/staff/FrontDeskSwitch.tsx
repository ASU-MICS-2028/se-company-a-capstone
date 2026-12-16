// The one-time switch that makes this laptop the front desk's board (Kobina's choice, 3 Dec).
import { useState } from 'react'
import { isFrontDesk, setFrontDesk } from '../offline/frontDesk'

export function FrontDeskSwitch({ onChange }: { onChange?: (on: boolean) => void }) {
  const [on, setOn] = useState(isFrontDesk)
  return (
    <section className="card device" aria-labelledby="device-title">
      <h2 id="device-title">This laptop</h2>
      <label className="check">
        <input
          type="checkbox"
          checked={on}
          onChange={(e) => {
            setFrontDesk(e.target.checked)
            setOn(isFrontDesk())
            onChange?.(isFrontDesk())
          }}
        />
        This is the front desk
      </label>
      <p className="muted">
        Turn this on once, on the front desk’s laptop only. While that laptop has changes waiting to send, the clinic holds back “come now”
        texts, so patients aren’t called in before the desk is ready.
      </p>
      {on && (
        <p>
          <strong>Keep this laptop plugged in and awake.</strong> If it sleeps or the lid is closed for two minutes, the clinic holds every “come
          now” text until it wakes.
        </p>
      )}
    </section>
  )
}
