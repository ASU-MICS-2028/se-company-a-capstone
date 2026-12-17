"""Draws fig-architecture.png for the paper: the parts of Twɛn and what passes between them.

Full ACM page width (7 in, figure*), greyscale. Coordinates are inches.
    python paper/figures/architecture.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

plt.rcParams.update({"font.family": "DejaVu Sans"})
W, H = 7.0, 2.7
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes((0, 0, 1, 1))
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")


def box(x, y, w, h, title, sub="", fill="white", dashed=False, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06", fc=fill, ec="black",
                                lw=0.7, ls=(0, (4, 2)) if dashed else "-", zorder=z))
    ax.text(x + w / 2, y + h - 0.07, title, ha="center", va="top", fontsize=7, weight="bold", zorder=z + 1)
    if sub:
        ax.text(x + w / 2, y + h - 0.27, sub, ha="center", va="top", fontsize=6, color="#333333", zorder=z + 1,
                linespacing=1.25)


def arrow(a, b, both=False, lw=0.8):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="<|-|>" if both else "-|>", mutation_scale=7, lw=lw,
                                 color="black", shrinkA=0, shrinkB=0, zorder=1))


def label(x, y, text, ha="center"):
    ax.text(x, y, text, ha=ha, va="center", fontsize=6, linespacing=1.2, zorder=4,
            bbox=dict(fc="white", ec="none", pad=0.4))


# Clinic and patient browser
box(0.05, 2.0, 1.45, 0.6, "Patient web page", "join, follow the ticket")
box(0.05, 0.05, 1.45, 1.75, "Staff board (PWA)", fill="#eeeeee")
box(0.15, 0.85, 1.25, 0.65, "Outbox", "one command per tap,\nkey + occurredAt", z=3)
box(0.15, 0.13, 1.25, 0.62, "Local copy", "queue in IndexedDB,\napp in service worker", z=3)

# Backend on one VM
box(2.4, 0.05, 2.6, 2.6, "Twɛn backend (one VM)", dashed=True, z=0)
box(2.5, 1.55, 2.4, 0.8, "API (FastAPI)", "queue and replay rules, USSD menu,\nwait model; one transaction per request")
box(2.5, 0.15, 1.3, 1.15, "PostgreSQL", "tickets, event log,\nidempotency keys,\nSMS outbox")
box(3.95, 0.15, 0.95, 1.15, "Outbox\nworker", "\n\nsends\ncome-now\nSMS")

# Outside
box(5.6, 1.05, 1.35, 1.3, "Class gateway", "shared by the course:\nUSSD *920*260#\nand SMS", fill="#dddddd")
box(5.6, 0.05, 1.35, 0.7, "Patient's phone", "USSD menu, SMS")

arrow((1.5, 2.3), (2.5, 2.1))
label(1.95, 2.38, "join, ticket")
arrow((1.4, 1.2), (2.5, 1.85), lw=1.4)
label(1.98, 1.72, "replay in order\n(409: conflict listed)")
arrow((2.5, 1.62), (1.4, 0.45))
label(2.0, 0.78, "poll events")
arrow((3.15, 1.55), (3.15, 1.3), both=True)
arrow((3.8, 0.72), (3.95, 0.72), both=True)
arrow((5.6, 2.05), (4.9, 2.05))
label(5.25, 2.18, "USSD\ncallback")
arrow((4.9, 0.9), (5.6, 1.3))
label(5.3, 0.82, "send SMS")
arrow((6.275, 1.05), (6.275, 0.75), both=True)
label(6.33, 0.9, "mobile network", ha="left")

out = Path(__file__).parent
fig.savefig(out / "fig-architecture.png", dpi=300)
fig.savefig(out / "fig-architecture.svg", metadata={"Date": None})
