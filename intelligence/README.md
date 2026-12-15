# intelligence/

The wait-time prediction part of Twɛn ([issue #9](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/9), [plan](../plans/9-intelligent-component-data-baseline-model-and-evaluation.md)).

**No real patient data is used.** The clinic days are simulated from published aggregates cited in the [proposal](../docs/proposal/drafts/twen-clinic-queue.md) (section 7), and anything we made up is marked `ASSUMPTION` in the code. One real, non-health dataset (a 1999 bank call centre) is used only to test the methods; it is downloaded outside the repo, never committed ([decision](../decisions/2026-12-15-check-the-models-on-real-call-centre-data.md)).

## Run it

```bash
cd intelligence
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt pytest ruff
.venv/bin/python generator.py      # simulate Monday to Friday and print a summary of each day
.venv/bin/pytest -q                # tests (about 10 s)
.venv/bin/ruff check . --exclude .venv
OMP_NUM_THREADS=2 .venv/bin/python evaluate.py   # train and compare everything (about 90 s), writes results/ and models/
.venv/bin/python figures.py        # paper figures into figures/
.venv/bin/python learned.py        # the served model on a few example snapshots
```

Real-data check: `.venv/bin/python realdata.py fetch ~/twen-data/bank`, then run `evaluate.py` with `TWEN_BANK_DIR=~/twen-data/bank/`.

## What is here

| File | What |
|---|---|
| `generator.py` | Simulates one clinic day: hourly Poisson tickets with a dawn peak and a Monday effect, doctor absences, late starts and breaks, phone joiners who arrive later or never, priority moves, lognormal consultation times. `SIMPLE` switches the realistic effects off |
| `snapshots.py` | For each simulated patient: what the backend knows when they take a ticket (open tickets of absent patients included), and their real wait |
| `port.py` | Copy of the predictor port from `docs/architecture/predictor-interface.md`. Keep it the same as the doc |
| `baselines.py` | Naive rule and M/M/c as port adapters ([range decision](../decisions/2026-11-28-mmc-baseline-range.md)) |
| `models.py` | Every method as arrays (naive, M/M/c, GBM point, GBM quantile, linear quantile, conformal), and the metrics |
| `evaluate.py` | Trains on 150 days, calibrates on 50, tests on 50; runs the sensitivity settings and the real-data check |
| `learned.py` | The served model behind the port (`method: gbm`), runnable on its own |
| `realdata.py` | Fetches the Anonymous Bank call-centre data and turns calls into snapshots |
| `figures.py` | Greyscale ACM-column figures from `results/results.json` |
| `models/` | `wait_gbm.joblib` and `wait_gbm.json` (the served model) |
| `results/results.json` | Every number from the last `evaluate.py` run |
| [`RESULTS.md`](RESULTS.md) | Notes and tables for the paper: every number and where it came from |
| `tests/` | Generator rules, baselines, snapshots, metrics by hand, the served model's ranges and speed |

Model card: [`docs/intelligence/model-card.md`](../docs/intelligence/model-card.md).

## Results (15 Dec 2026)

Simulated test days (50 days, 23,602 patients, realistic generator):

| Method | MAE (min) | Within 15 min | Waited >15 min longer than told | Inside 80% range | 80% width (min) |
|---|---|---|---|---|---|
| naive | 34.19 | 0.378 | 0.333 | n/a | n/a |
| mmc | 34.13 | 0.377 | 0.338 | 0.375 | 34.90 |
| gbm_point | 12.77 | 0.742 | 0.109 | n/a | n/a |
| linear_quantile_conformal | 17.26 | 0.584 | 0.206 | 0.830 | 51.90 |
| **gbm_quantile_conformal (served)** | 11.76 | 0.777 | 0.137 | 0.797 | 33.82 |

Real call-centre test months (Anonymous Bank, Nov to Dec 1999, 59,879 calls; not health data; 1-minute band):

| Method | MAE (min) | Within 1 min | Waited >1 min longer than told | Inside 80% range | 80% width (min) |
|---|---|---|---|---|---|
| naive | 0.87 | 0.755 | 0.113 | n/a | n/a |
| mmc | 0.70 | 0.764 | 0.135 | 0.627 | 1.28 |
| gbm_quantile_conformal | 0.65 | 0.788 | 0.158 | 0.832 | 2.04 |
| linear_quantile_conformal | 0.66 | 0.787 | 0.156 | 0.870 | 2.19 |

The learned model is ahead on both, but its 66% gain over naive on simulated days shrinks to 25% on the real queue ([learning](../learnings/a-big-win-on-simulated-days-mostly-measures-the-generator.md)). Full tables, sensitivity and notes: [RESULTS.md](RESULTS.md).

## Decisions

- [5-minute consultations, 17.5 as a sensitivity check](../decisions/2026-12-15-simulate-five-minute-consultations-and-check-17-5-as-sensitivity.md) (closes the old open question)
- [Serve a conformal GBM 10th to 90th percentile range; not wired into the backend yet](../decisions/2026-12-15-serve-a-conformal-gbm-10th-to-90th-percentile-range.md)
- [Check on real call-centre data; never commit it](../decisions/2026-12-15-check-the-models-on-real-call-centre-data.md)

## Still to do

1. Wire `LearnedPredictor` into the backend's `Learned` adapter (#51), if the team wants `PREDICTOR=gbm` for the demo.
2. Fix the early-morning effect: Korle-Bu's early arrivals wait longer, ours wait less (RESULTS.md, calibration).
3. Notify the Technion SEE team that we used Anonymous Bank, as its terms ask.
