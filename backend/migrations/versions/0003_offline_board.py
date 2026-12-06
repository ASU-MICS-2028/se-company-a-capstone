"""The offline staff board (#76, contract v0.2.1).

- The cloud's counter stops at 900; 901 to 999 are the front desk board's offline walk-ins.
- board_presence: the front desk board's last events poll and its `pending` count. It is its own table so a poll
  never waits for the clinic lock (decisions/2026-12-01-offline-replay-backend-rules.md).
- Two event types for holding "come now" texts, with no ticket.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-05
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0003"
down_revision: str | Sequence[str] | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

OLD_TYPES = ("'joined', 'notified', 'arrived', 'called', 'recalled', 'seen', 'no_show', 'cancelled', 'override', "
             "'sms_updated', 'status_changed', 'settings_changed'")
NEW_TYPES = OLD_TYPES + ", 'texts_held', 'texts_resumed'"

UPGRADE = [
    "alter table ticket_counters drop constraint ticket_counters_last_number_check",
    "alter table ticket_counters add constraint ticket_counters_last_number_check check (last_number between 1 and 900)",
    "alter table events drop constraint events_type_check",
    f"alter table events add constraint events_type_check check (type in ({NEW_TYPES}))",
    "alter table events drop constraint events_check1",
    """alter table events add constraint events_check1 check (
         (type in ('status_changed', 'settings_changed', 'texts_held', 'texts_resumed')) = (ticket_id is null))""",
    """
    create table board_presence (
      clinic_id        text primary key references clinics (id),
      last_seen_at     timestamptz not null,
      pending          integer not null check (pending >= 0),
      texts_held_since timestamptz
    )""",
]

DOWNGRADE = [
    "drop table board_presence",
    "alter table events drop constraint events_check1",
    ("alter table events add constraint events_check1 check "
     "((type in ('status_changed', 'settings_changed')) = (ticket_id is null))"),
    "alter table events drop constraint events_type_check",
    f"alter table events add constraint events_type_check check (type in ({OLD_TYPES}))",
    "alter table ticket_counters drop constraint ticket_counters_last_number_check",
    "alter table ticket_counters add constraint ticket_counters_last_number_check check (last_number between 1 and 999)",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
