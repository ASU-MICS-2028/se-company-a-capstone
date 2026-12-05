---
title: A network probe to record MTN and Telecel conditions for the offline board experiment
date: 2026-12-05
owner: Joseph Etse
contributors: Micheal Boadi (runs the Telecel probe)
issue: "#13"
pr: "#TBD"
ai_used: yes
---

# A network probe to record MTN and Telecel conditions for the offline board experiment

## What changed

- `scripts/network_probe.py`: every 10 seconds it sends one HTTPS request and appends the time, the result, the HTTP status and the round-trip time (or the error) to a CSV. Python standard library only. The CSV holds no phone numbers or names.
- It refuses a URL that isn't complete (such as `https:/google.com`) before starting, and a failed request records its reason.

## Why

The experiment plan (#92) replays real mobile conditions through Toxiproxy. Joseph (MTN) and Micheal (Telecel) each run the probe on a phone hotspot for a working day on Mon 7 Dec. Sprint 4 stretch item, needed before the runs on Fri 11.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Owns the probe; runs it on MTN |
| Micheal Boadi | Runs it on Telecel |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| `scripts/network_probe.py` | Claude Code | Wrote it and ran it against a working and a broken address. After Joseph's run, added the URL check and the clearer error | Joseph ran it with a mistyped URL (`https:/google.com`) and saw every request fail with the error "str"; that led to the URL check and the clearer error. Joseph then ran the fixed version and saw it working |

## How to check it

```bash
python3 scripts/network_probe.py https://www.google.com/generate_204 --network test --every 2
```

Expect `ok` lines with round-trip times, and the same rows in `probe-test-<date>.csv`. Ctrl+C stops it. Don't commit the CSV files.
