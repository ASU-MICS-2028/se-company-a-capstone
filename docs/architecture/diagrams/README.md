# Design diagrams for Milestone 2

**Status:** draft for [#85](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/85) and [#48](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/48), part of [#7](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/7). Every figure is Mermaid source in markdown, so GitHub draws it and anyone can edit it.

Each view answers one question about Twɛn ([several views of one system](../../../knowledge/multiple-diagram-perspectives.md)): who uses it, what happens in what order, what states a ticket goes through, where data goes, and where each part runs. Every figure has an ID, numbered steps or arrows, a key, and a **Covers:** line naming the requirements it shows (IDs from the [requirements matrix](../../requirements/requirements-matrix.md)).

## The figures

| ID | What it shows | File | Built or designed |
|---|---|---|---|
| C4-1 | System context: Twɛn, its users, Africa's Talking (USSD) and Nalo (SMS) | [c4.md](../c4.md#level-1-system-context) | Built, except delivery reports |
| C4-2 | Containers: API, worker, database, board, patient page | [c4.md](../c4.md#level-2-containers) | Built, except delivery reports |
| C4-3 | Components of the API and the worker | [c4.md](../c4.md#level-3-components-of-the-api-and-the-worker) | Built, except the delivery report adapter and the learned model adapter |
| UC-1 | Use cases: patients and the outside systems | [use-cases.md](use-cases.md#figure-uc-1-patients-and-the-outside-systems) | Built, except update texts (a Should) and delivery reports |
| UC-2 | Use cases: clinic staff | [use-cases.md](use-cases.md#figure-uc-2-clinic-staff) | Mostly built. Not built: login by role (#91), service status (#54), the three numbers. The board has no cancel button or settings screen yet |
| SD-1 | Sequence: join by USSD | [sequences.md](sequences.md#figure-sd-1-join-the-queue-by-ussd) | Built (#53, PR #105). Never yet run through Africa's Talking |
| SD-2 | Sequence: the "come now" text through the outbox | [sequences.md](sequences.md#figure-sd-2-the-come-now-text-through-the-outbox) | Built (#52, PR #110), sending through Nalo. Delivery reports not built |
| SD-3 | Sequence: two nurses call next at the same moment | [sequences.md](sequences.md#figure-sd-3-two-nurses-call-next-at-the-same-moment) | Built |
| SD-4 | Sequence: the offline board replays its taps | [sequences.md](sequences.md#figure-sd-4-the-offline-board-replays-its-taps-on-reconnect) | Built |
| AD-1 | Activity: one patient's visit, every way it can end | [patient-visit.md](patient-visit.md#figure-ad-1-one-patients-visit) | Built |
| ST-1 | States: the ticket | [ticket-states.md](ticket-states.md#figure-st-1-the-ticket) | Built |
| ST-2 | States: the "come now" text (`smsStatus`) | [ticket-states.md](ticket-states.md#figure-st-2-the-come-now-text) | Built (#52, PR #110), except the moves that need delivery reports |
| DF-1 | Data flow across the trust boundaries, and where phone numbers live | [data-flow.md](data-flow.md#figure-df-1-data-across-the-boundaries) | Built, except delivery reports (the dotted arrow) |
| DP-1 | Deployment: development on a laptop | [deployment.md](deployment.md#figure-dp-1-development-today) | Running, the worker included. The ngrok tunnel is not set up: no Africa's Talking account |
| DP-2 | Deployment: the demo host | [deployment.md](deployment.md#figure-dp-2-the-demo-host-planned) | Planned in #113, on the fallback host (Azure for Students) |

**How each figure marks what is not built yet.** The last column above is the short answer; each caption says more. The drawing styles differ by kind of diagram:

- **Flowcharts** (C4-3, AD-1, DF-1, DP-1, DP-2): a dashed border or a dotted arrow on a part means designed (or, for hosting, planned) and names its issue; solid means built and on `main`. A dashed box drawn around a group is a boundary, not a part.
- **Use cases** (UC-1, UC-2): a dashed border on a use case means designed. Dotted arrows are «include» and «extend», as in UML.
- **Sequences and states** (SD-1 to SD-4, ST-1, ST-2): Mermaid can't dash these, so the caption, and the label of the step or move itself (for example `(designed, not built)` in ST-2), say what is designed.
- **C4-1 and C4-2** draw the whole system as designed, and their captions name what is not built. A dotted arrow there is either a step done in person or the delivery report, which is designed and not built; the label says which.

The outbox delivers at least once, so a patient may sometimes get the same text twice; no figure promises a single send.

**USSD on 6 Dec, texts on 9 Dec.** The USSD adapter (#53, PR #105) and the "come now" texts (#52, PR #110) merged after these figures were drawn, and the figures were brought up to date on 10 Dec (#112). Two things changed from the design. Texts go out through **Nalo**, not Africa's Talking, because the team has a Nalo account and no Africa's Talking account. Africa's Talking remains the USSD format only: no session has gone through it yet, and the demo plays USSD with `scripts/ussd.sh` (PR #109). Delivery reports are not built, because the contract's report route takes Africa's Talking's format and Nalo's differs.

## Which figure shows which requirement

Built from the **Covers:** lines by a script, so it lists only what a figure tags. A requirement here is drawn, not necessarily built: check the figure's built or designed column.

| Requirement | Figures |
|---|---|
| FR01 | [C4-1](../c4.md), [AD-1](patient-visit.md), [SD-1](sequences.md), [UC-1](use-cases.md) |
| FR02 | [AD-1](patient-visit.md), [ST-1](ticket-states.md), [UC-1](use-cases.md) |
| FR03 | [C4-1](../c4.md), [C4-2](../c4.md), [AD-1](patient-visit.md), [UC-1](use-cases.md) |
| FR04 | [C4-2](../c4.md), [UC-1](use-cases.md) |
| FR05 | [C4-1](../c4.md), [AD-1](patient-visit.md), [ST-1](ticket-states.md), [UC-2](use-cases.md) |
| FR06 | [AD-1](patient-visit.md), [SD-1](sequences.md), [UC-1](use-cases.md) |
| FR07 | [SD-1](sequences.md), [UC-1](use-cases.md) |
| FR08 | [C4-3](../c4.md), [SD-1](sequences.md), [UC-1](use-cases.md) |
| FR09 | [C4-1](../c4.md), [C4-2](../c4.md), [C4-3](../c4.md), [AD-1](patient-visit.md), [SD-2](sequences.md), [ST-1](ticket-states.md), [ST-2](ticket-states.md), [UC-1](use-cases.md) |
| FR10 | [AD-1](patient-visit.md), [SD-2](sequences.md), [ST-1](ticket-states.md) |
| FR11 | [AD-1](patient-visit.md), [ST-1](ticket-states.md), [UC-2](use-cases.md) |
| FR12 | [AD-1](patient-visit.md), [SD-3](sequences.md), [ST-1](ticket-states.md), [UC-2](use-cases.md) |
| FR13 | [AD-1](patient-visit.md), [ST-1](ticket-states.md), [UC-2](use-cases.md) |
| FR14 | [AD-1](patient-visit.md), [ST-1](ticket-states.md), [UC-2](use-cases.md) |
| FR15 | [AD-1](patient-visit.md), [ST-1](ticket-states.md), [UC-2](use-cases.md) |
| FR16 | [UC-2](use-cases.md) |
| FR17 | [AD-1](patient-visit.md), [ST-1](ticket-states.md), [UC-2](use-cases.md) |
| FR18 | [C4-2](../c4.md), [C4-3](../c4.md), [SD-3](sequences.md), [UC-2](use-cases.md) |
| FR19 | [UC-2](use-cases.md) |
| FR20 | [C4-1](../c4.md), [C4-2](../c4.md), [C4-3](../c4.md), [AD-1](patient-visit.md), [SD-2](sequences.md), [ST-2](ticket-states.md), [UC-1](use-cases.md) |
| FR21 | [AD-1](patient-visit.md), [SD-4](sequences.md), [ST-1](ticket-states.md), [UC-1](use-cases.md) |
| FR22 | [C4-2](../c4.md), [SD-3](sequences.md), [SD-4](sequences.md), [UC-2](use-cases.md) |
| FR23 | [SD-4](sequences.md), [UC-2](use-cases.md) |
| FR24 | [AD-1](patient-visit.md), [SD-2](sequences.md), [SD-4](sequences.md), [ST-2](ticket-states.md), [UC-1](use-cases.md) |
| FR25 | [SD-4](sequences.md), [ST-1](ticket-states.md), [UC-2](use-cases.md) |
| FR26 | [UC-2](use-cases.md) |
| FR27 | [C4-3](../c4.md) |
| FR29 | [UC-2](use-cases.md) |
| FR30 | [UC-2](use-cases.md) |
| FR31 | [UC-1](use-cases.md) |
| NFR01 | [DP-1](deployment.md), [DP-2](deployment.md), [SD-1](sequences.md) |
| NFR02 | [SD-3](sequences.md) |
| NFR03 | [C4-3](../c4.md), [SD-1](sequences.md) |
| NFR04 | [SD-2](sequences.md) |
| NFR05 | [C4-2](../c4.md) |
| NFR06 | [DP-2](deployment.md), [SD-4](sequences.md) |
| NFR07 | [DP-2](deployment.md) |
| NFR08 | [C4-2](../c4.md), [C4-3](../c4.md), [SD-1](sequences.md), [SD-3](sequences.md), [SD-4](sequences.md), [ST-1](ticket-states.md) |
| NFR09 | [C4-2](../c4.md), [SD-2](sequences.md), [ST-2](ticket-states.md) |
| NFR10 | [SD-4](sequences.md) |
| NFR11 | [C4-3](../c4.md), [DP-2](deployment.md) |
| NFR17 | [DF-1](data-flow.md) |
| NFR18 | [C4-3](../c4.md), [DF-1](data-flow.md) |
| NFR19 | [C4-3](../c4.md) |
| ACC01 | [C4-1](../c4.md), [SD-1](sequences.md), [UC-1](use-cases.md) |
| ACC02 | [C4-1](../c4.md), [AD-1](patient-visit.md), [UC-2](use-cases.md) |
| USE01 | [UC-2](use-cases.md) |
| USE02 | [ST-1](ticket-states.md) |
| USE03 | [SD-1](sequences.md) |
| USE04 | [SD-1](sequences.md) |
| USE05 | [AD-1](patient-visit.md), [SD-1](sequences.md) |
| USE06 | [AD-1](patient-visit.md), [UC-2](use-cases.md) |
| SEC01 | [DF-1](data-flow.md) |
| SEC02 | [DF-1](data-flow.md) |
| SEC03 | [DF-1](data-flow.md) |
| SEC04 | [DF-1](data-flow.md) |
| SEC05 | [DF-1](data-flow.md) |
| SEC06 | [C4-3](../c4.md), [UC-2](use-cases.md) |
| SEC07 | [SD-3](sequences.md), [UC-2](use-cases.md) |
| SEC08 | [C4-1](../c4.md), [C4-3](../c4.md), [DF-1](data-flow.md), [DP-2](deployment.md), [SD-1](sequences.md) |
| SEC10 | [C4-2](../c4.md), [DF-1](data-flow.md), [DP-2](deployment.md) |
| SEC11 | [C4-3](../c4.md) |
| SEC12 | [DF-1](data-flow.md), [UC-1](use-cases.md) |
| UST01 | [AD-1](patient-visit.md), [SD-1](sequences.md) |
| UST02 | [UC-2](use-cases.md) |
| UST03 | [UC-2](use-cases.md) |
| UST07 | [AD-1](patient-visit.md), [SD-2](sequences.md), [ST-2](ticket-states.md) |
| CON01 | [C4-1](../c4.md) |
| CON02 | [C4-1](../c4.md), [DP-1](deployment.md) |
| CON07 | [C4-2](../c4.md), [C4-3](../c4.md), [DP-1](deployment.md), [DP-2](deployment.md) |
| CON08 | [SD-1](sequences.md) |
| CON12 | [DF-1](data-flow.md) |
| CON13 | [C4-1](../c4.md), [SD-2](sequences.md), [UC-1](use-cases.md) |
| CON15 | [DF-1](data-flow.md) |

**Not shown in any figure (27):** FR28, NFR12 to NFR16, ACC03 to ACC10, USE07, SEC09, UST04 to UST06, CON03 to CON06, CON09 to CON11, CON14. Most are about the look of the screens, testing, process or the course's rules, which a design diagram does not show. The [traceability matrix](../../requirements/traceability.md) has a Diagram column waiting on this issue; this table is what can fill it.

## Checking the diagrams

Each file renders with the Mermaid CLI, which stops with an error if a block doesn't parse. From the repo root:

```bash
PUPPETEER_EXECUTABLE_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" pnpm dlx @mermaid-js/mermaid-cli -i docs/architecture/diagrams/sequences.md -o /tmp/sequences.svg
```

It writes one SVG per block (`/tmp/sequences-1.svg` and so on). The Chrome path is the macOS one; elsewhere, use your own. Two traps found while drawing these: a `#` inside sequence-diagram text cuts the label short (write "issue 52", not the issue link), and `call` can't be a flowchart node's name.
