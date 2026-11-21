"""Tests for lenser.sim.sources (U6) with a small synthetic COSMOS-like catalog."""

import importlib.util
import math

import numpy as np
import pytest

from lenser.sim import sources as S

from conftest import sim_extra

astropy_needed = pytest.mark.skipif(importlib.util.find_spec("astropy") is None, reason="needs astropy")


def test_pool_bucket_is_deterministic_and_spread():
    b = [S.pool_bucket(i) for i in range(2000)]
    assert b == [S.pool_bucket(i) for i in range(2000)]
    counts = np.bincount(b, minlength=10)
    assert counts.min() > 150 and counts.max() < 250        # roughly uniform over 10 buckets


def test_sersic_twin_round_and_elliptical():
    t = S.sersic_twin(np.array([1.0, 10.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.3]))
    assert t["R_sersic"] == pytest.approx(0.3) and t["e1"] == pytest.approx(0.0) and t["e2"] == pytest.approx(0.0)
    t2 = S.sersic_twin(np.array([1.0, 10.0, 4.0, 0.5, 0.0, 0.0, 0.0, 0.0]))
    assert t2["R_sersic"] == pytest.approx(0.03 * math.sqrt(0.5) * 10.0)
    assert t2["e1"] == pytest.approx(1 / 3) and t2["n_sersic"] == 4.0


@sim_extra
def test_prepare_stamp_subtracts_thresholds_crops_normalises():
    rng = np.random.default_rng(0)
    img = rng.normal(5.0, 0.1, (41, 41))
    img[18:23, 18:23] += 10.0
    out = S.prepare_stamp(img, noise_mean=5.0, noise_variance=0.01, denoise_nsigma=5.0)
    assert out.sum() == pytest.approx(1.0) and out.min() >= 0
    assert out.shape[0] == out.shape[1] and out.shape[0] < 20             # cropped around the galaxy
    centre = out.shape[0] // 2
    assert out[centre, centre] == out.max()                               # crop is centred on the peak
    with pytest.raises(ValueError):
        S.prepare_stamp(np.zeros((5, 5)), 0.0, 1.0, 2.0)


def _fake_sample(root, n=60):
    from astropy.io import fits

    rng = np.random.default_rng(1)
    idents = np.arange(1000, 1000 + n)
    hdus = [fits.PrimaryHDU()]
    for i in range(n):
        img = rng.normal(0.01, 0.002, (31, 31))
        img[13:18, 13:18] += 1.0
        hdus.append(fits.ImageHDU(img))
    fits.HDUList(hdus).writeto(root / "real_galaxy_images_23.5_n0.fits")
    cat = fits.BinTableHDU.from_columns([
        fits.Column(name="IDENT", format="K", array=idents),
        fits.Column(name="MAG", format="D", array=np.full(n, 21.0)),
        fits.Column(name="GAL_FILENAME", format="40A", array=np.array(["real_galaxy_images_23.5_n0.fits"] * n)),
        fits.Column(name="GAL_HDU", format="J", array=np.arange(1, n + 1)),
        fits.Column(name="NOISE_MEAN", format="D", array=np.full(n, 0.01)),
        fits.Column(name="NOISE_VARIANCE", format="D", array=np.full(n, 0.002 ** 2)),
    ])
    cat.writeto(root / S.CATALOG)
    sf = np.tile([1.0, 10.0, 1.5, 0.8, 0.0, 15.0, 15.0, 0.2], (n, 1))
    status = np.tile([1, 1, 1, 1, 1], (n, 1))
    status[0, -1] = 0                                     # galaxy 0: failed Sersic fit -> must be excluded
    fits.BinTableHDU.from_columns([fits.Column(name="IDENT", format="K", array=idents),
                                   fits.Column(name="SERSICFIT", format="8D", array=sf),
                                   fits.Column(name="FIT_STATUS", format="5J", array=status)]).writeto(root / S.FITS_CATALOG)
    return idents


@astropy_needed
def test_pools_are_disjoint_by_galaxy_and_stamps_load(tmp_path):
    from lenser.hashing import assert_disjoint

    _fake_sample(tmp_path)
    train = S.CosmosPool(tmp_path, buckets=list(range(8)))
    val = S.CosmosPool(tmp_path, buckets=[8])
    test = S.CosmosPool(tmp_path, buckets=[9])
    assert len(train) + len(val) + len(test) == 59        # galaxy 0 has a failed fit
    assert_disjoint({"train": [str(i) for i in train.ident], "val": [str(i) for i in val.ident],
                     "test": [str(i) for i in test.ident]})
    st = train.stamp(0)
    assert st.sum() == pytest.approx(1.0) and st.shape[0] == st.shape[1]
    assert train.twin(0)["n_sersic"] == 1.5


