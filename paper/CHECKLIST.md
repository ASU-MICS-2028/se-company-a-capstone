# Paper checklist: every claim, its source, and a box to tick

Issue #13. The draft in `main.tex` was written by Claude Code. The lecturer allowed this on 14 Dec, provided we check every fact and reword the text ourselves. Tick a box only when you have opened the source, matched the claim to it, and reworded the sentence in your own words.

Each line in `main.tex` that states a fact has a `% src:` comment naming the same source.

"Lit report" means Joseph's literature and datasets report ("Twɛn literature and datasets.md", 10 Dec). It is not in the repo. Ask Joseph for a copy.

## Still to do before submission (the `\todo` markers in the PDF)

- [x] Totals and bounds over all rounds (abstract, Table 1, conclusion): 32,550 taps, bound 9.20e-05; 18,346 tickets, 1.63e-04; 128 conflicts, 0.023; 307 runs, 0.010. Done 17 Dec from RESULTS.md (PR #152).
- [x] H4: measured cells on the 14 to 16 Dec MTN trace (Results, RQ3; Evaluation, runs and deviations). Done 17 Dec from RESULTS.md H4 and results-measured/README.md.
- [x] H4 after the burst runs 26 to 74 (abstract, method, Table 1, RQ3, holds, limits, conclusion; figure 1 redrawn): 37,399 taps, 8.01e-05; 21,333 tickets, 1.40e-04; 141 conflicts, 0.021; 354 runs, 0.008; H4 73 of 73, CP lower 0.951; holds 71. Done 17 Dec from RESULTS.md after the talk.
- [x] Network probe numbers from the full file `probe-mtn-2026-12-14.csv` and out/probe_by_period.csv. Done 17 Dec.
- [x] ACM Digital Library query for gaps 1 to 3. Done 17 Dec through Crossref, limited to ACM DOIs (10.1145): 14 queries, 264 distinct papers, every title screened, 11 abstracts read; plus all 113 PaPoC papers Crossref lists (2015 to 2026), titles screened. No paper measures duplicate or conflict rates after offline sync or studies idempotency keys or outboxes in clients. Closest: ODK Tables (Brunette et al. 2013), DeRenzi et al. 2007 (NSDR), Edwards 1997 (UIST). Script and hit lists in paper/lit-search/. Titles and abstracts only; IEEE Xplore and Scopus not searched.
- [ ] UX evaluation lines (heuristic evaluation, walkthrough, SUS) if #30 has results.
- [x] Henry: confirm the notice to the Technion SEE team was sent. (Sent; no reply yet, 17 Dec. The paper says we are waiting for a reply.)
- [ ] Name the target 2027 ACM conference (plans/13 "Done when").
- [x] Each author confirms in the AI-use declaration that they checked and reworded their sections. Joseph Etse confirmed for the team on 17 Dec; the red marker was removed.
- [ ] Agree the author order (now alphabetical by surname) and the title. Author order agreed on 17 Dec: Micheal Boadi, Joseph Etse, Henry Kofi Brandoh, Liza Aikins, Eric Sunu, Kobina Opei Jr. Title still to confirm.

## Round 3 (added 16 Dec, from `experiment/results-v3/README.md`)

- [ ] Round 3 ran on 15 Dec: S1 to S8 at 10 runs each, X2 (new), S9, core runs 6 to 10, online-only board (12 cells × 5), add-on ablations. Source: results-v3 intro and "Files".
- [ ] Dry worker: runs the worker's queue step and hold check every 2 s, never sends; `sent` is 0 in all 50 files. Source: "No SMS was sent".
- [ ] lost-replies-many: reply dropped on about half of requests (toxicity 0.5), 20% walk-ins. Source: "A1".
- [ ] X2 set-up and result: full design 10 of 10; under A2 the second patient was also called in 5 of 5. Source: "X2".
- [ ] Online-only build and its message text ("Not saved: no connection. Do it again when the connection is back."). Source: "Online-only board".
- [ ] Core runs 6 to 10: 6,612 taps (2,202 + 2,207 + 2,203) over 60 passes; 0 lost, duplicated, silent_diff_intent; conflicts 41 expected and shown (23 + 17 + 1). One tap-time check failure (cut-300 run 8, 1.44 s) is not mentioned in the paper. Source: "Core grid runs 6 to 10", "Tests".
- [ ] Table 2 (scenarios): all 10/10 except S3c 9/10; S3 rerun 30/30. Row wording shortened from the README's checks. Source: "Special scenarios against the plan".
- [ ] S3c failure: old ticket issued 4 min 50 s before the tap; fix picks older tickets. Source: "S3: the failed run and the fix".
- [ ] S7: cloud stops at B-900, desk B-901 onwards, no clash; the cloud's 901st ticket fails with a server error, USSD shows the generic apology. Source: S7 note; "Differences" 4.
- [ ] S8: held once, 120.01 to 120.36 s after the last good poll, released on the first pending=0 poll; no text due and unheld while held. Source: S8 row and "S8 timings".
- [ ] S9: 5 min (3 runs), 30 min (3), 116.6 min (1 run); 0 lost, duplicated, silent. Source: "S9".
- [ ] Online-only: cut-300 1,127 of 1,152 lost, 732 silent_diff_intent ("tickets in a state that did not match the nurse's taps"); flapping-300 729 of 1,248; lost-replies-300 0 lost, 1,119 "not saved"; flapping "duplicates" 10 (size 100) and 37 (16 + 21, size 300) were requests that reached the server before the drop; 0 extra events against intended.json. Source: "Online-only board".
- [ ] A1: alone 0 extra events (25 and 100 cells, 5 runs each); A1 + A2: 26 and 84 extra calls, silent_diff_intent 19 and 70. Source: "A1".
- [ ] A4: 1.5 s tap gaps, about 2.6 min outage; full design 5 holds per cell, 221 and 220 s held in total; A4 0 holds; A4 ticks with texts due and not held 395 and 392 (all ticks); most due at once 41 and 43. Source: "A4".
- [ ] H3 verdict: "not supported as stated" (RESULTS.md H3, 4 of 5 ablations show a failure): A2, A3, A4 fail on their own; A1 only with A2. The paper now uses the same wording.
- [ ] Discussion: "the key is a second line of defence ... only a replayed call next can act twice". **Our reading** of the A1 note ("no other board command can do harm twice"). Decide whether to keep it.
- [ ] Deviations and threats: S3/S4 move the board's clock only; S9 tap spacing 60 or 72 s; online-only build does not simulate redoing; oracle check 4 overstates recalled tickets; oracle checks 1 and 2 cannot score A1 or walk-ins. Source: "Differences from the plan" 3, 6, 7; "Oracle check 4"; A1 note.
- [ ] SMS now goes through the shared class gateway (the paper never named Nalo). Source: `decisions/2026-12-15-send-texts-through-the-shared-class-gateway.md`.

## Abstract and introduction

- [ ] Korle-Bu: 56.4% of 274 sampled outpatients waited 120 min or more; Monday visits and early-morning arrival went with longer waits; times self-reported in an interviewer questionnaire; authors call for digital queue management. Source: lit report "Waiting-time statistics"; Elemoah et al. 2025; `docs/ux/research/findings.md`.
- [ ] Cape Coast: unstable internet (about 58%) and erratic power (55%) named as LHIMS problems. Source: lit report; Amoateng and Achampong 2024.
- [ ] October 2025 LHIMS breakdown: Komfo Anokye, Ejisu and Suntreso back to folders and exercise books, long queues, lost records. Source: lit report; MyJoyOnline, 24 Oct 2025.
- [ ] Our survey: two staff respondents said cuts are weekly, one monthly. Source: `docs/ux/research/findings.md` F11 (B7). Check that B7 is the staff survey.
- [ ] The health centre we visited runs on paper. Source: findings.md F5, F11.
- [ ] What Twɛn does (USSD, web, front desk; ticket, predicted wait, one "come now" text). Source: `README.md` "What we're building".
- [ ] RQ1 to RQ3 wording. Source: `docs/quality/offline-board-experiment.md` "Research questions".
- [ ] 354 outage runs; 37,399 taps; 0 lost, 0 duplicated; bound 8.01e-05; 141 conflicts all shown; 0 of 21,333 silent differences; H4 73 of 73 runs within 60 s. Source: `experiment/analysis/RESULTS.md` "Size of the data", H1, H2, H4 and RQ1 tables. (Was 140 runs, 15,505 taps, 1.93e-04, 76 conflicts before the final analysis, and 307 runs, 32,550 taps, 128 conflicts, H4 26 of 26 before the burst runs.)
- [ ] A2/A3: largest step-time error bigger in every paired run, up to 13.2 s (13.222 round 1, 13.23 round 2). Source: RESULTS.md ablations table.
- [ ] Conclusion: catch-up at most 33.1 s in rounds 1 to 3 (results-v2 lost-replies-300 max 33.11); measured: 73 of 73 size-100 runs within 60 s, measured-300 9 of 10. Source: RESULTS.md RQ3 table and H4.
- [ ] Call centre: GBM 25% lower MAE than naive. Source: `intelligence/RESULTS.md` real-data notes.

## Background and related work

Only sources the lit report marks V or V-abs are cited, plus the eight in the existing `references.bib` (checked by the team on 1 and 5 Dec, `decisions/2026-12-01-paper-research-question.md`). Every DOI below resolved on doi.org on 15 Dec.

- [ ] Kleppmann 2019 (local-first). The lit report marks it M (DOI not re-checked); the repo decision says it was checked on 1 Dec, and the DOI resolved on 15 Dec.
- [ ] Baquero 2017 (pure op-based CRDTs, arXiv 1710.04469), V.
- [ ] Peritext 2022: convergence does not guarantee the user's intent survives. V.
- [ ] Simba (EuroSys 2015) and Go et al. (FAST 2015): real mobile apps mishandle consistency under failure. V. Go et al. has no DOI in the bib; the authors are from memory, so check them on the USENIX page.
- [ ] Alquraan et al. OSDI 2018: most partition failures deterministic, triggered by isolating a single node; partial partitions a separate class. V. Authors from memory: check them on the USENIX page.
- [ ] Elle (Kingsbury and Alvaro): checks a recorded history. V. The lit report says the year and author order are disputed (2020 vs 2021); we cite the arXiv version, 2020.
- [ ] Stoica et al. SOSP 2024: 70 incidents traced to retry bugs. V.
- [ ] "Exactly-once = at-least-once delivery plus deduplication": a general statement with no citation (lit report theme map).
- [ ] PWAs: Biørn-Hansen 2017, Majchrzak 2018. V.
- [ ] Hybrid logical clocks: Kulkarni 2014. V. Haseeb 2025 and Bondavalli 2010 from the existing bib.
- [ ] Twɛn orders events by a per-clinic counter. Source: `decisions/2026-11-27-event-seq-comes-from-a-per-clinic-counter.md`.
- [ ] CHT docs quote ("a natural and unavoidable part of working in a distributed system"), saved changes can disappear. V. Check the quote on the page.
- [ ] DHIS2 deletes sync-error records after 24 h by default. V-abs.
- [ ] Google Open Health Stack offline sync guideline. V.
- [ ] Upwelling (conflict UI for documents). V. Cited as Ink & Switch; add the named authors if the page lists them.
- [ ] "None of these sources reports a measured rate of duplicates or lost actions". Source: lit report summary and gap 1.
- [ ] Walker 2022 (models did not transfer), Li 2023 (gradient boosting, children's hospital): existing bib.
- [ ] Ang 2016: more than 30% lower MSE than the best rolling average, queueing estimates as features. V.
- [ ] Kuo 2020: ANN, SVM and gradient boosting about the same, about 20% lower MSE. V.
- [ ] Curtis 2018: elastic net beat gradient boosting at a walk-in radiography facility. V.
- [ ] Sun 2012: quantile regression, median absolute error 11.9 min. V.
- [ ] Pak 2021: report the share underpredicted. V.
- [ ] Koenker and Bassett 1978, Gneiting and Raftery 2007, Romano 2019 (arXiv; the NeurIPS venue was "from memory" in the lit report, so we cite arXiv). V.
- [ ] Green 2006: Erlang C and its limits. V (volume number from memory in the lit report; the bib has the book and pages from Crossref).
- [ ] Afrane and Appah 2014: only Ghanaian OPD queueing paper found; planned doctor numbers (8 against 5 on duty). V. Low-tier journal.
- [ ] Armony 2009 and Dong 2019: corrected DOIs (10.1287/opre.1080.0533, 10.1287/mnsc.2018.3048). Dong: volume 65, issue 5, 2019 per the lit report (issue from memory); Crossref gives the online date as 2018.
- [ ] Thompson 1996: actual wait did not predict satisfaction; perceived wait and information did. V.
- [ ] Linde 2019: one-way SMS trials in Africa "vary widely in effect" (the lit report gives I² of 85%). V.
- [ ] Six gaps, each "we found no…". Source: lit report "Six gaps". Wording kept to "we found no".
- [ ] Not cited, on purpose: the 30 to 35 million OPD visits figure, IdempotencyBench, the IODA 7,026 h figure, the IETF Idempotency-Key draft (no status in the lit report), Bailis I-confluence and other "M" sources, Afrobarometer and WHO figures (snippet grade).

## System design and architecture

- [ ] Modular monolith, hexagonal core, ports for SMS and predictor only; transactional outbox; at-least-once delivery. Source: `decisions/2026-11-24-architecture-modular-monolith-with-hexagonal-core.md`.
- [ ] Synchronous endpoints, one transaction per request; clinic row locked first; two nurses call two different patients. Source: `decisions/2026-11-24-backend-stack-sync-fastapi-and-postgres.md`, `decisions/2026-12-01-every-write-locks-the-clinic-first.md`.
- [ ] React and TypeScript PWA polling the event log. Source: README badges; architecture decision.
- [ ] Local copy, outbox, Idempotency-Key, occurredAt (one minute leeway, 422; day-closed 409), call this ticket, ticket-conflict 409, B-901 to B-999 and the 900 ceiling, text hold (two minutes quiet or pending above 0; resume on pending=0). Source: `decisions/2026-11-30-offline-staff-board-works-from-a-local-copy-and-replays-on-reconnect.md`, `decisions/2026-12-01-offline-replay-backend-rules.md`.
- [ ] 10 s request limit since round 2. Source: `experiment/results-v2/README.md` (#126).
- [ ] Availability: 0.966 cloud-only, 0.9989 with the offline board (demo host), 0.9795 worst case. Source: `docs/quality/availability-and-reliability.md`.
- [ ] Predictor port inputs and output. Source: `docs/intelligence/model-card.md`. Naive rule and ±25% band: `docs/architecture/predictor-interface.md`. GBM served by default since 17 Dec, naive as fallback: `decisions/2026-12-17-serve-the-learned-wait-model-by-default.md`, predictor-interface.md lines 68-69. (The model card line 11 still says "not wired"; PR #157 touches the model card, so it is left for that PR or a follow-up.)

## Methodology

- [ ] Six people, four sprints 16 Nov to 10 Dec (16–22 Nov, 23–29 Nov, 30 Nov–6 Dec, 7–10 Dec), instructor as Product Owner. Source: `docs/scrum/` backlogs and retro; `decisions/2026-11-23-product-owner-is-the-instructor.md`.
- [ ] Double Diamond inside Scrum. Source: `decisions/2026-11-18-double-diamond-inside-scrum.md`.
- [ ] CI: lint, unit tests, contract lint, integration tests. Source: `.github/workflows/`.
- [ ] Two interviews on 23 Nov; surveys closed with 9 responses (3 patients, 5 staff, 1 administrator). Source: findings.md.
- [ ] F5, F11, F14 as stated. Source: findings.md.
- [ ] Offline board moved to Must on 29 Nov. Source: offline board decision "Context".
- [ ] "One clinic sends a few writes a second": from the clinic-lock decision ("At a few writes a second for one clinic").

## Evaluation

- [ ] H1 to H5 wording. Source: offline-board-experiment.md.
- [ ] Set-up: Playwright, Toxiproxy, USSD joins every 2 to 6 s, cancels in a third of runs (seed % 3 == 0), PostgreSQL 17.12, reset before every pass, no SMS worker, two passes per run, 150 seeded tickets. Source: `experiment/results/README.md`.
- [ ] Taps every 250 ms; 300-action outage lasted 103 to 137 s. Source: `experiment/analysis/CAVEATS.md`.
- [ ] Oracle written by someone who did not build the board. Source: offline-board-experiment.md "Measures".
- [ ] Bound formula 1 − 0.05^(1/n); exact Wilcoxon, paired by cell and seed. Source: RESULTS.md.
- [ ] Round 1: 16 cells × 5, ablations on cut-25 and lost-replies-25 × 5. Round 2: 12 cells, two fixes. Source: results READMEs.
- [ ] Deviations. Source: results/README.md "Deviations"; CAVEATS.md.

## Results

- [ ] Table 1 numbers (37,399; 21,333; 141; 354 runs; bounds 0.000080, 0.000140, 0.021, 0.008). Source: RESULTS.md RQ1 table, "all rounds" rows, and the per-run note.
- [ ] silent_diff_vs_ref in round 3 (269) and the measured cells (345), not traced run by run; three measured-5 runs with differences had no cancels. Source: RESULTS.md H2; results-measured/README.md.
- [ ] silent_diff_vs_ref: 1,733 in round 1 (script artefact), 24 in round 2, all in the 5 runs with patient cancels. Source: CAVEATS.md; results-v2/README.md.
- [ ] A2/A3: 10 of 10 pairs, p = 0.002 each round. Full design p50 0.02 s, p99 0.047 s (round 2). A3 median 8.2 s (8.223), max 13.2 s. A2 p90 8.6 s (8.635). Source: RESULTS.md ablation and tap-time tables, results-v2 rows.
- [ ] "In a real outage the stored time would move by the outage length": **our inference from the mechanism**, not measured. Decide whether to keep it.
- [ ] Rounds 1 and 2, A1: exactly one action reached the server in each lost-replies pass. Source: CAVEATS.md. (The paper no longer repeats CAVEATS' "recall and walk-ins are not repeat-safe"; round 3's README says no other command can do harm twice.)
- [ ] Catch-up: rounds 1 to 3 all within 60 s; max 33.1 s; measured-300 9 of 10 within 60 s (run 1 91.7 s after 563.6 s; run 10 15.7 s after a 31.7-min wait, second try); H4 73 of 73, CP lower 0.951, slowest 33.2 s; burst cell 72 runs (43 and 44 left out, laptop slept), 55 at 0.02 s or less, 17 at 20.3 to 29.5 s; 15 failure runs, 3 to 7 times each. Figure 1 is still rounds 1 and 2 (out/fig1 has overlapping panel titles); round 2 cut-300 median 24.1 s (24.12); flapping 100/300 about 0 s; 5-action cells about 11.5 s against about 5 s. Source: RESULTS.md RQ3; CAVEATS.md.
- [ ] Holds: 71 (58 quiet, 13 pending); 61 closed, ended -110.65 to +0.02 s from the outbox emptying, longest 1,786.7 s (measured-300/10); 10 open at export, started -0.21 to +0.01 s. Source: RESULTS.md H5, holds table; CAVEATS.md.
- [ ] Probe, second file (14 Dec 14:17 to 16 Dec 14:35): 15,033 checks, 97.71% answered, median 188.7 ms, 15 failure runs, longest by count 189 checks (1,891 s, Mon 14 Dec afternoon), longest by time 3,022 s (55 checks, Tue 15 Dec night). Both files: 70.1 h, 25,253 checks, about 12 working-day hours; working day 95.2% (0.95165) against 98.5% (0.98483), 5.83 against 2.57 bursts per 10 h; 340 of 344 failures in the second file were name lookups. Source: out/probe_by_file.csv, out/probe_by_period.csv; RESULTS.md bursts table; CAVEATS.md.
- [ ] Simulated days: 475 tickets, 5 doctors, 5-min consultations (Afrane and Appah via the proposal); 56.5% against 56.4%; 150/50/50 days; 23,602 test patients. Source: model card; intelligence/RESULTS.md.
- [ ] GBM 11.76 (11.8), naive 34.19 (34.2), M/M/c 34.13 (34.1); 80% coverage 0.797; 66% gain is an upper bound; naive with the true 5 min scored 3.50 against GBM 3.8 on the simple generator; ranking holds in every setting; phone joiners 7.6 to 16.6. Source: intelligence/RESULTS.md.
- [ ] Call centre: Jan–Aug 214,373 calls, Sep–Oct calibration, Nov–Dec 59,879 calls; mean wait 1.11, median 0.33, 39.6% answered at once; MAE 0.65 / 0.87 / 0.70; 25% and 7%; linear quantile 0.66; M/M/c beat naive here. Source: intelligence/RESULTS.md.
- [ ] Table 2 numbers. Source: model card "How well it works".

## Discussion, ethics, threats, conclusion

- [ ] A2 did not call the wrong patient because with fixed tickets and few cancels the server's "next" matched the nurse. Source: CAVEATS.md.
- [ ] Early-morning effect the wrong way; 8.5% called before the range starts; not validated at a Ghanaian clinic. Source: model card "Limits".
- [ ] Text hold costs; no time limit; front-desk laptop must stay open. Source: backend rules decision, "Consequences".
- [ ] No real patient data; generated numbers; counts only; fake SMS adapter. Source: offline-board-experiment.md; results/README.md.
- [ ] Call-centre data holds customer ids and agents' first names; kept outside the repo; acknowledge and notify the SEE team. Source: `decisions/2026-12-15-check-the-models-on-real-call-centre-data.md`.
- [ ] Masked numbers on the device; numbers removed after 30 days; purpose notice; Act 843 (health data is special personal data). Source: offline board decision; `decisions/2026-12-03-*`; proposal §9.
- [ ] Web join: Ghanaian mobile numbers only, rate limit per client and per phone, daily cap per clinic; unverified numbers never reveal another ticket. Source: `decisions/2026-11-24-treat-web-phone-numbers-as-unverified.md`.
- [ ] No triage; fixed priority reasons; reasons never reach the model. Source: proposal §9; findings F12; model card.
- [ ] Threats list. Source: CAVEATS.md; lit report "Threats to validity"; offline-board-experiment.md.
- [ ] "A time-and-motion record of a Ghanaian OPD queue, which we did not find in the literature". Source: lit report gap 6.
- [ ] Acknowledgement wording (Ilan Guedj and Avi Mandelbaum, Technion SEE Center). Source: call-centre decision.
- [ ] AI-use declaration matches what happened (see `changes/2026-12-15-acm-paper-full-draft.md`).

## Final pass (17 Dec, PR for #13)

Items from the to-do list at the top whose lines are left untouched here, so this PR does not clash with #157:

- [x] UX evaluation lines: written from `docs/ux/evaluation/README.md` on PR #151's branch `30-expert-review` (not yet on `main`): AI expert inspection, 28 problems (0 at 4, 5 at 3, 14 at 2, 9 at 1), cognitive walkthrough, axe-core 0 violations on 17 page states; no user tests or SUS yet. Check again once #151 merges.
- [x] Target 2027 ACM conference: the paper proposes ACM COMPASS 2027. **Joseph to confirm.** No 2027 call was online on 17 Dec; the 2026 areas include "Systems and IoT for Sustainable Societies". Confirmed by Joseph Etse on 17 Dec.
- [x] New citation: Brunette et al. 2013, ODK Tables, DOI 10.1145/2442882.2442898 (checked on Crossref 17 Dec). Read in full on 17 Dec (authors' copy, odk-x.org/assets/files/dev-final34.pdf). Section 5.2.1: conflicts are found per row and the phone's user settles them by hand. Section 6 times the sync (table sizes 10 to 1000 rows; 1 to 100 simulated users) and gives no conflict or duplicate rates. The sentence in Background now says this.
- [ ] Two sentences that a `% src:` comment had swallowed are now printed: "Outage sizes were 5, 25, 100 and 300 staff actions" (Evaluation) and the rest of the threats paragraph from "The per-tap bounds treat taps as independent". Check them in the PDF.
