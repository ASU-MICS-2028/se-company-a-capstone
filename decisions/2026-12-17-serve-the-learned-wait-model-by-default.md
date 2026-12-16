---
title: The backend serves the learned wait model by default
date: 2026-12-17
status: accepted
deciders: Joseph Etse
issue: "#9"
ai_used: yes
---

# The backend serves the learned wait model by default

## Context

Henry's model is trained and saved (`intelligence/models/wait_gbm.joblib`). On 50 simulated test days its mean error was 11.8 minutes against 34.2 for the naive rule, and on the real call-centre data 0.65 minutes against 0.87 ([RESULTS.md](../intelligence/RESULTS.md)). The [15 Dec decision](2026-12-15-serve-a-conformal-gbm-10th-to-90th-percentile-range.md) chose its range but kept it out of the backend, so the product still served the naive rule. We are presenting what we built on 17 Dec, and the product should run the model we evaluated.

## Decision

1. `PREDICTOR` defaults to `gbm`, in the code and in `deploy/compose.yaml`. `mmc` and `naive` can still be picked.
2. The backend's `Learned` adapter loads the model once at start-up and builds the same 11 inputs as `intelligence/learned.py`. On 2,000 random snapshots it gave the same ranges as Henry's `LearnedPredictor` in every case.
3. A queue list asks the model once for all its tickets (`predict_many`). One call takes about 6 ms, so asking per ticket would take about a second for 150 patients.
4. The naive rule stays as the fallback. If the model fails to answer or gives a bad range, the ticket says `method: naive` and the log says why. If the model file is missing or was saved with another scikit-learn version, the API does not start.
5. The backend pins `numpy==2.3.4` and `scikit-learn==1.10.0`, the versions the model was saved with. The image copies the two model files in.

## Options we rejected

- **Keep naive as the default:** the product would not run the model the paper reports on.
- **Ask the model per ticket:** too slow for a full morning queue (point 3).

## Consequences

- When the "come now" text goes out now depends on the model's range: the text goes once the low end is inside the patient's travel band.
- The model was trained on simulated days only. Its gain over naive there is an upper bound; on real data it was 25%.
- The 15 Dec decision's point 4 ("not wired into the backend") no longer holds; this file replaces it.

## AI use

Claude Code wired the model into the backend, wrote the tests and this file. Joseph asked for the change.
