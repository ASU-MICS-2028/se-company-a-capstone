"""The queue tables: clinics, staff users, ticket counters, tickets, events and idempotency keys.

Copied from docs/architecture/data-model.md (#47), whose check script proves each rule on PostgreSQL 16.
If that file changes, change this migration with it. sms_outbox comes with #52, service_status with #54.

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-28
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0002"
down_revision: str | Sequence[str] | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# One statement per string: the driver runs them one at a time.
UPGRADE = [
    r"""
    create table clinics (
      id             text primary key check (id ~ '^[a-z0-9-]{2,40}$'),
      name           text not null,
      ticket_prefix  text not null check (ticket_prefix ~ '^[A-Z]$'),
      staff_on_duty  integer not null default 1 check (staff_on_duty between 0 and 50),
      grace_minutes  integer not null default 20 check (grace_minutes between 0 and 240),
      last_event_seq bigint not null default 0 check (last_event_seq >= 0),
      created_at     timestamptz not null default now()
    )""",
    r"""
    create table staff_users (
      id           text primary key check (id ~ '^[a-z0-9-]{2,40}$'),
      clinic_id    text not null references clinics (id),
      display_name text not null,
      token_sha256 bytea not null unique check (octet_length(token_sha256) = 32),
      active       boolean not null default true,
      created_at   timestamptz not null default now()
    )""",
    r"""
    create table ticket_counters (
      clinic_id   text not null references clinics (id),
      service_day date not null,
      last_number integer not null check (last_number between 1 and 999),
      primary key (clinic_id, service_day)
    )""",
    r"""
    create table tickets (
      id           uuid primary key default gen_random_uuid(),
      clinic_id    text not null references clinics (id),
      issued_at    timestamptz not null default now(),
      -- ponytail: Ghana is UTC+0 all year and we have one clinic; add clinics.time_zone when that changes
      service_day  date not null generated always as ((issued_at at time zone 'Africa/Accra')::date) stored,
      number       integer not null check (number between 1 and 999),
      channel      text not null check (channel in ('ussd', 'web', 'desk')),
      status       text not null check (status in
                     ('waiting', 'notified', 'arrived', 'called', 'seen', 'no_show', 'cancelled')),
      phone        text check (phone ~ '^\+[1-9][0-9]{7,14}$'),
      travel_band  text check (travel_band in ('under_15', '15_30', '30_60', 'over_60')),
      language     text not null check (language in ('en', 'tw')),
      queue_key    numeric not null default extract(epoch from now()),
      hold_until   timestamptz,
      notified_at  timestamptz,
      arrived_at   timestamptz,
      called_at    timestamptz,
      closed_at    timestamptz,
      overridden   boolean not null default false,

      unique (clinic_id, service_day, number),
      check (channel = 'desk' or (travel_band is not null and (phone is not null or closed_at is not null))),
      check ((status in ('seen', 'no_show', 'cancelled')) = (closed_at is not null)),
      check (status <> 'notified' or notified_at is not null),
      check (status not in ('arrived', 'called', 'seen') or arrived_at is not null),
      check (status not in ('called', 'seen') or called_at is not null)
    )""",
    """
    create unique index tickets_one_active_per_phone on tickets (clinic_id, phone)
      where status in ('waiting', 'notified', 'arrived', 'called') and phone is not null""",
    """
    create index tickets_active_in_order on tickets (clinic_id, queue_key)
      where status in ('waiting', 'notified', 'arrived', 'called')""",
    """
    create index tickets_recently_seen on tickets (clinic_id, closed_at)
      where status = 'seen'""",
    """
    create table events (
      clinic_id text not null references clinics (id),
      seq       bigint not null check (seq >= 1),
      type      text not null check (type in ('joined', 'notified', 'arrived', 'called', 'recalled', 'seen',
                  'no_show', 'cancelled', 'override', 'sms_updated', 'status_changed', 'settings_changed')),
      ticket_id uuid references tickets (id),
      at        timestamptz not null default now(),
      actor     text not null check (actor in ('patient', 'staff', 'system')),
      actor_id  text references staff_users (id),
      data      jsonb not null default '{}',

      primary key (clinic_id, seq),
      check ((actor = 'staff') = (actor_id is not null)),
      check ((type in ('status_changed', 'settings_changed')) = (ticket_id is null))
    )""",
    "create index events_by_ticket on events (ticket_id)",
    """
    create function events_are_append_only() returns trigger language plpgsql as $$
    begin
      raise exception 'events are append-only: % is not allowed', tg_op;
    end $$""",
    """
    create trigger events_append_only before update or delete on events
      for each row execute function events_are_append_only()""",
    """
    create table idempotency_keys (
      scope         text not null,
      key           text not null check (char_length(key) between 1 and 128),
      request_hash  bytea not null check (octet_length(request_hash) = 32),
      status_code   smallint,
      response_body jsonb,
      created_at    timestamptz not null default now(),
      primary key (scope, key)
    )""",
    "create index idempotency_keys_by_age on idempotency_keys (created_at)",
]

DOWNGRADE = [
    "drop table idempotency_keys",
    "drop table events",
    "drop function events_are_append_only",
    "drop table tickets",
    "drop table ticket_counters",
    "drop table staff_users",
    "drop table clinics",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