@astropy_needed
def test_selection_cuts_apply(tmp_path):
    _fake_sample(tmp_path)
    none = S.CosmosPool(tmp_path, buckets=list(range(10)), selection=S.Selection(mag_max=20.0))
    assert len(none) == 0


# ---------------------------------------------------------------- simulator integration

sim_needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy")),
                                reason="needs the sim extra")


def _sims(tmp_path):
    import dataclasses

    from lenser.sim import deeplense_like as dl

    _fake_sample(tmp_path)
    base = dataclasses.replace(dl.SimSettings(), num_pix=40, pix_scale=0.1, n_sub=3, vortex_n=5, noise=False,
                               cosmos_root=str(tmp_path), cosmos_buckets=tuple(float(b) for b in range(10)),
                               cosmos_hlr_min=0.0, cosmos_hlr_max=10.0)
    return {m: dl.DeepLenseLikeSimulator(dataclasses.replace(base, source_model=m)) for m in ("sersic", "cosmos", "cosmos_twin")}


@sim_needed
def test_real_source_has_recipe_flux_and_pairs_with_sersic_and_twin(tmp_path):
    from lenstronomy.LightModel.light_model import LightModel

    from lenser.sim import deeplense_like as dl

    sims = _sims(tmp_path)
    seed = dl.image_seed(1, 0, 0, 3)
    parts = {m: s.draw("no_sub", seed) for m, s in sims.items()}
    target = sims["sersic"]._recipe_source_flux()
    for m in ("cosmos", "cosmos_twin"):
        p = parts[m]
        flux = LightModel(p.src_list).total_flux(p.src_kw)[0]
        assert flux == pytest.approx(target, rel=1e-6)
        assert (p.params["source_x"], p.params["source_y"]) == (parts["sersic"].params["source_x"], parts["sersic"].params["source_y"])
        assert p.lens_kw == parts["sersic"].lens_kw                       # same lens: pairing holds
    assert parts["cosmos"].params["source_galaxy"] == parts["cosmos_twin"].params["source_galaxy"]
    assert parts["cosmos"].params["source_rotation"] == parts["cosmos_twin"].params["source_rotation"]
    a, _ = sims["cosmos"].simulate("cdm", seed)
    b, _ = sims["cosmos"].simulate("cdm", seed)
    assert np.array_equal(a, b) and np.isfinite(a).all()


@sim_needed
def test_unknown_source_model_and_information_guard(tmp_path):
    from lenser import information as I
    from lenser.sim import deeplense_like as dl

    with pytest.raises(ValueError):
        dl.SimSettings(source_model="hubble_deep_field")
    sims = _sims(tmp_path)
    for m in ("cosmos", "cosmos_twin"):   # both are image sources: the Sersic nuisance set does not apply
        with pytest.raises(ValueError, match="R_sersic"):
            I.image_information(sims[m], "cdm", dl.image_seed(1, 0, 1, 0))
        info = I.image_information(sims[m], "cdm", dl.image_seed(1, 0, 1, 0), nuisance=I.IMAGE_SOURCE_NUISANCE)
        assert 0.0 <= info["snr_marginalised"] <= info["snr_oracle"]


@sim_needed
def test_twin_is_truncated_like_the_real_stamp(tmp_path):
    _fake_sample(tmp_path)
    pool = S.CosmosPool(tmp_path, buckets=list(range(10)), selection=S.Selection(hlr_min_arcsec=0.0, hlr_max_arcsec=10.0))
    real, twin = pool.stamp(0), pool.twin_stamp(0)
    assert twin.shape == real.shape and twin.sum() == pytest.approx(1.0)
    level = pool.cut_level(0)
    assert level > 0 and twin[twin > 0].min() >= level * 0.999       # same cut rule


