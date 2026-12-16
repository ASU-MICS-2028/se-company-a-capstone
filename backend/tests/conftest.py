"""Shared test setup."""

import os
from dataclasses import dataclass
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from app import predictor
from app.db import engine
from app.main import app
from app.seed import add_staff


@pytest.fixture(autouse=True)
def still_clock(monkeypatch):
    """One instant per test for predicted waits, so two reads of a ticket give the same expectedFrom and expectedTo."""
    moment = predictor.now()
    monkeypatch.setattr(predictor, "now", lambda: moment)
    return moment


@pytest.fixture
def database():
    """Skip a test that needs PostgreSQL when none is running on this machine.

    In CI (GitHub sets CI=true) a missing database is a broken pipeline, not a reason to skip,
    so the error is raised and the test fails.
    """
    try:
        with engine.connect():
            pass
    except OperationalError:
        if os.environ.get("CI"):
            raise
        pytest.skip("PostgreSQL is not running (see backend/README.md)")
    return engine


ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


@dataclass
class Board:
    """The staff board, as a test sees it: one clinic, one signed-in nurse."""

    client: TestClient
    token: str
    clinic: str = "demo-opd"

    def add_staff(self, staff_id, clinic_id=None):
        """Another staff user (of this clinic, or a new one). Returns their token."""
        with engine.begin() as conn:
            return add_staff(conn, clinic_id or self.clinic, staff_id)

    def headers(self, key=None, token=None):
        headers = {"Authorization": f"Bearer {token or self.token}"}
        if key:
            headers["Idempotency-Key"] = key
        return headers

    def post(self, path, json=None, key=None, token=None):
        return self.client.post(path, json=json, headers=self.headers(key, token))

    def get(self, path, token=None, **params):
        return self.client.get(path, params=params, headers=self.headers(token=token))

    def desk(self, phone=None, band=None, off_site=False, key=None, token=None, **fields):
        """A desk ticket. Extra fields go in the body: id, code and occurredAt for an offline walk-in (v0.2.1)."""
        body = {"phone": phone, "travelBand": band, "language": "en", "waitOffSite": off_site, **fields}
        return self.post(f"/clinics/{self.clinic}/tickets", body, key=key, token=token)

    def queue(self, **params):
        return self.get(f"/clinics/{self.clinic}/queue", **params).json()["tickets"]

    def events(self, **params):
        return self.get(f"/clinics/{self.clinic}/events", **params).json()["events"]


@pytest.fixture
def board(database):
    """Tables at head and empty, then one clinic (demo-opd, prefix B) and one nurse (staff-ama)."""
    command.upgrade(Config(str(ALEMBIC_INI)), "head")
    with database.begin() as conn:
        conn.execute(text("truncate sms_outbox, board_presence, staff_sessions, service_status, idempotency_keys, events, tickets, ticket_counters, staff_users, clinics"))
        token = add_staff(conn, "demo-opd", "staff-ama")
    return Board(TestClient(app), token)
