"""The pieces outside the browser for the offline board experiment (#13, plan docs/quality/offline-board-experiment.md).

The harness (frontend/e2e) calls three of these through its settings:

    TWEN_FRESH_DB_CMD="python3 scripts/experiment.py fresh-db"      before each run
    TWEN_EXPORT_CMD="python3 scripts/experiment.py export {run}"     after each run, before the next fresh-db
    TWEN_CLOUD_CMD="python3 scripts/experiment.py cloud"             during each outage (and its reference run)

and one after the runs:

    python3 scripts/experiment.py summary runs/ > summary.csv

Run them with the backend's virtual environment (they import `app`) and DATABASE_URL pointing at a database whose name
ends in `_exp`: fresh-db empties every table, so it refuses any other database. The board's staff token is fixed by
TWEN_STAFF_TOKEN, so one board build stays signed in across runs. Phone numbers are made up at run time, live only in
the run's database, and never reach the exported files. No SMS: the worker is not started.
"""

import csv
from collections import Counter
import hashlib
import json
import os
import random
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

CLINIC = "demo-opd"
BOARD_STAFF = "staff-board"
SEED_TICKETS = int(os.environ.get("TWEN_SEED_TICKETS", "150"))
OUT = Path(os.environ.get("TWEN_OUT", "runs"))
TABLES = "sms_outbox, board_presence, staff_sessions, service_status, idempotency_keys, events, tickets, ticket_counters, staff_users, clinics"
# The same transitions as the contract's state table (backend/app/queue.py MOVES), keyed by the harness's actions.
MOVES = {"arrived": ({"waiting", "notified"}, "arrived"), "call": ({"arrived"}, "called"),
         "seen": ({"called"}, "seen"), "no_show": ({"notified", "called"}, "no_show"),
         "recall": ({"called"}, "arrived")}


def made_up_phone(n: int) -> str:
    """+2332440xxxxx: a made-up block, generated here and never written to a results file."""
    return f"+2332440{n:05d}"


def database_url() -> str:
    url = os.environ.get("DATABASE_URL", "")
    if not url.rsplit("/", 1)[-1].endswith("_exp"):
        sys.exit("experiment.py: DATABASE_URL must name a database ending in _exp (fresh-db empties it)")
    return url


def fresh_db() -> None:
    """Empty every table and seed the clinic, the board's staff user and a morning's queue of waiting patients."""
    database_url()
    token = os.environ.get("TWEN_STAFF_TOKEN")
    if not token:
        sys.exit("experiment.py: TWEN_STAFF_TOKEN is not set")
    from alembic import command
    from alembic.config import Config
    from app import queue
    from app.db import engine
    from sqlalchemy import text

    command.upgrade(Config(str(ROOT / "backend" / "alembic.ini")), "head")
    with engine.begin() as conn:
        conn.execute(text(f"truncate {TABLES}"))
        conn.execute(text("insert into clinics (id, name, ticket_prefix) values (:c, 'Experiment OPD', 'B')"), {"c": CLINIC})
        conn.execute(text("insert into staff_users (id, clinic_id, display_name, token_sha256) values (:s, :c, :s, :h)"),
                     {"s": BOARD_STAFF, "c": CLINIC, "h": hashlib.sha256(token.encode()).digest()})
        queue.lock_clinic(conn, CLINIC)
        # Each ticket its own issue time, 10 s apart and ending now. In one transaction now() is the same for all,
        # and the board would order ties differently on each load, so the seeded "nurse" would pick other tickets.
        now = conn.execute(text("select now()")).scalar()
        for i in range(SEED_TICKETS):
            queue.issue_ticket(conn, CLINIC, "web", "waiting", made_up_phone(i), "15_30", "en", None,
                               issued_at=now - timedelta(seconds=10 * (SEED_TICKETS - i)))


def psql(*args: str) -> str:
    url = database_url().replace("postgresql+psycopg://", "postgresql://")
    return subprocess.run(["psql", url, "-X", "-q", *args], check=True, capture_output=True, text=True).stdout


