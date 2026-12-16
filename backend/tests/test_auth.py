"""Role-based staff login (#91): sign in, what each role may do, and one clinic's token against another's tickets.

The passwords here are made up for the test run; none is a real account's.
"""

import pytest
from sqlalchemy import text

from app import auth, staff_api
from app.db import engine
from app.seed import add_account, seed_accounts

PASSWORD = "test-only-password"


@pytest.fixture(autouse=True)
def fresh_login_limit():
    auth.LOGINS_PER_ADDRESS.clear()
    yield
    auth.LOGINS_PER_ADDRESS.clear()


@pytest.fixture
def accounts(board):
    with engine.begin() as conn:
        for role in ("nurse", "records", "admin"):
            add_account(conn, board.clinic, role, role, PASSWORD)
    return board


def sign_in(board, username, password=PASSWORD):
    return board.client.post("/auth/login", json={"username": username, "password": password})


def token_of(board, username):
    return sign_in(board, username).json()["token"]


def test_a_good_login_gives_a_token_for_its_role(accounts):
    response = sign_in(accounts, "Nurse ")  # case and spaces don't matter
    assert response.status_code == 200
    body = response.json()
    assert body["staff"] == {"id": "nurse", "displayName": "Nurse", "role": "nurse", "clinicId": "demo-opd"}
    assert body["expiresAt"]
    assert accounts.get(f"/clinics/{accounts.clinic}/queue", token=body["token"]).status_code == 200
    with engine.connect() as conn:  # only hashes are kept: the password and the token are nowhere in the database
        stored = conn.execute(text("select password_hash from staff_users where id = 'nurse'")).scalar_one()
        assert stored.startswith("scrypt$") and PASSWORD not in stored
        assert conn.execute(text("select count(*) from staff_sessions")).scalar_one() == 1


def test_a_wrong_password_and_an_unknown_account_get_the_same_401(accounts):
    wrong = sign_in(accounts, "nurse", "not-the-password")
    unknown = sign_in(accounts, "nobody", PASSWORD)
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()
    assert wrong.headers["content-type"].startswith("application/problem+json")


def test_a_switched_off_account_cannot_sign_in(accounts):
    with engine.begin() as conn:
        conn.execute(text("update staff_users set active = false where id = 'nurse'"))
    assert sign_in(accounts, "nurse").status_code == 401


def test_too_many_tries_from_one_address_get_429(accounts):
    for _ in range(auth.LOGINS_PER_ADDRESS.limit):
        sign_in(accounts, "nurse", "guess")
    response = sign_in(accounts, "nurse")
    assert response.status_code == 429 and int(response.headers["Retry-After"]) >= 1


def test_records_may_issue_and_check_in_but_not_call(accounts):
    records = token_of(accounts, "records")
    ticket = accounts.desk("+233244000111", "15_30", off_site=True, token=records).json()
    assert accounts.post(f"/tickets/{ticket['id']}/arrived", token=records).status_code == 200
    for path in (f"/clinics/{accounts.clinic}/queue/call-next", f"/tickets/{ticket['id']}/call"):
        response = accounts.post(path, token=records)
        assert response.status_code == 403, path
        assert response.json()["title"] == "Not allowed for this role"
    assert accounts.queue()[0]["status"] == "arrived"  # nothing happened
    response = accounts.client.put(f"/clinics/{accounts.clinic}/status", json={"prescriberIn": False},
                                   headers=accounts.headers(token=records))
    assert response.status_code == 403


def test_only_the_admin_may_change_settings(accounts):
    for role, status in (("nurse", 403), ("records", 403), ("admin", 200)):
        response = accounts.client.patch(f"/clinics/{accounts.clinic}",
                                          json={"staffOnDuty": 2}, headers=accounts.headers(token=token_of(accounts, role)))
        assert response.status_code == status, role


