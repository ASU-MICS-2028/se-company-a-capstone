# Burndown charts

| Sprint | Chart | Unit |
|---|---|---|
| Sprint 1 (16–22 Nov) | [sprint-1.svg](sprint-1.svg) | Work items closed (no point estimates existed) |
| Sprint 2 (23–29 Nov) | [sprint-2.svg](sprint-2.svg) | Story points, 41 committed |
| Sprint 3 (30 Nov–6 Dec) | [sprint-3.svg](sprint-3.svg) | Story points, 83 committed |
| Sprint 4 (7–10 Dec) | [sprint-4.svg](sprint-4.svg) | Story points, 38 committed |
| Sprint 5 (11–18 Dec) | [sprint-5.svg](sprint-5.svg) | Story points, 47 committed (estimated on 15 Dec); runs to 17 Dec |

To redraw them, run `python3 docs/scrum/burndown/burndown.py`. It uses only the standard library and writes SVG, because matplotlib wasn't installed on the machine that made them. SVG renders on GitHub and in Obsidian.

## Method

- **Remaining = committed size minus the size of every item finished by the end of that day.** The first point ("start") is the full commitment.
- **An item is finished when its Done-when is met**, which in practice means its PR is merged (the rule in [sprint-2-backlog.md](../sprint-2-backlog.md)). A merged PR that meets only part of the Done-when doesn't count.
- **Dates come from GitHub:** the `mergedAt` time of each PR (`gh pr list --state all --json number,mergedAt`) and the `closedAt` time of each issue. Times are UTC, which is Ghana time.
- **Ideal line:** a straight line from the commitment at the start to zero at the end of the sprint's last day.
- **Sprint 1** had no estimates, so every merged PR or closed issue counts as 1. Six PRs (#23–#28) merged on 18 Nov and no issue closed during the sprint, so the scope is 6 and the line drops to 0 that day. The chart shows when work landed, not how much. The retro's "12 PRs" also counts the three merged on 15 Nov (#19, #20, #22) and the three merged at 01:16–01:20 on 23 Nov (#31–#33), which fall outside 16–22 Nov.
- **Sprint 2:** the chart has an extra day, Mon 30 Nov, after the sprint end. Eleven PRs were merged together at 02:01–02:05 that night. Two of them finished committed items (#57 and #65, 5 points). Per-item evidence is in [sprint-2-review-and-retro.md](../sprint-2-review-and-retro.md).
- **Sprint 3:** the sizes were estimated on 3 Dec, when the backlog was written down (see [sprint-3-backlog.md](../sprint-3-backlog.md)). The chart runs to 6 Dec; the review is in [sprint-3-review-and-retro.md](../sprint-3-review-and-retro.md).
- **Sprint 4:** 18 of the 23 points done were merged on Sun 6 Dec, the day before the sprint began. The chart counts them from the end of Mon 7, so its first drop (38 to 20) is not work done that day. Nothing merged on 7 or 8 Dec. The review is in [sprint-4-review-and-retro.md](../sprint-4-review-and-retro.md).
- **Sprint 5:** the backlog and its sizes were written on 15 Dec (see [sprint-5-backlog.md](../sprint-5-backlog.md)). The ideal line runs to Fri 18 Dec; the actual line stops at 17 Dec, the day the repo was submitted. The review is in [sprint-5-review-and-retro.md](../sprint-5-review-and-retro.md).

The item list and dates are written into `burndown.py`, with the PR number next to each one. The script checks its own numbers (asserts at the bottom), so a wrong edit fails loudly.
