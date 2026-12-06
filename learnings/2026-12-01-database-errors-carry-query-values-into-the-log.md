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

- `create_engine(..., hide_parameters=True)` keeps SQLAlchemy's copy of the values out of the error. **It does not cover PostgreSQL's own message** (see below).
- `hide_row_values` in `backend/app/db.py` cleans every PostgreSQL error as it is raised: for refused data, only the code, the table and the rule's name stay.
- `compose.yaml` sets `log_error_verbosity=terse`, so PostgreSQL's own log leaves out its DETAIL lines. A hosted database needs the same setting.
- The handler logs with `exc_info=exc`, so the traceback is there and the values are not.
- Tests force both kinds of error and check that what is printed names the broken check but not the phone.
- When logging an exception from an exception handler, pass it in; `log.exception` only works inside `except`.

## Update, 3 Dec: the first fix was not enough

Joseph's second review of #70 showed that the phone could still appear. When PostgreSQL refuses a row, its message has a DETAIL line that lists the whole row, and `hide_parameters` doesn't touch that. Run on a live server, the number came out in three places:

1. our own error log;
2. uvicorn's log, because the framework passes every unhandled error on to the server after the 500 is sent;
3. PostgreSQL's own log.

Our first test missed it because its refused row was the ticket counter, which has no phone. Lessons: test with a row that holds the private value, look at every place an error is printed, and clean the error where it starts instead of in each log.
