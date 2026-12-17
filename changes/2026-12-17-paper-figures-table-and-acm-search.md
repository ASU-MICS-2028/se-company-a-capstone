---
title: "Paper: clearer figures, an architecture figure, a related-systems table, data availability and the ACM search"
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#<PR number, once open>"
ai_used: yes
---

# Paper: clearer figures, an architecture figure, a related-systems table, data availability and the ACM search

## What changed

- The catch-up figure now spans both columns, with one named panel per round (Round 1, Round 2, Round 3, Measured MTN trace) and one legend below. The tap-time figure is drawn from round 2 again (round 3 has no A2 and A3 runs), with dashes that tell A1 and A4 apart and the legend below.
- New figure in the overview: the parts of Twɛn and what passes between them (`paper/figures/architecture.py`).
- New table in related work: what happens to a conflict in local-first software, ODK Tables, the Community Health Toolkit, DHIS2 Android and Twɛn, and whether each reports measured rates. Each row uses only what the paper already cited.
- New "Data and code availability" section: the repo, the experiment tags and the scripts that rebuild the figures.
- The ACM search for gaps 1 to 3 is done: 14 Crossref queries limited to ACM DOIs (264 papers) and all 113 PaPoC papers Crossref lists. Nothing measures duplicate or conflict rates after offline sync. Two of the closest papers, DeRenzi et al. 2007 and Edwards 1997, are now cited. The script and hit lists are in `paper/lit-search/`. CHECKLIST line 14 is ticked.
- The paper is now 11 pages. Page 11 holds only the end of the references.

## Why

The figures were cramped and their labels overlapped. The other changes answer the paper's open checklist item (the ACM search) and make the paper easier to check (#13).

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for each change and reviews the paper |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Figures | Claude Code | Changed the layout code in analyse.py and wrote architecture.py; looked at each render and fixed overlaps |
| Related-systems table, availability section | Claude Code | Drafted both from sources the paper already cites and from the repo's tags and folders |
| ACM search | Claude Code | Wrote and ran the Crossref queries, screened the titles, read 11 abstracts, fetched the two new references' BibTeX from doi.org |

## How to check it

```
cd paper && tectonic -X compile main.tex
python paper/lit-search/acm_search.py   # reruns the 14 queries; Crossref results can shift over time
```

Open `paper/main.pdf`: the architecture figure is at the top of page 4, Table 1 sits in section 2, and the data availability section comes just before the AI use declaration.
