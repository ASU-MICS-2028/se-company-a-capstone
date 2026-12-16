"""Staff login (#91): an account name and password in, a role-scoped bearer token out.

The token is the same kind the board already sends (`Authorization: Bearer ...`), so nothing else changes: the
staff routes look it up in `staff_sessions` by its SHA-256 (app/staff_api.py, `staff_user`). Seeded tokens from
before login still work. Passwords are kept only as scrypt hashes, from Python's own hashlib: a slow, salted,
memory-hard hash, so no new package (decisions/2026-12-16-staff-roles-and-login.md).
"""

import base64
import hashlib
import hmac
import secrets
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Header, Request, Response
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy import text

from app import limits
from app.db import engine
from app.queue import ApiError, iso
from app.web_api import address, limited

router = APIRouter()

SESSION_HOURS = 24  # one sign-in lasts a clinic day and the next morning's start; the board keeps working offline
# scrypt's cost: 2**14 rounds of 8 blocks takes about 50 ms and 16 MB here, the strength OWASP lists for scrypt.
N, R, P = 2**14, 8, 1
LOGINS_PER_ADDRESS = limits.Window(limits.number("TWEN_LOGINS_PER_ADDRESS_PER_MINUTE", 10), 60)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=N, r=R, p=P)
    return f"scrypt${N}${R}${P}${base64.b64encode(salt).decode()}${base64.b64encode(digest).decode()}"


def password_matches(password: str, stored: str | None) -> bool:
    """Checks in constant time. With no stored hash (an unknown account) it still does the work of one, so the
    answer's timing doesn't say whether the account exists."""
    try:
        _, n, r, p, salt, digest = (stored or "").split("$")
        expected = base64.b64decode(digest)
        n, r, p, salt = int(n), int(r), int(p), base64.b64decode(salt)
    except ValueError:
        n, r, p, salt, expected = N, R, P, b"\0" * 16, b""
    got = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p, dklen=len(expected) or 64)
    return bool(expected) and hmac.compare_digest(got, expected)


class LoginInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, min_length=1, max_length=40)]
    password: Annotated[str, StringConstraints(min_length=1, max_length=200)]


@router.post("/auth/login", operation_id="login")
def login(body: LoginInput, request: Request):
    limited(LOGINS_PER_ADDRESS, address(request))
    with engine.begin() as conn:
        user = conn.execute(text("""
            select id, clinic_id, display_name, role, password_hash from staff_users
            where id = :u and active
        """), {"u": body.username}).first()
        if not password_matches(body.password, user.password_hash if user else None):
            # One answer for an unknown account and a wrong password, so a guess can't find account names.
            raise ApiError(401, "Wrong account or password", "Check the account and password.")
        token = secrets.token_urlsafe(32)
        expires = conn.execute(text("""
            insert into staff_sessions (token_sha256, staff_id, expires_at) values (:h, :s, now() + :d)
            returning expires_at
        """), {"h": hashlib.sha256(token.encode()).digest(), "s": user.id,
               "d": timedelta(hours=SESSION_HOURS)}).scalar_one()
        conn.execute(text("delete from staff_sessions where expires_at < now()"))  # ponytail: tidy on each login
    return {"token": token, "expiresAt": iso(expires),
            "staff": {"id": user.id, "displayName": user.display_name, "role": user.role, "clinicId": user.clinic_id}}


@router.post("/auth/logout", operation_id="logout", status_code=204)
def logout(authorization: Annotated[str | None, Header()] = None):
    """Ends this session. 204 for any bearer token: one that has run out, or a seeded one, has nothing to end."""
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise ApiError(401, "Missing or invalid staff token")
    with engine.begin() as conn:
        conn.execute(text("delete from staff_sessions where token_sha256 = :h"),
                     {"h": hashlib.sha256(token.encode()).digest()})
    return Response(status_code=204)
