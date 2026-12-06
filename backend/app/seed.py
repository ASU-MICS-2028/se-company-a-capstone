"""Create a clinic (if it isn't there yet) and one staff user, then print that user's token once.

    python -m app.seed demo-opd "Demo District Hospital OPD" B staff-demo

Login is out of scope (contract, staffToken), so this is how the board and the demo get a token. The database
keeps only the token's SHA-256, so the printed token can't be shown again: run it with a new staff id for another.
"""

import hashlib
import secrets
import sys

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.db import engine


def add_staff(conn: Connection, clinic_id: str, staff_id: str, clinic_name: str | None = None,
              prefix: str = "B") -> str:
    token = secrets.token_urlsafe(32)
    conn.execute(text("insert into clinics (id, name, ticket_prefix) values (:c, :n, :p) on conflict (id) do nothing"),
                 {"c": clinic_id, "n": clinic_name or clinic_id, "p": prefix})
    conn.execute(text("insert into staff_users (id, clinic_id, display_name, token_sha256) values (:s, :c, :s, :h)"),
                 {"s": staff_id, "c": clinic_id, "h": hashlib.sha256(token.encode()).digest()})
    return token


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    clinic_id, name, prefix, staff_id = sys.argv[1:]
    with engine.begin() as conn:
        print(add_staff(conn, clinic_id, staff_id, name, prefix))
