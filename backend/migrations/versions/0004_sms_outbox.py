"""The "come now" SMS outbox (#52), as docs/architecture/data-model.md section 7 has it.

The worker moves a ticket to `notified` and inserts its row in one transaction, then sends the row later
(decisions/2026-11-24-outbox-worker-is-a-separate-polling-process.md). The phone is not copied here: the worker
joins to tickets for it.

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-09
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0004"
down_revision: str | Sequence[str] | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

UPGRADE = [
    """
    create table sms_outbox (
      id                  bigint generated always as identity primary key,
      clinic_id           text not null,
      ticket_id           uuid not null references tickets (id),
      event_type          text not null check (event_type in ('notified')),
      event_seq           bigint not null,
      body                text not null,
      status              text not null default 'queued'
                            check (status in ('queued', 'sent', 'delivered', 'failed')),
      attempts            integer not null default 0 check (attempts >= 0),
      next_attempt_at     timestamptz default now(),
      provider_message_id text unique,
      last_error          text,
      created_at          timestamptz not null default now(),
      updated_at          timestamptz not null default now(),
      unique (ticket_id, event_type, event_seq),
      foreign key (clinic_id, event_seq) references events (clinic_id, seq)
    )""",
    "create index sms_outbox_due on sms_outbox (next_attempt_at) where status = 'queued'",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    op.execute("drop table sms_outbox")
