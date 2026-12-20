"""The join-abruptness percentile must be ~50 where joins are no different from elsewhere,
and near 100 where a join really is a step. The first version (window max vs single points)
reported ~98 for a file with no joins at all."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from verify_renders import detectability  # noqa: E402


def _stationary(n=3600, seed=0):
    r = np.random.default_rng(seed)
    return -20 + r.normal(0, 1.0, n), 500 * 2 ** r.normal(0, 0.1, n)


def test_no_real_join_ranks_near_the_middle():
    lv, cen = _stationary()
    bounds = list(range(150, 3500, 170))
    med = detectability(lv, cen, bounds)["median_percentile"]
    assert 25 <= med <= 75, med


def test_a_real_step_ranks_at_the_top():
    lv, cen = _stationary()
    bounds = list(range(150, 3500, 170))
    for b in bounds:
        lv[b:] += 8.0 * (1 if (b // 170) % 2 else -1)  # alternate up/down 8 dB steps at every join
    assert detectability(lv, cen, bounds)["median_percentile"] >= 95
