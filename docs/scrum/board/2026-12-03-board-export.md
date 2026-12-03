# Board export (3 Dec 2026)

**Board:** [Nyansapo Systems Capstone](https://github.com/orgs/ASU-MICS-2028/projects/1) (GitHub org project 1).
**Exported:** 3 Dec 2026, during Sprint 3, with `gh project item-list 1 --owner ASU-MICS-2028 --format json`. Status, owner and milestone are copied as the board shows them.
**Columns:** the board's Status field has three values: Todo, In Progress and Done.

34 items, all issues. Two open issues are not on the board: #76 (offline merge after an outage) and #85 (diagrams).

The last column lists open PRs that say they close or are part of the issue. It comes from the PR descriptions, not from the board.

## Todo (22)

| Issue | Title | Owner | Milestone | Open PRs |
|---|---|---|---|---|
| #2 | Write the full project proposal (2-4 pages) | Joseph Etse | M1 Proposal | |
| #3 | Set up the Scrum board, roles and sprint cadence | Joseph Etse | M1 Proposal | |
| #5 | Requirements: functional, non-functional, user stories with acceptance criteria | Liza Aikins | M2 Core demo | |
| #6 | UX: personas, workflows, low- and high-fidelity wireframes | Liza Aikins | M2 Core demo | |
| #7 | Architecture: C4 diagrams, data model and API contract | Eric Sunu | M2 Core demo | |
| #8 | Backend: API and database built to the contract | Eric Sunu | M2 Core demo | |
| #9 | Intelligent component: data, baseline model and evaluation | Henry Kofi Brandoh, Micheal Boadi | M2 Core demo | #72 |
| #10 | Frontend: screens built against a mock of the API contract | Kobina Opei Jr. | M2 Core demo | #77, #78, #83, #84 |
| #11 | Quality plan: test plan, CI pipeline and risk register | Joseph Etse | M2 Core demo | |
| #12 | Availability and reliability calculations | Joseph Etse | M3 Final and ASERC | |
| #13 | ACM paper: template, outline and related work | Micheal Boadi | M3 Final and ASERC | #79 |
| #14 | Ethics, social impact and AI use declaration | Kobina Opei Jr. | M3 Final and ASERC | |
| #15 | Scrum records: sprint backlogs, burndown charts and retrospectives | Joseph Etse | M3 Final and ASERC | this PR |
| #16 | ASERC talk and live demo | Micheal Boadi | M3 Final and ASERC | |
| #18 | Integration: wire frontend, backend and intelligent component end to end | Kobina Opei Jr. | M2 Core demo | |
| #29 | User research: survey, interviews, observation and competitor review | Liza Aikins | M2 Core demo | |
| #30 | Usability evaluation: expert review, walkthrough and user tests with SUS | Micheal Boadi | M2 Core demo | |
| #51 | Predictor port with naive and M/M/c adapters | Eric Sunu | M2 Core demo | #82 |
| #52 | Outbox, worker and SMS through Africa's Talking | Eric Sunu | M2 Core demo | |
| #53 | USSD callback and menu | Eric Sunu | M2 Core demo | |
| #54 | Service status today (Should) | Eric Sunu | M2 Core demo | |
| #59 | Web join and ticket status endpoints, rate-limited | Eric Sunu | M2 Core demo | #81 |

## In Progress (4)

| Issue | Title | Owner | Milestone | Open PRs |
|---|---|---|---|---|
| #17 | Build the knowledge base from lectures, readings and Prosits | Joseph Etse | M1 Proposal | |
| #47 | Data model: schema and ERD | Eric Sunu | M2 Core demo | #62 |
| #48 | C4 diagrams (levels 1 to 3) and deployment assumptions | Eric Sunu | M2 Core demo | |
| #50 | Tickets, queue and the state machine | Eric Sunu | M2 Core demo | #70 |

## Done (8)

| Issue | Title | Owner | Milestone |
|---|---|---|---|
| #1 | Choose the product and submit the concept note | Joseph Etse | M1 Proposal |
| #4 | Redraw the Nyansapo Systems logo from the authentic glyph | none | M2 Core demo |
| #21 | Make the repo conflict-free: no shared files in PRs | Joseph Etse | M1 Proposal |
| #44 | Contract v0.2: fix the ticket states and the gaps, then freeze | Eric Sunu | M2 Core demo |
| #45 | Decisions: architecture style, stack and hosting | Eric Sunu | M2 Core demo |
| #46 | Predictor interface: agree the port with Henry | Eric Sunu | M2 Core demo |
| #49 | Backend scaffold: FastAPI, Postgres, Alembic, /health and tests | Eric Sunu | M2 Core demo |
| #60 | Add the MIT licence | Eric Sunu | M2 Core demo |

## Not on the board

| Issue | Title | Owner | Open PRs |
|---|---|---|---|
| #76 | Offline staff board: merge tickets and actions after an outage | Eric Sunu | #80 |
| #85 | Diagrams for the docs package: use case, sequence, activity, state and deployment | Eric Sunu | |

## Where the board and the repo disagree

- **Columns:** #3's plan asks for Backlog, Sprint, In progress, Review and Done. The board has Todo, In Progress and Done, so it can't show which items are in the current sprint or waiting for review.
- **Status lags behind the work:** #10 and #9 have merged PRs and open PRs but sit in Todo. #29's findings are merged but it sits in Todo.
- **Missing items:** #76 and #85 (above).

This is the first board export. #15 asks for one at the end of the project too.
