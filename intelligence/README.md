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

## Still to do

1. Check the generator against published summaries (proposal ref [1]), and tune the `ASSUMPTION` values.
2. Build the naive and M/M/c baselines on this data and measure their error.
3. Train the gradient-boosting model behind the [predictor interface](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/56) and compare.
4. Model card.