def export(run: str) -> None:
    """Run the oracle checks on this run's database and save what the analysis needs. No phone numbers."""
    folder = OUT / run
    oracle = psql("--csv", "-v", f"log={folder / 'taps.csv'}", "-v", f"board_staff={BOARD_STAFF}",
                  "-f", str(ROOT / "docs" / "quality" / "oracle-checks.sql"))
    (folder / "oracle.txt").write_text(oracle)
    (folder / "tickets.csv").write_text(psql("--csv", "-c", """
        select t.id, c.ticket_prefix || '-' || lpad(t.number::text, 3, '0') as code, t.channel, t.status,
               t.issued_at, t.arrived_at, t.called_at, t.closed_at
        from tickets t join clinics c on c.id = t.clinic_id order by t.number"""))
    (folder / "events.csv").write_text(psql("--csv", "-c", """
        select seq, type, ticket_id, actor, actor_id, at, data->>'reason' as reason
        from events order by seq"""))


def sections(text: str) -> dict[str, list[dict]]:
    """Split oracle.txt (psql --csv with the checks' \\echo titles) into {"1": rows, "2": rows, ...}."""
    out: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        head = line.split(".", 1)[0]
        if head.isdigit() and line[len(head):len(head) + 2] == ". ":
            current = head
            out[current] = []
        elif current is not None:
            out[current].append(line)
    return {k: list(csv.DictReader(v)) if v else [] for k, v in out.items()}


def ussd(session: str, phone: str, text_so_far: str) -> str:
    """One USSD request through the gateway, as a patient's phone would make it. Returns the menu text, or ''."""
    api = os.environ["TWEN_API_URL"].rstrip("/")
    body = urllib.parse.urlencode({"sessionId": session, "serviceCode": "*384*1234#", "phoneNumber": phone,
                                   "text": text_so_far}).encode()
    try:
        return urllib.request.urlopen(f"{api}/gateway/{os.environ['TWEN_GATEWAY_SECRET']}/ussd", body, timeout=5).read().decode()
    except OSError:
        return ""  # the API is up for the cloud side; a failure here is logged by the API, not the experiment


def set_counter(n: int) -> None:
    """Scenario S7: move today's ticket counter, so the cloud is close to its 900 ceiling."""
    database_url()
    from app.db import engine
    from sqlalchemy import text

    with engine.begin() as conn:
        conn.execute(text("update ticket_counters set last_number = :n where clinic_id = :c"), {"n": n, "c": CLINIC})


def dry_worker(out: str) -> None:
    """Scenario S8, with no SMS ever: every 2 s, the worker's own queue step (tickets due a "come now" text are
    moved to notified and their message rows queued in sms_outbox) and its hold check, but never its send step.
    Writes one row per tick: whether texts are held, messages queued, and how many the worker would send now.
    Runs until the harness kills it."""
    database_url()
    from app import queue, worker  # the real worker module; its send step (sms.send) is never called here
    from app.db import engine
    from sqlalchemy import text

    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["at", "held", "queued", "due_now", "sent"])
        while True:
            with engine.begin() as conn:
                worker.queue_due(conn, CLINIC)
                held = queue.texts_on_hold(conn, CLINIC)
                row = conn.execute(text("""
                    select count(*) filter (where status = 'queued') as queued,
                      count(*) filter (where status = 'queued' and next_attempt_at <= now() and not exists (
                        select 1 from board_presence b where b.clinic_id = o.clinic_id and b.texts_held_since is not null)) as due,
                      count(*) filter (where status <> 'queued') as sent, now() as at
                    from sms_outbox o where clinic_id = :c"""), {"c": CLINIC}).one()
            w.writerow([row.at.isoformat(), int(held), row.queued, row.due, row.sent])
            f.flush()
            time.sleep(2)


