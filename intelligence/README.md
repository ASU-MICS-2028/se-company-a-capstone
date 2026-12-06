# intelligence/

The wait-time prediction part of Twɛn ([issue #9](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/9), [plan](../plans/9-intelligent-component-data-baseline-model-and-evaluation.md)).

**All data here is simulated.** No real patient data is used. The numbers come from published aggregates cited in the [proposal](../docs/proposal/drafts/twen-clinic-queue.md) (section 7), and anything we made up is marked `ASSUMPTION` in the code.

## Run it

```bash
cd intelligence
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt pytest ruff
.venv/bin/python generator.py      # simulate Monday to Friday and print a summary of each day
.venv/bin/pytest -q                # tests
.venv/bin/ruff check . --exclude .venv
```

## What is here

| File | What |
|---|---|
| `generator.py` | Simulates one clinic day: hourly Poisson arrivals with a dawn peak and a Monday effect, doctor absences, lognormal consultation times, first-come-first-served with several doctors |
| `tests/test_generator.py` | Checks the rules of the simulation (nobody seen before arriving, one patient per doctor at a time, about 475 patients a day, and bad settings refused) |
| `port.py` | Copy of the predictor port from `docs/architecture/predictor-interface.md`. Keep it the same as the doc |
| `snapshots.py` | For each simulated patient: what the backend knows when they join, and their real wait |
| `baselines.py` | Naive rule and M/M/c ([range decision](../decisions/2026-11-28-mmc-baseline-range.md)) |
| `evaluate.py` | Scores the methods on 50 test days: `.venv/bin/python evaluate.py` (about 40 s) |
| `tests/test_baselines.py` | Hand-worked naive and Erlang C examples, valid ranges, snapshots, scoring |

## Results so far (simulated data)

| Method | MAE (min) | Within 15 min | Inside range |
|---|---|---|---|
| naive | 8.4 | 0.839 | 0.923 |
| mmc | 8.3 | 0.840 | 0.549 |

M/M/c (fixed on 5 Dec after review) is as accurate as naive with a range a third as wide (12.6 against 42.1 minutes). Both are nearly perfect because the simulation is too simple: everyone waits at the clinic, nobody leaves, and doctors never pause ([learning](../learnings/a-simple-simulation-makes-the-naive-rule-almost-perfect.md)).

## Open question

The backend's start-of-day default is 17.5 minutes per consultation (staff survey, F9: 10 to 25 minutes). The generator uses 5 minutes (Obuasi study). The two sources disagree, and we need to pick one for the demo clinic.

## Still to do

1. Check the generator against published summaries (proposal ref [1]), and tune the `ASSUMPTION` values.
2. Add realistic effects (late or missing phone joiners, doctor breaks, calls out of order) so a model has something to learn.
3. Train the gradient-boosting model behind the [predictor interface](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/56) and compare.
4. Model card.
