"""Role-based staff login (#91) and today's service status (#54), as docs/architecture/data-model.md has them.

- `staff_users` gets a role and a password hash. Users made before login keep their token and become `admin`, so
  they can still do everything they could (the experiment harness and the demo scripts use such a token). The
  column keeps `admin` as its default, so scripts that insert a token user without a role still work. A login
  account has no long-lived token, so `token_sha256` may now be null.
- `staff_sessions` holds the tokens that login hands out: only their SHA-256, and when each one runs out.
- `service_status` keeps the latest "prescriber in or away" per clinic. Its history is in `events`.

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-16
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0005"
down_revision: str | Sequence[str] | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

UPGRADE = [
    "alter table staff_users add column role text not null default 'admin' check (role in ('nurse', 'records', 'admin'))",
    "alter table staff_users add column password_hash text",
    "alter table staff_users alter column token_sha256 drop not null",
    "alter table staff_users add check (token_sha256 is not null or password_hash is not null)",
    """
    create table staff_sessions (
      token_sha256 bytea primary key check (octet_length(token_sha256) = 32),
      staff_id     text not null references staff_users (id),
      created_at   timestamptz not null default now(),
      expires_at   timestamptz not null
    )""",
    "create index staff_sessions_by_expiry on staff_sessions (expires_at)",
    """
    create table service_status (
      clinic_id     text primary key references clinics (id),
      prescriber_in boolean not null,
      note          text check (char_length(note) <= 160),
      updated_at    timestamptz not null default now()
    )""",
]

DOWNGRADE = [
    "drop table service_status",
    "drop table staff_sessions",
    # Login accounts get a random token hash nobody holds, so they stay (events point at them) but can't sign in.
    "update staff_users set token_sha256 = sha256(convert_to(id || random()::text, 'UTF8')) where token_sha256 is null",
    "alter table staff_users alter column token_sha256 set not null",
    "alter table staff_users drop column password_hash",
    "alter table staff_users drop column role",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
