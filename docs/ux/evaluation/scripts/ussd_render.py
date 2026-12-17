"""Every USSD screen for #30, drawn by the backend's own functions for a sample ticket B-047 at 09:00.

Run from the repo root with the backend's requirements installed: python docs/ux/evaluation/scripts/ussd_render.py backend
It needs no database: it calls the screen-building functions directly.
"""
import sys
from datetime import datetime, UTC
sys.path.insert(0, sys.argv[1])
from app import predictor, ussd_api as u
predictor.now = lambda: datetime(2026, 11, 30, 9, 0, tzinfo=UTC)
MAX = u.MAX_LENGTH
name = u.plain("Demo District Hospital OPD")
def menu(status=None, wrong=False):
    top = f"CON {'Please reply 1 or 2.' + chr(10) if wrong else ''}Twen: {name}\n"
    line = u.service_text(*status, room=MAX - len(top) - len(u.MENU) - 1) if status else ""
    return f"{top}{line + chr(10) if line else ''}{u.MENU}"
w = {"expectedFrom": "2026-11-30T10:30:00Z", "expectedTo": "2026-11-30T11:00:00Z"}
t = lambda status, **k: {"code": "B-047", "status": status, "position": 26, "travelBand": "30_60", "holdUntil": None, "predictedWait": w} | k
screens = [
 ("Menu, service not set", "*920*260# (or the AT code)", menu()),
 ("Menu, doctor in", "", menu((True, None))),
 ("Menu, doctor away with staff note", "", menu((False, "Nurses are in. Doctor back Monday."))),
 ("Menu after a wrong key", "9", menu((True, None), wrong=True)),
 ("Travel band question", "1", f"CON {u.BAND_QUESTION}"),
 ("Travel band after a wrong key", "1*9", f"CON Please reply 1 to 4.\n{u.BAND_QUESTION}"),
 ("New ticket (waiting, leave-home time known)", "1*3", "END " + u.about(t("waiting"))),
 ("New ticket (waiting, turn close)", "1*3", "END " + u.about(t("waiting", predictedWait={"expectedFrom": "2026-11-30T09:20:00Z", "expectedTo": "2026-11-30T09:40:00Z"}))),
 ("Join again with a ticket already held", "1", "END " + u.about(t("waiting"), "You already have ticket")),
 ("Check my ticket (waiting)", "2", u.check_screen(t("waiting"), False)),
 ("Check my ticket (texted to come)", "2", u.check_screen(t("notified", holdUntil="2026-11-30T10:45:00Z"), False)),
 ("Check my ticket (checked in)", "2", u.check_screen(t("arrived"), False)),
 ("Check my ticket (called)", "2", u.check_screen(t("called", position=None), False)),
 ("Check my ticket after a wrong key", "2*7", u.check_screen(t("waiting"), True)),
 ("Cancelled", "2*1", "END Ticket B-047 is cancelled. Dial again and choose 1 if you need to join."),
 ("No ticket today", "2", u.NO_TICKET),
 ("Range runs past midnight", "2", u.check_screen(t("waiting", predictedWait={"expectedFrom": "2026-11-30T23:30:00Z", "expectedTo": "2026-12-01T01:00:00Z"}), False)),
 ("Not seen today", "2", u.check_screen(t("waiting", predictedWait={"expectedFrom": "2026-12-02T08:00:00Z", "expectedTo": "2026-12-02T09:00:00Z"}), False)),
 ("Something failed", "any", u.SORRY),
 ("Shared-code simulator, join or cancel", "1*3 (simulated)", u.SIMULATED),
]
for title, keys, s in screens:
    assert u.checked(s) == s, title
    print(f"#### {title}\n\nKeys typed: `{keys}`. {len(s)} of 160 characters.\n\n```text\n{s}\n```\n")
