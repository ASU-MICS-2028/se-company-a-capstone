---
title: Vitest runs any .test.ts or .spec.ts file under frontend, including Playwright's
date: 2026-12-05
owner: Kobina Opei Jr.
tags: [testing, frontend, playwright, vitest]
issue: "#13"
---

# Vitest runs any .test.ts or .spec.ts file under frontend, including Playwright's

## What happened

The experiment harness's Playwright tests were first named `*.test.ts` and `*.spec.ts` in `frontend/e2e/`. The board's `npx vitest run` then picked them up too and reported 5 failed test files, although all 125 board tests passed.

## What we learned

Vitest's default search is every `*.test.*` and `*.spec.*` file under the folder it runs in, wherever it sits.

## Do this next time

Name Playwright tests `*.pw.ts` and set `testMatch: '**/*.pw.ts'` in the Playwright config. That keeps the two runners apart without editing the board's `vite.config.ts`, which other open PRs touch.