@sim_needed
@pytest.mark.parametrize("n_sersic", [1.0, 4.0])
def test_twin_of_a_truncated_sersic_reproduces_it(n_sersic):
    """If the 'real' galaxy is itself a Sersic cut at a noise level, its truncated twin matches it (re-check N3)."""
    from lenstronomy.LightModel.light_model import LightModel
    import lenstronomy.Util.util as util

    pix, n = 0.03, 81
    x, y = util.make_grid(n, pix)
    kw = {"amp": 1.0, "R_sersic": 0.3, "n_sersic": n_sersic, "e1": 0.1, "e2": 0.05, "center_x": 0.0, "center_y": 0.0}
    img = LightModel(["SERSIC_ELLIPSE"]).surface_brightness(x, y, [kw]).reshape(n, n)
    img = img / img.sum()
    srt = np.sort(img.ravel())
    raw_level = srt[np.searchsorted(np.cumsum(srt), 0.1)]   # cut keeping about 90% of the light (like a noise cut)
    kept = np.where(img >= raw_level, img, 0.0)
    real = kept / kept.sum()
    level = raw_level / kept.sum()                     # the same cut in units of the final stamp (as prepare_stamp)
    twin = S.matched_twin_stamp(real, pix, n_sersic, level)
    r_real, r_twin = S.stamp_shape(real, pix)["R_sersic"], S.stamp_shape(twin, pix)["R_sersic"]
    assert r_twin == pytest.approx(r_real, rel=0.01)
    assert np.abs(real - twin).sum() < 0.1           # a Sersic's twin is (nearly) the Sersic itself


@astropy_needed
def test_cosmos_inventory_script_on_fake_sample(tmp_path):
    import json

    import yaml

    from conftest import load_module

    inv = load_module("scripts/p3b_cosmos_inventory.py", "p3b_cosmos_inventory")
    root = tmp_path / "sample"
    root.mkdir()
    _fake_sample(root)
    (tmp_path / "a.tar.gz").write_bytes(b"x")
    cfg = {"source": {}, "archive": str(tmp_path / "a.tar.gz"), "root": str(root), "manifest": str(tmp_path / "m.sha256"),
           "selection": {"mag_max": 22.5, "hlr_min_arcsec": 0.0, "hlr_max_arcsec": 10.0, "n_min": 0.5, "n_max": 6.0},
           "denoise_nsigma": 2.0, "pools": {"train": list(range(8)), "val": [8], "test": [9]}, "n_check": 2}
    (tmp_path / "c.yaml").write_text(yaml.safe_dump(cfg))
    assert inv.main([str(tmp_path / "c.yaml"), str(tmp_path / "r.json"), "--allow-dirty"]) == 0
    r = json.loads((tmp_path / "r.json").read_text())["results"]
    assert r["catalogue_galaxies"] == 60 and sum(p["n_galaxies"] for p in r["pools"].values()) == 59
    assert r["manifest"]["n_files"] == 3


@sim_extra
def test_neighbour_galaxy_is_removed():
    img = np.zeros((40, 40))
    img[18:23, 18:23] = 5.0          # central galaxy
    img[2:6, 2:6] = 9.0              # brighter neighbour in a corner, not connected
    out = S.central_component(img)
    assert out[20, 20] == 5.0 and out[3, 3] == 0.0
    st = S.prepare_stamp(img, 0.0, 0.01, 2.0)
    assert st.shape[0] < 15          # cropped around the central galaxy only


def test_stamp_shape_recovers_size_and_ellipticity_of_a_sersic():
    """A stamp drawn from a known Sersic: the measured R_sersic and ellipticity match it (audit P3 M2)."""
    if importlib.util.find_spec("lenstronomy") is None:
        pytest.skip("needs lenstronomy")
    from lenstronomy.LightModel.light_model import LightModel
    import lenstronomy.Util.util as util

    pix, npx = 0.03, 121
    x, y = util.make_grid(npx, pix)
    kw = {"amp": 1.0, "R_sersic": 0.4, "n_sersic": 1.0, "e1": 0.15, "e2": -0.05, "center_x": 0.0, "center_y": 0.0}
    img = LightModel(["SERSIC_ELLIPSE"]).surface_brightness(x, y, [kw]).reshape(npx, npx)
    shape = S.stamp_shape(img / img.sum(), pix)
    assert shape["R_sersic"] == pytest.approx(0.4, rel=0.08)
    assert math.hypot(shape["e1"], shape["e2"]) == pytest.approx(math.hypot(0.15, -0.05), abs=0.03)


@astropy_needed
def test_twin_size_matches_the_prepared_stamp(tmp_path):
    _fake_sample(tmp_path)
    pool = S.CosmosPool(tmp_path, buckets=list(range(10)), selection=S.Selection(hlr_min_arcsec=0.0, hlr_max_arcsec=10.0))
    st = pool.stamp(0)
    assert pool.twin(0)["R_sersic"] == pytest.approx(S.stamp_shape(st, pool.pixel_scale(0))["R_sersic"])
    assert pool.twin(0)["n_sersic"] == pool.twin_from_fit(0)["n_sersic"]
