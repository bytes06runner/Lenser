"""Stage-2 control rungs (lenser.ladder, D-135): processing on the R0 grid, deterministic per image, absent from v1."""

import numpy as np
import pytest

from lenser import ladder as L
from lenser.sim.deeplense_like import image_seed

CFG = {"name": "t", "preset": "deeplensesim_model_I", "overrides": {}, "base_seed": 1, "split": "test", "split_id": 4,
       "rungs": {"R0": {}, "C1": {"control": {"resample_via_pix_scale": 0.101}},
                 "C2": {"control": {"extra_noise_rms": 0.02}}}}


def _img():
    rng = np.random.default_rng(0)
    x = np.zeros((150, 150))
    x[60:90, 60:90] = 1.0
    return x + rng.normal(0, 0.01, x.shape)


def test_no_control_is_the_v1_path():
    r0 = L.rung(CFG, "R0")
    assert r0.control is None
    x = _img()
    assert np.array_equal(L.to_model_input(x, r0), x.astype(np.float32))


def test_resample_control_smooths_but_keeps_the_image():
    c1 = L.rung(CFG, "C1")
    x = _img()
    y = L.to_model_input(x, c1)
    assert y.shape == x.shape and not np.array_equal(y, x.astype(np.float32))
    assert np.std(y[:40, :40]) < np.std(x[:40, :40])                 # the noise is smoothed by the round trip
    assert abs(y[70:80, 70:80].mean() - 1.0) < 0.05                  # flat interior kept


def test_extra_noise_is_per_image_and_reproducible():
    c2 = L.rung(CFG, "C2")
    x = _img()
    s1, s2 = image_seed(1, 4, 0, 0), image_seed(1, 4, 0, 1)
    a, b, c = L.to_model_input(x, c2, s1), L.to_model_input(x, c2, s1), L.to_model_input(x, c2, s2)
    assert np.array_equal(a, b) and not np.array_equal(a, c)
    assert np.std(a - x) == pytest.approx(0.02, rel=0.05)
    with pytest.raises(ValueError, match="seed"):
        L.to_model_input(x, c2)


def test_bad_control_is_refused():
    with pytest.raises(ValueError, match="control"):
        L.rung({**CFG, "rungs": {"R0": {}, "X": {"control": {"blur": 1.0}}}}, "X")
