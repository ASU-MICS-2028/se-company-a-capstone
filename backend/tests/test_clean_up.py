"""The worker's clean-up (#107): old phones and old idempotency keys go; everything else stays."""

from sqlalchemy import text

from app import worker
from app.db import engine
from tests.test_web import fresh_limits, join  # noqa: F401 - fresh_limits resets the join rate limits per test


def age(ticket_id, days, closed=True):
    """Move a ticket `days` back in time, closed (cancelled) unless told otherwise."""
    with engine.begin() as conn:
        conn.execute(text("""
            update tickets set issued_at = now() - make_interval(days => :d),
              status = case when :closed then 'cancelled' else status end,
              closed_at = case when :closed then now() - make_interval(days => :d) else closed_at end
            where id = :id
        """), {"d": days, "closed": closed, "id": ticket_id})


def phone_of(ticket_id):
    with engine.connect() as conn:
        return conn.execute(text("select phone from tickets where id = :id"), {"id": ticket_id}).scalar_one()


def test_old_closed_tickets_lose_their_phone_and_nothing_else_does(board):
    old = join(board, "+233200000001").json()["id"]
    recent = join(board, "+233200000002").json()["id"]
    active = join(board, "+233200000003").json()["id"]
    age(old, 31)
    age(recent, 29)
    age(active, 31, closed=False)  # still in line (the midnight close never ran): it keeps its phone for the text

    with engine.begin() as conn:
        phones, _ = worker.clean_up(conn)

    assert phones == 1
    assert phone_of(old) is None
    assert phone_of(recent) == "+233200000002"
    assert phone_of(active) == "+233200000003"


def test_idempotency_keys_older_than_a_day_are_deleted(board):
    with engine.begin() as conn:
        conn.execute(text("""
            insert into idempotency_keys (scope, key, request_hash, status_code, created_at) values
              ('web', 'old', decode(repeat('ab', 32), 'hex'), 201, now() - interval '25 hours'),
              ('web', 'new', decode(repeat('cd', 32), 'hex'), 201, now() - interval '23 hours')
        """))
        _, keys = worker.clean_up(conn)
        left = conn.execute(text("select key from idempotency_keys order by key")).scalars().all()
    assert keys == 1
    assert left == ["new"]


def test_a_second_clean_up_finds_nothing(board):
    age(join(board, "+233200000004").json()["id"], 40)
    with engine.begin() as conn:
        assert worker.clean_up(conn) == (1, 0)
        assert worker.clean_up(conn) == (0, 0)
