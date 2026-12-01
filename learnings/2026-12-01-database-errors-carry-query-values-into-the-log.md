---
title: A database error carries the query's values into the log
date: 2026-12-01
owner: Eric Sunu
tags: [backend, privacy, logging]
issue: "#50"
---

# A database error carries the query's values into the log

## What happened

An independent check of PR #70 forced ticket 1000 of the day, which breaks a database check. The answer was a correct 500 in problem+json, with nothing private in it. But the server log held the patient's full phone number: SQLAlchemy writes the failed query's values into the error's text, and the traceback carried it to the log.

Our own 500 handler logged nothing useful at all. It called `log.exception` outside an `except` block, so Python had no current exception and wrote `NoneType: None`.

## Why it matters

Twɛn promises that a phone number is stored in one column and never shown in full. A log is a second copy that nobody masks, and logs get copied to hosting dashboards.

## What we do now

- `create_engine(..., hide_parameters=True)` keeps the values out of every database error.
- The handler logs with `exc_info=exc`, so the traceback is there and the values are not.
- A test forces the same error and checks the log names the broken check but not the phone.
- When logging an exception from an exception handler, pass it in; `log.exception` only works inside `except`.
