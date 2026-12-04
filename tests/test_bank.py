"""Ray-map bank build, resume and load (stage 3, D-159)."""

import importlib.util
import json

import numpy as np
import pytest

sim_needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy")),
                                reason="needs the sim extra")


def _spec(**kw):
    settings = {"num_pix": 24, "pix_scale": 0.2, "n_sub": 3, "vortex_n": 5, "noise": False, "psf_fwhm": None}
    spec = {"settings": settings, "world": {"main_halo_mass": {"log_uniform": [5e11, 2e12]},
                                            "multipole_a4_sigma": {"uniform": [0.0, 0.02]}},
            "base_seed": 11, "split_id": 0, "n_per_class": 5, "shard_size": 2, "smooth": True}
    spec.update(kw)
    return spec


@sim_needed
def test_bank_matches_simulator_resumes_and_verifies(tmp_path):
    from lenser.sim import bank, raymap
    from lenser.sim import deeplense_like as dl

    spec = _spec()
    man = bank.build(spec, tmp_path / "b", workers=1, log=lambda *_: None)
    assert man["n_shards"] == 9                         # 3 classes x ceil(5 / 2)
    b = bank.load(tmp_path / "b")
    assert b["beta"].shape == (15, 2, 24, 24) and b["beta"].dtype == np.float32
    assert b["beta_smooth"].shape == b["beta"].shape
    assert list(b["label"]) == [0] * 5 + [1] * 5 + [2] * 5
    # entry 7 (class cdm, index 2) re-made from its seed and the spec
    sim = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(spec["settings"]))
    seed = dl.image_seed(11, 0, 1, 2)
    w = dl.with_world(sim, **dl.draw_world(seed, spec["world"], sim.s))
    parts = w.draw("cdm", seed)
    np.testing.assert_array_equal(b["beta"][7], raymap.ray_map(w, parts).astype(np.float32))
    full, smooth = raymap.ray_map(w, parts), raymap.ray_map(w, parts, smooth=True)
    tol = 2e-3 * np.abs(full - smooth).max() + 1e-6
    np.testing.assert_allclose(b["beta_smooth"][7], smooth, atol=tol, rtol=0)
    assert b["meta"][7]["index"] == 2 and b["meta"][7]["world"]["main_halo_mass"] == w.s.main_halo_mass
    # no_sub: the smooth partner IS the lens
    np.testing.assert_array_equal(b["beta"][:5], b["beta_smooth"][:5])
    assert np.abs(b["beta"][5:10] - b["beta_smooth"][5:10]).max() > 0
    # resume: delete one shard, rebuild only it, same bytes
    target = tmp_path / "b" / "shard_c2_0000002.npz"
    before = target.read_bytes()
    target.unlink()
    logs = []
    bank.build(spec, tmp_path / "b", workers=1, log=logs.append)
    assert "1 shard(s) to build" in logs[0]
    assert np.array_equal(np.load(target)["beta"], np.load(__import__("io").BytesIO(before))["beta"])
    # a different spec cannot resume into the same folder
    with pytest.raises(ValueError):
        bank.build(_spec(base_seed=12), tmp_path / "b", workers=1, log=lambda *_: None)
    # tampering is detected
    meta = tmp_path / "b" / "shard_c0_0000000.json"
    meta.write_text(json.dumps([]))
    with pytest.raises(ValueError):
        bank.load(tmp_path / "b")


@sim_needed
def test_train_and_validation_banks_are_disjoint(tmp_path):
    from lenser.hashing import array_sha256, assert_disjoint
    from lenser.sim import bank

    a = bank.load(bank.build(_spec(n_per_class=2), tmp_path / "t", log=lambda *_: None) and tmp_path / "t")
    v = bank.load(bank.build(_spec(n_per_class=2, split_id=1), tmp_path / "v", log=lambda *_: None) and tmp_path / "v")
    assert_disjoint({"train": [array_sha256(x) for x in a["beta"]], "val": [array_sha256(x) for x in v["beta"]]})


@sim_needed
def test_r0_share_gives_plain_recipe_lenses_without_changing_others(tmp_path):
    from lenser.sim import bank
    from lenser.sim import deeplense_like as dl

    spec = _spec(n_per_class=40)
    sim = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(spec["settings"]))
    flags, same = [], []
    for i in range(40):
        a = bank.entry(sim, spec["world"], 11, 0, 1, i, False, r0_share=0.3)
        b = bank.entry(sim, spec["world"], 11, 0, 1, i, False, r0_share=0.0)
        flags.append(a[2]["r0_lens"])
        if a[2]["r0_lens"]:
            assert a[2]["world"] == {} and a[2]["params"]["main_halo_mass"] == sim.s.main_halo_mass
        else:
            same.append(np.array_equal(a[0], b[0]))
    assert 4 <= sum(flags) <= 22 and all(same)