def cloud() -> None:
    """The rest of the world during the outage: USSD joins every few seconds and, in a third of runs (by seed),
    patient cancels by USSD on waiting tickets the board may be about to act on. Runs until the harness kills it."""
    seed = int(os.environ.get("TWEN_SEED", "0"))
    rnd = random.Random(seed)
    cancels = sorted(rnd.sample(range(SEED_TICKETS // 3), 3)) if seed % 3 == 0 else []
    joins = 0

    step = 0
    while True:
        time.sleep(rnd.uniform(2, 6))
        step += 1
        if cancels and step % 2 == 0:
            n = cancels.pop(0)
            ussd(f"c{seed}-{n}", made_up_phone(n), "2*1")
        elif joins < 20:
            ussd(f"j{seed}-{joins}", made_up_phone(50_000 + seed % 10_000 * 2 + joins), "1*2")
            joins += 1


def expected_states(taps: list[dict], start: dict[str, str]) -> tuple[dict[str, str], set[str]]:
    """Replay the intended taps through the contract's state table, from each ticket's state before the board
    touched it. Returns the expected final state per ticket and the keys the server should refuse (conflicts)."""
    state = dict(start)
    refused = set()
    for t in taps:
        if t["action"] == "create":
            continue
        leaves, target = MOVES[t["action"]]
        if state.get(t["ticket_id"]) in leaves:
            state[t["ticket_id"]] = target
        else:
            refused.add(t["key"])
    return state, refused


def dry_worker_counts(run_dir: Path, m: dict) -> dict:
    """From dry-worker.csv, if the run had one: ticks in the outage, ticks held, and the most "come now" texts
    that were due and not held at once during the outage (what a real worker would have sent then)."""
    f = run_dir / "dry-worker.csv"
    if not f.exists():
        return {}
    rows = [r for r in csv.DictReader(f.open()) if m["outageStart"][:19] <= r["at"][:19] <= m["outageEnd"][:19]]  # UTC ISO
    return {"dw_ticks_outage": len(rows), "dw_ticks_held_outage": sum(r["held"] == "1" for r in rows),
            "dw_ticks_due_unheld_outage": sum(r["held"] == "0" and r["due_now"] != "0" for r in rows),
            "dw_max_due_unheld_outage": max((int(r["due_now"]) for r in rows if r["held"] == "0"), default=0)}


def summary(folder: str) -> None:
    """One row per run: the raw counts the analysis needs (H1-H5). No interpretation here."""
    rows = []
    for metrics_file in sorted(Path(folder).glob("*/*/metrics.json")):
        run_dir = metrics_file.parent
        if run_dir.name.endswith("-ref"):
            continue
        m = json.loads(metrics_file.read_text())
        row = {"run": m["run"], "cell": m["cell"], "fault": m["fault"], "size": m["cell"].rsplit("-", 1)[-1],
               "ablation": os.environ.get("TWEN_ABLATION_LABEL", m.get("ablation", "none")), "seed": m["seed"],
               "intended": m["intended"], "board_mismatches": m["mismatches"], "catch_up_s": round(m["catchUpMs"] / 1000, 2),
               "conflicts_shown": m["conflictsShown"], "skipped": m.get("skipped", "")}
        oracle_file = run_dir / "oracle.txt"
        if not oracle_file.exists():
            rows.append({**row, "note": "no oracle output"})
            continue
        s = sections(oracle_file.read_text())
        taps = list(csv.DictReader((run_dir / "taps.csv").open()))
        tickets = {t["id"]: t for t in csv.DictReader((run_dir / "tickets.csv").open())}
        events = list(csv.DictReader((run_dir / "events.csv").open()))
        board_events = [e for e in events if e["actor_id"] == "staff-board"]
        patient_cancelled = {e["ticket_id"] for e in events if e["type"] == "cancelled" and e["actor"] == "patient"}
        # Intent-based counts, which don't depend on stored idempotency answers (so they also hold for ablation A1).
        intended_by = {}
        for t in taps:
            k = (t["ticket_id"], {"arrived": "arrived", "call": "called", "seen": "seen", "no_show": "no_show",
                                  "recall": "recalled", "create": "joined"}[t["action"]])
            intended_by[k] = intended_by.get(k, 0) + 1
        got_by = {}
        for e in board_events:
            k = (e["ticket_id"], e["type"])
            got_by[k] = got_by.get(k, 0) + 1
        extra = sum(max(0, n - intended_by.get(k, 0)) for k, n in got_by.items())
        conflict_tickets = {r["ticket_id"] for r in s.get("3", [])}
        # Walk-in tickets have no state before the board made them, so the replay can't predict them: left out.
        touched = {t["ticket_id"] for t in taps} - {t["ticket_id"] for t in taps if t["action"] == "create"}
        start = {tid: "waiting" for tid in touched}
        expect, should_refuse = expected_states(taps, start)
        silent_intent = sorted(tid for tid in touched
                               if tid not in patient_cancelled and tid not in conflict_tickets
                               and tid in tickets and tickets[tid]["status"] != expect.get(tid))
        # The plan's measure: final state against the no-outage reference run with the same seed.
        ref = run_dir.parent / f"{run_dir.name}-ref" / "tickets.csv"
        silent_ref = ref_shift = ""
        ref_intended = ref.parent / "intended.json"
        if ref_intended.exists() and (run_dir / "intended.json").exists():
            # The script picks who to tap by place on screen, so a list changed by the cloud (seen online,
            # not offline) makes the reference tap a neighbour. Count those taps: they explain vs_ref.
            a, b = (json.loads(f.read_text()) for f in (run_dir / "intended.json", ref_intended))
            # Compared as multisets, not tap by tap: one skipped step would shift every pair after it.
            ref_shift = sum((Counter((x["action"], x["code"]) for x in a) - Counter((y["action"], y["code"]) for y in b)).values())
        if ref.exists():
            ref_by_code = {t["code"]: t["status"] for t in csv.DictReader(ref.open())}
            silent_ref = sum(1 for t in tickets.values() if t["id"] not in conflict_tickets
                             and ref_by_code.get(t["code"]) not in (None, t["status"]))
        ts = {r["action"]: r for r in s.get("4", [])}
        holds = s.get("5", [])
        rows.append({**row,
                     "lost": len(s.get("1", [])), "duplicated": len(s.get("2", [])),
                     "conflicts_expected_409": len(s.get("3", [])),
                     "duplicated_by_intent": extra,
                     "refusals_by_state_table": len(should_refuse),
                     "patient_cancels": len(patient_cancelled),
                     "silent_diff_intent": len(silent_intent), "silent_diff_vs_ref": silent_ref,
                     "ref_taps_differ": ref_shift,
                     "ts_max_abs_s": max((float(r["max_abs_s"]) for r in ts.values()), default=""),
                     "holds": len(holds),
                     "hold_s_total": round(sum(float(h["seconds"] or 0) for h in holds), 1),
                     "hold_open_at_end": sum(1 for h in holds if not h["resumed_at"]),
                     # Walk-ins: a repeated "create" makes a new ticket, which no per-ticket count can see (A1).
                     "walk_ins": sum(1 for t in taps if t["action"] == "create"),
                     "desk_tickets": sum(1 for t in tickets.values() if t["channel"] == "desk"),
                     **dry_worker_counts(run_dir, m),
                     "note": ""})
    fields = ["run", "cell", "fault", "size", "ablation", "seed", "intended", "skipped", "board_mismatches", "lost", "duplicated",
              "duplicated_by_intent", "conflicts_expected_409", "conflicts_shown", "refusals_by_state_table",
              "patient_cancels", "silent_diff_intent", "silent_diff_vs_ref", "ref_taps_differ",
              "ts_max_abs_s", "catch_up_s", "holds",
              "hold_s_total", "hold_open_at_end", "walk_ins", "desk_tickets", "dw_ticks_outage",
              "dw_ticks_held_outage", "dw_ticks_due_unheld_outage", "dw_max_due_unheld_outage", "note"]
    w = csv.DictWriter(sys.stdout, fields, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["fresh-db"]:
            fresh_db()
        case ["export", run]:
            export(run)
        case ["cloud"]:
            cloud()
        case ["summary", folder]:
            summary(folder)
        case ["cancel", n]:  # the patient of seeded ticket n (B-(n+1)) cancels by USSD
            print(ussd(f"cancel-{n}-{time.time_ns()}", made_up_phone(int(n)), "2*1"))
        case ["join", n]:  # a new patient joins by USSD
            print(ussd(f"join-{n}-{time.time_ns()}", made_up_phone(70_000 + int(n)), "1*2"))
        case ["set-counter", n]:
            set_counter(int(n))
        case ["dry-worker", out]:
            dry_worker(out)
        case _:
            sys.exit(__doc__)
