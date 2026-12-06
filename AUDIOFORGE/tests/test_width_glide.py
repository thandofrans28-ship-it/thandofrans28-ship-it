import numpy as np

from app.core import longform as lf


def test_glide_starts_at_delta_ends_untouched_and_keeps_mid():
    r = np.random.default_rng(0)
    n = 120 * lf.SR
    mid, side = r.normal(0, 0.1, n), r.normal(0, 0.02, n)
    x = np.stack([mid + side, mid - side], axis=1)
    y = lf._glide_width(x, 4.0, 8 * lf.SR)
    ym, ys = (y[:, 0] + y[:, 1]) / 2, (y[:, 0] - y[:, 1]) / 2
    assert np.allclose(ym, mid)
    first = slice(0, lf.SR // 10)
    assert abs(20 * np.log10(np.std(ys[first]) / np.std(side[first])) - 4.0) < 0.05
    tail = slice(int((8 + lf.WIDTH_GLIDE_S) * lf.SR) + 1, None)
    assert np.allclose(ys[tail], side[tail])
    assert abs(lf._width_db(x) - 20 * np.log10(0.02 / 0.1)) < 0.2


def test_glide_is_clamped():
    x = np.ones((10 * lf.SR, 2)) * [0.2, 0.1]
    y = lf._glide_width(x, 40.0, lf.SR)
    side0 = (y[0, 0] - y[0, 1]) / 2
    assert abs(20 * np.log10(side0 / 0.05) - lf.WIDTH_GLIDE_MAX_DB) < 1e-6
