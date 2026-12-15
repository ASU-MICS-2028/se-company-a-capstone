"""The learned model behind the predictor port (method "gbm"), runnable without the rest of Twɛn.

It loads models/wait_gbm.joblib once, at start-up (our own file only: joblib.load can run code stored
in a file, so never point this at an upload or a URL). evaluate.py writes the file.

    python learned.py        # prints a few example ranges
"""

from __future__ import annotations

import json
import math
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from models import with_derived
from port import QueueSnapshot, WaitRange

MODELS = Path(__file__).parent / "models"


class LearnedPredictor:
    """Conformalised gradient-boosting quantile range.

    Why this model and this range: decisions/2026-12-15-serve-a-conformal-gbm-10th-to-90th-percentile-range.md
    """

    def __init__(self, folder: Path = MODELS) -> None:
        import joblib
        import sklearn

        self.meta = json.loads((folder / "wait_gbm.json").read_text())
        if self.meta["scikit_learn"] != sklearn.__version__:
            raise RuntimeError(f"model saved with scikit-learn {self.meta['scikit_learn']}, "
                               f"running {sklearn.__version__}: pin the same version")
        bundle = joblib.load(folder / "wait_gbm.joblib")
        self.low, self.high = bundle["low"], bundle["high"]
        self.offset = float(self.meta["conformal_minutes"])

    def predict(self, s: QueueSnapshot) -> WaitRange:
        x = with_derived(np.array([s.features()], dtype=float))
        low = max(0.0, float(self.low.predict(x)[0]) - self.offset)
        high = max(low, float(self.high.predict(x)[0]) + self.offset)
        return WaitRange(math.floor(low), math.ceil(high), "gbm")


if __name__ == "__main__":
    p = LearnedPredictor()
    for position, ahead, staff, hour in [(1, 0, 4, 9.0), (20, 15, 4, 9.0), (60, 40, 3, 11.5), (60, 40, 5, 14.0)]:
        snap = QueueSnapshot(position, ahead, staff, 5.0, 40.0, 50.0,
                             datetime(2026, 12, 15, int(hour), int(hour % 1 * 60), tzinfo=UTC))
        print(f"position {position}, {ahead} here ahead, {staff} doctors, {hour:g} h:", p.predict(snap))