def test_the_role_table_is_what_each_role_may_do():
    assert staff_api.MAY["records"] < staff_api.MAY["nurse"] < staff_api.MAY["admin"]
    assert staff_api.MAY["admin"] - staff_api.MAY["nurse"] == {"settings"}


def test_another_clinics_tickets_are_not_found(accounts):
    ticket = accounts.desk().json()
    with engine.begin() as conn:
        conn.execute(text("insert into clinics (id, name, ticket_prefix) values ('other-opd', 'Other OPD', 'C')"))
        add_account(conn, "other-opd", "other-nurse", "nurse", PASSWORD, "Nurse")
    other = token_of(accounts, "other-nurse")
    assert accounts.get(f"/tickets/{ticket['id']}", token=other).status_code == 404
    assert accounts.post(f"/tickets/{ticket['id']}/cancel", token=other).status_code == 404
    assert accounts.get(f"/clinics/{accounts.clinic}/queue", token=other).status_code == 404


def test_sign_out_ends_the_session_and_a_seeded_token_still_works(accounts):
    token = token_of(accounts, "nurse")
    assert accounts.client.post("/auth/logout", headers=accounts.headers(token=token)).status_code == 204
    assert accounts.get(f"/clinics/{accounts.clinic}/queue", token=token).status_code == 401
    # The board's seeded token from before login (conftest's staff-ama) is an admin and keeps working.
    assert accounts.get(f"/clinics/{accounts.clinic}/queue").status_code == 200
    assert accounts.client.patch(f"/clinics/{accounts.clinic}", json={"graceMinutes": 30},
                                 headers=accounts.headers()).status_code == 200


def test_an_expired_session_is_refused(accounts):
    token = token_of(accounts, "nurse")
    with engine.begin() as conn:
        conn.execute(text("update staff_sessions set expires_at = now() - interval '1 second'"))
    assert accounts.get(f"/clinics/{accounts.clinic}/queue", token=token).status_code == 401


def test_the_seed_reads_passwords_from_the_environment_or_makes_them_up(board, monkeypatch):
    monkeypatch.setenv("TWEN_PASSWORD_NURSE", PASSWORD)
    monkeypatch.delenv("TWEN_PASSWORD_RECORDS", raising=False)
    monkeypatch.delenv("TWEN_PASSWORD_ADMIN", raising=False)
    with engine.begin() as conn:
        made_up = seed_accounts(conn, board.clinic, "Demo District Hospital OPD", "B")
    assert set(made_up) == {"records", "admin"}
    assert sign_in(board, "nurse").status_code == 200
    assert sign_in(board, "admin", made_up["admin"]).status_code == 200
    with engine.begin() as conn:  # run again: a new password, and the old session is signed out
        seed_accounts(conn, board.clinic, "Demo District Hospital OPD", "B")
        assert conn.execute(text("select count(*) from staff_sessions where staff_id = 'admin'")).scalar_one() == 0
    assert sign_in(board, "admin", made_up["admin"]).status_code == 401


def test_the_seed_refuses_accounts_that_belong_to_another_clinic(board):
    with engine.begin() as conn:
        seed_accounts(conn, board.clinic, "Demo District Hospital OPD", "B")
    with pytest.raises(SystemExit, match="another clinic"), engine.begin() as conn:
        seed_accounts(conn, "clinic-b", "Second Clinic", "C")
    with engine.begin() as conn:  # nothing moved, and the first clinic's accounts are untouched
        owners = conn.execute(text("select distinct clinic_id from staff_users where id in ('nurse', 'records', 'admin')"))
        assert owners.scalars().all() == [board.clinic]


def test_password_hashes_are_salted_and_checked():
    one, two = auth.hash_password("same"), auth.hash_password("same")
    assert one != two
    assert auth.password_matches("same", one) and not auth.password_matches("other", one)
    assert not auth.password_matches("same", None) and not auth.password_matches("same", "garbage")


def test_sign_out_needs_a_bearer_token(board):
    assert board.client.post("/auth/logout").status_code == 401
