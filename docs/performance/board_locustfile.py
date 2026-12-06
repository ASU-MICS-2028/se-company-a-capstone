"""#18: the staff board's own polling, added to the team's load test (docs/quality/locustfile.py).

The board reads the clinic, the whole day's queue and the events after the last one it has, every few seconds,
on every open laptop (frontend/src/offline/sync.ts). The team's load test covers the writes; this adds the reads,
so the run is the whole system as the demo uses it. Run both files together:

    TWEN_LOAD_CLINICS="load-1:<token>,load-2:<token>" \
      locust -f docs/quality/locustfile.py,docs/performance/board_locustfile.py \
      --host http://localhost:8000 --headless -u 24 -r 6 -t 60s --csv results/integrated

Procedure and results: docs/performance/2026-12-06-integrated-load-test.md. Tokens are never committed.
"""

import itertools
import os

from locust import HttpUser, between, task

CLINICS = [pair.split(":", 1) for pair in os.environ["TWEN_LOAD_CLINICS"].split(",")]
_next_clinic = itertools.cycle(CLINICS)
ALL_STATUSES = "waiting,notified,arrived,called,seen,no_show,cancelled"  # what the board asks for


class Board(HttpUser):
    """One open staff board: a refresh of the queue, then the event poll, as the board does it."""

    weight = 1
    wait_time = between(2, 4)

    def on_start(self):
        self.clinic, token = next(_next_clinic)
        self.auth = {"Authorization": f"Bearer {token}"}
        self.after = 0

    @task
    def poll(self):
        self.client.get(f"/clinics/{self.clinic}", headers=self.auth, name="getClinic")
        self.client.get(f"/clinics/{self.clinic}/queue?status={ALL_STATUSES}", headers=self.auth, name="getQueue")
        r = self.client.get(f"/clinics/{self.clinic}/events?after={self.after}&pending=0", headers=self.auth,
                            name="listEvents")
        if r.status_code == 200 and r.json()["events"]:
            self.after = r.json()["events"][-1]["seq"]
