"""Load test for the two busiest writes: a patient joining from the web, and staff calling the next patient.

Procedure and results: docs/quality/availability-and-reliability.md, "Measured figures".

    TWEN_LOAD_CLINICS="load-1:<token>,load-2:<token>" \
      locust -f docs/quality/locustfile.py --host http://localhost:8000 \
      --headless -u 20 -r 5 -t 60s --csv results/load

Each clinic needs its own staff token from `python -m app.seed` (backend/README.md). Tokens are never committed.
Raise the web limits for the run (TWEN_WEB_* in backend/README.md), or the per-address limit answers 429 by design.
"""

import itertools
import os
import random
import uuid

from locust import HttpUser, between, task

CLINICS = [pair.split(":", 1) for pair in os.environ["TWEN_LOAD_CLINICS"].split(",")]
_next_clinic = itertools.cycle(CLINICS)


def key() -> dict:
    return {"Idempotency-Key": str(uuid.uuid4())}


class Patient(HttpUser):
    """Joins from the web page, then reads the ticket once, as the status page does."""

    weight = 3
    wait_time = between(0.5, 1.5)

    def on_start(self):
        self.clinic, _ = next(_next_clinic)

    @task
    def join(self):
        phone = "+23320" + f"{random.randrange(10**7):07d}"  # synthetic, never a real subscriber list
        body = {"phone": phone, "travelBand": "15_30", "language": "en"}
        with self.client.post(f"/clinics/{self.clinic}/web-tickets", json=body, headers=key(),
                              name="joinFromWeb", catch_response=True) as r:
            if r.status_code == 409:  # same random phone drawn twice: correct refusal, not a failure
                r.success()
                return
            if r.status_code != 201:
                r.failure(f"{r.status_code}")
                return
            ticket = r.json()["id"]
        self.client.get(f"/web-tickets/{ticket}", name="getWebTicket")


class Staff(HttpUser):
    """A desk ticket for a patient who is here, then call-next and seen: one consultation."""

    weight = 1
    wait_time = between(0.5, 1.5)

    def on_start(self):
        self.clinic, token = next(_next_clinic)
        self.auth = {"Authorization": f"Bearer {token}"}

    @task
    def consult(self):
        self.client.post(f"/clinics/{self.clinic}/tickets", json={"language": "en"},
                         headers=self.auth | key(), name="createTicket")
        r = self.client.post(f"/clinics/{self.clinic}/queue/call-next", headers=self.auth | key(), name="callNext")
        if r.status_code == 200 and r.content:
            self.client.post(f"/tickets/{r.json()['id']}/seen", headers=self.auth | key(), name="markSeen")
