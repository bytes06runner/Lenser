"""Tests for lenser.sim.resample (U5/F7)."""

import numpy as np
import pytest

from lenser.sim import resample as R


def test_fov_num_pix_covers_target_and_matches_parity():
    n = R.fov_num_pix(150, 0.05, 0.101)
    assert n * 0.101 >= 150 * 0.05 and n % 2 == 0
    assert R.fov_num_pix(151, 0.05, 0.101) % 2 == 1


def test_constant_surface_brightness_is_kept():
    n = R.fov_num_pix(150, 0.05, 0.101)
    out = R.resample_to_grid(np.full((n, n), 2.0), 0.101, 150, 0.05, conserve_flux=False)
    assert np.allclose(out, 2.0)


def test_total_flux_of_a_blob_is_kept_and_centred():
    n_in, s_in = 75, 0.1
    c = (np.arange(n_in) - (n_in - 1) / 2) * s_in
    yy, xx = np.meshgrid(c, c, indexing="ij")
    blob = np.exp(-((xx - 0.3) ** 2 + (yy + 0.2) ** 2) / (2 * 0.4 ** 2))
    out = R.resample_to_grid(blob, s_in, 150, 0.05)
    assert out.sum() == pytest.approx(blob.sum(), rel=0.01)
    co = (np.arange(150) - 74.5) * 0.05
    oy, ox = np.meshgrid(co, co, indexing="ij")
    assert (out * ox).sum() / out.sum() == pytest.approx(0.3, abs=0.01)
    assert (out * oy).sum() / out.sum() == pytest.approx(-0.2, abs=0.01)


def test_outside_field_is_filled_and_bad_input_refused():
    out = R.resample_to_grid(np.ones((10, 10)), 0.1, 40, 0.05, fill=-1.0, conserve_flux=False)
    assert out[0, 0] == -1.0 and out[20, 20] == 1.0
    with pytest.raises(ValueError):
        R.resample_to_grid(np.ones((3, 4)), 0.1, 10, 0.05)
