"""Tiny synthetic detector grids only."""

from dataclasses import replace

import numpy as np
import pytest

from lenser.roman_background import BackgroundPatch, compare_l2_background


@pytest.fixture
def patches():
    grid = np.arange(80.0).reshape(8, 10)
    obs = BackgroundPatch(grid, np.ones_like(grid, bool), "DN/s", 0.11, "F146")
    sim = replace(obs, data=2 * grid + 17, sky_mask=obs.sky_mask.copy())
    return dict(observation=obs, simulation=sim, dq=np.zeros_like(grid, np.uint32),
                uncertainty=np.ones_like(grid))


def test_mad_and_covariance_on_matched_pixels(patches):
    obs, sim = patches["observation"], patches["simulation"]
    obs.sky_mask[0, 0] = False
    sim.sky_mask[2, 4] = False
    patches["dq"][5, 2] = 1 << 30
    excluded = {(0, 0), (2, 4), (5, 2)}
    for i, j in excluded:
        obs.data[i, j] = np.nan
        sim.data[i, j] = np.inf
        patches["uncertainty"][i, j] = 0
    for patch in (obs, sim):
        patch.data.setflags(write=False)
        patch.sky_mask.setflags(write=False)

    result = compare_l2_background(**patches)
    sky = {p: obs.data[p] for p in np.ndindex(obs.data.shape) if p not in excluded}
    assert result["n_pixels"] == len(sky)
    # Median 40. The 39th absolute deviation is 20 after excluding 0, 24 and 52.
    assert result["observation_sigma"] == pytest.approx(20 * 1.4826022185)
    assert result["simulation_sigma"] == pytest.approx(40 * 1.4826022185)
    assert result["simulation_over_observation"] == pytest.approx(2)
    lags = result["lag_covariances"]
    assert {(r["dy"], r["dx"]) for r in lags} == {(0, 1), (1, 0), (1, 1), (1, -1)}
    for row in lags:
        pairs = [(value, sky[q]) for (i, j), value in sky.items()
                 if (q := (i + row["dy"], j + row["dx"])) in sky]
        expected = np.cov(np.array(pairs).T, ddof=0)[0, 1]
        assert row["n_pairs"] == len(pairs)
        assert row["observation"] == pytest.approx(expected)
        assert row["simulation"] == pytest.approx(4 * expected)


def test_mad_resists_single_extreme_value(patches):
    patches["observation"].data[-1, -1] = 1e9
    assert compare_l2_background(**patches)["observation_sigma"] == pytest.approx(20 * 1.4826022185)


@pytest.mark.parametrize("field, value", [
    ("unit", "MJy/sr"), ("unit", ""), ("band", "F062"), ("band", " "),
    ("pixel_scale_arcsec", 0.1), ("pixel_scale_arcsec", np.nan), ("pixel_scale_arcsec", 0),
    ("data", np.ones((10, 8))), ("data", np.ones((1, 8, 10))),
    ("sky_mask", np.ones((8, 10), int)), ("sky_mask", np.ones((1, 10), bool)),
    ("sky_mask", None),
])
def test_rejects_unmatched_or_invalid_patch(patches, field, value):
    patches["simulation"] = replace(patches["simulation"], **{field: value})
    with pytest.raises(ValueError):
        compare_l2_background(**patches)


@pytest.mark.parametrize("key, value", [
    ("dq", np.zeros((8, 10))), ("dq", np.zeros((8, 1), int)), ("dq", -np.ones((8, 10), int)),
    ("uncertainty", np.ones((1, 10))), ("uncertainty", None),
    ("min_pixels", 1), ("min_pairs", 2.5),
])
def test_rejects_invalid_inputs(patches, key, value):
    patches[key] = value
    with pytest.raises(ValueError):
        compare_l2_background(**patches)


@pytest.mark.parametrize("value", [0, -1, np.nan, np.inf])
def test_rejects_invalid_retained_uncertainty(patches, value):
    patches["uncertainty"][3, 5] = value
    with pytest.raises(ValueError, match="uncertainty"):
        compare_l2_background(**patches)


def test_nonfinite_or_flat_data(patches):
    patches["simulation"].data[0, 2] = np.inf
    with pytest.raises(ValueError, match="nonfinite"):
        compare_l2_background(**patches)
    patches["simulation"].data.fill(3)
    with pytest.raises(ValueError, match="MAD"):
        compare_l2_background(**patches)


def test_requires_enough_common_pixels_and_pairs_at_every_lag(patches):
    patches["dq"][::2] = 1
    with pytest.raises(ValueError, match="insufficient matched sky pixels"):
        compare_l2_background(**patches)
    with pytest.raises(ValueError, match=r"pairs at lag \(1, 0\)"):
        compare_l2_background(**patches, min_pixels=40)
