"""Seed a clinic and its staff. Three ways:

    python -m app.seed accounts demo-opd "Demo District Hospital OPD" B
    python -m app.seed account demo-opd ama nurse "Ama B."
    python -m app.seed demo-opd "Demo District Hospital OPD" B staff-demo

`accounts` (#91) makes or resets one login account per role: `nurse`, `records` and `admin`. Each password comes
from its environment variable (TWEN_PASSWORD_NURSE, TWEN_PASSWORD_RECORDS, TWEN_PASSWORD_ADMIN). One that is unset
is made up and printed once. Only the password's scrypt hash is stored, so a lost password can't be shown again:
run it again to set a new one. Never commit a password or paste it into an issue.

`account` makes or resets one person's own login, with a role (`nurse`, `records` or `admin`) and the name the board
shows. Give each member of staff their own: on a shared `nurse` login, two rooms can't tell whose patient is whose.
The password comes from TWEN_PASSWORD, or is made up and printed once.

The second form is the one from before login: one staff user with a token, printed once (the database keeps only its
SHA-256). That user is an `admin`. The experiment harness, the demo script and CI still use it.
"""

import hashlib
import os
import secrets
import sys

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.auth import hash_password
from app.db import engine

# The demo's accounts: one per role, named after the role, never after a person.
ACCOUNTS = {"nurse": "Nurse", "records": "Records", "admin": "Administrator"}


def add_clinic(conn: Connection, clinic_id: str, clinic_name: str | None, prefix: str) -> None:
    conn.execute(text("insert into clinics (id, name, ticket_prefix) values (:c, :n, :p) on conflict (id) do nothing"),
                 {"c": clinic_id, "n": clinic_name or clinic_id, "p": prefix})


def add_staff(conn: Connection, clinic_id: str, staff_id: str, clinic_name: str | None = None,
              prefix: str = "B") -> str:
    token = secrets.token_urlsafe(32)
    add_clinic(conn, clinic_id, clinic_name, prefix)
    conn.execute(text("insert into staff_users (id, clinic_id, display_name, token_sha256) values (:s, :c, :s, :h)"),
                 {"s": staff_id, "c": clinic_id, "h": hashlib.sha256(token.encode()).digest()})
    return token


def add_account(conn: Connection, clinic_id: str, username: str, role: str, password: str,
                display_name: str | None = None) -> None:
    """Make a login account, or reset its password and role if it is there already. Login names are global (one
    `staff_users.id`), so a name that already belongs to another clinic is refused, never moved or reset."""
    owner = conn.execute(text("select clinic_id from staff_users where id = :u"), {"u": username}).scalar()
    if owner is not None and owner != clinic_id:
        raise SystemExit(f"Account {username!r} already belongs to another clinic; nothing was changed.")
    conn.execute(text("""
        insert into staff_users (id, clinic_id, display_name, role, password_hash)
        values (:u, :c, :d, :r, :h)
        on conflict (id) do update set role = excluded.role, password_hash = excluded.password_hash, active = true
    """), {"u": username, "c": clinic_id, "d": display_name or ACCOUNTS.get(username, username), "r": role,
           "h": hash_password(password)})
    conn.execute(text("delete from staff_sessions where staff_id = :u"), {"u": username})  # a reset signs it out


def seed_accounts(conn: Connection, clinic_id: str, clinic_name: str, prefix: str) -> dict[str, str]:
    """Returns the passwords that were made up here (not the ones from the environment), to print once."""
    add_clinic(conn, clinic_id, clinic_name, prefix)
    made_up = {}
    for role in ACCOUNTS:
        password = os.environ.get(f"TWEN_PASSWORD_{role.upper()}")
        if not password:
            password = made_up[role] = secrets.token_urlsafe(9)
        add_account(conn, clinic_id, role, role, password)
    return made_up


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "accounts":
        with engine.begin() as conn:
            made_up = seed_accounts(conn, *sys.argv[2:])
        print(f"Accounts {', '.join(ACCOUNTS)} are ready.")
        for role, password in made_up.items():
            print(f"{role}: {password}")
    elif len(sys.argv) == 6 and sys.argv[1] == "account":
        clinic_id, username, role, display_name = sys.argv[2:]
        if role not in ACCOUNTS:
            sys.exit(f"Role must be one of {', '.join(ACCOUNTS)}.")
        password = os.environ.get("TWEN_PASSWORD") or secrets.token_urlsafe(9)
        with engine.begin() as conn:
            if conn.execute(text("select 1 from clinics where id = :c"), {"c": clinic_id}).scalar() is None:
                sys.exit(f"No clinic {clinic_id!r}: run `accounts` first.")
            add_account(conn, clinic_id, username, role, password, display_name)
        print(f"Account {username} ({role}) is ready.")
        if not os.environ.get("TWEN_PASSWORD"):
            print(f"{username}: {password}")
    elif len(sys.argv) == 5:
        clinic_id, name, prefix, staff_id = sys.argv[1:]
        with engine.begin() as conn:
            print(add_staff(conn, clinic_id, staff_id, name, prefix))
    else:
        sys.exit(__doc__)
