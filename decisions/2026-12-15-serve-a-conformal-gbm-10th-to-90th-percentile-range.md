---
title: The learned predictor serves a conformalised gradient-boosting 10th to 90th percentile range, and stays in intelligence/ for now
date: 2026-12-15
status: superseded by 2026-12-17-serve-the-learned-wait-model-by-default.md
deciders: Henry Kofi Brandoh, Joseph Etse
issue: "#9"
ai_used: yes
---

# The learned predictor serves a conformalised gradient-boosting 10th to 90th percentile range, and stays in intelligence/ for now

**Superseded on 17 Dec:** the range rule here still stands, but the model no longer stays in `intelligence/`: the backend serves it by default. See [2026-12-17-serve-the-learned-wait-model-by-default.md](2026-12-17-serve-the-learned-wait-model-by-default.md).

## Context

The [predictor interface](../docs/architecture/predictor-interface.md) asks #9 for a learned adapter (`method: gbm`) and leaves four questions for Henry. We compared six methods on 50 simulated test days and on two months of real call-centre data ([RESULTS.md](../intelligence/RESULTS.md)). The interface doc proposes the 25th to 75th percentile. The literature report suggests a 10th to 90th range, and asks us to report how often patients wait longer than they were told (Pak et al. 2021).

## Decision

1. **Model:** one scikit-learn `HistGradientBoostingRegressor` per quantile (pinball loss), trained on simulated days. It was best on every measure on simulated days (MAE 11.8 min against 34.2 for naive) and on the call-centre data (0.65 min against 0.87 for naive and 0.70 for M/M/c).
2. **Range:** the **10th to 90th percentile**, each end moved out by 3.12 minutes so that 80% of waits fall inside on calibration days (conformalised quantile regression, Romano et al. 2019). On the test days 79.7% fell inside, with a mean width of 33.8 minutes. 8.5% of patients were called before the range started.
3. **Inputs:** the interface's 8 features, plus 3 the model computes from them: the naive minutes, the naive minutes counting only patients already here, and the M/M/c median. Trees cannot multiply and divide inputs, so we hand them the formulas (Ang et al. 2016 do the same with queueing estimates).
4. **Where it runs:** `intelligence/learned.py`, `LearnedPredictor`, which implements the port and runs without the rest of Twɛn (`python learned.py`). It is **not wired into the backend** in this change.

Answers to the interface doc's questions for Henry:

| Question | Answer |
|---|---|
| Are the 8 features the right ones? | Yes, plus 3 computed from them (point 3). Nothing more is needed from the backend |
| Dict of two quantile models? | Yes: `{"low", "high"}`, plus `"mid"` (the median) for the offline comparison. The conformal minutes are in `wait_gbm.json` |
| Which percentiles? | 10th and 90th, conformalised (point 2) |
| 50 ms at p95? | Yes: the test over 1,000 snapshots passes on a laptop |

## Options we rejected

- **25th to 75th percentile (the interface doc's draft):** half of patients would fall outside it by design, and a quarter would be called before its start. Kept for the offline comparison only.
- **GBM point model (squared error):** MAE 12.8 against 11.8 for the median model, and it gives no range.
- **Linear quantile regression:** easier to explain and nearly as good on real data (0.66 against 0.65 min), but much worse on simulated days (17.3 against 11.8 min). It stays in the comparison.
- **Wire it into the backend now:** the backend would need scikit-learn, scipy and the 1.2 MB model file, pinned to the same scikit-learn version, and Eric's `Learned` adapter would load a pickle. That is a dependency change to another workstream's service, a week before the deadline, for a "Should". The backend's naive default and its fallback are unchanged.

## Consequences

- `PREDICTOR=gbm` in the backend still falls back to naive (the `Learned` stub raises). To switch it on, #51 copies `with_derived` (three lines) into its adapter, adds `scikit-learn==1.10.0` to `backend/requirements.txt`, and loads `intelligence/models/wait_gbm.joblib`.
- The interface doc's model-file section and its draft 25th to 75th range should be updated by its owner if this decision is accepted.
- The model is trained on simulated days only. Its 66% gain over naive there is an upper bound; on real call-centre data the gain is 25%.

## AI use

Claude Code trained and compared the models, proposed the range and the inputs, and wrote the code, the tests and this file.
