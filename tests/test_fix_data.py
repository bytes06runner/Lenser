"""D-078: training-side data of fixes 3-5. Per-image observing conditions (draw rule, rendering), the config against
the ladder and the pre-registration, and the hashing script on a tiny configuration."""

import importlib.util
import math

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module

sim_needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy")),
                                reason="needs the sim extra")
RULE = {"psf_fwhm": {"keep_probability": 0.5, "log_uniform": [0.087, 0.6]},
        "background_rms": {"keep_probability": 0.5, "log_uniform": [0.01, 0.08]}}


def _tiny():
    from lenser.sim.deeplense_like import SimSettings

    return SimSettings(num_pix=24, pix_scale=0.2, n_sub=3, vortex_n=5)


def test_draw_rule_is_deterministic_bounded_and_log_uniform():
    from lenser.sim.deeplense_like import draw_conditions, image_seed

    base = _tiny()
    draws = [draw_conditions(image_seed(1, 0, c, i), RULE, base) for c in range(3) for i in range(2000)]
    assert draws[:5] == [draw_conditions(image_seed(1, 0, 0, i), RULE, base) for i in range(5)]
    for key, lo, hi in (("psf_fwhm", 0.087, 0.6), ("background_rms", 0.01, 0.08)):
        v = np.array([d[key] for d in draws])
        kept = np.isclose(v, getattr(base, key))
        assert abs(kept.mean() - 0.5) < 0.03                              # keep probability 1/2
        moved = v[~kept]
        assert moved.min() >= lo and moved.max() <= hi
        # log-uniform: the median of the drawn values is the geometric mean of the range
        assert abs(math.log(np.median(moved)) - 0.5 * (math.log(lo) + math.log(hi))) < 0.1
    both = np.array([[not np.isclose(d["psf_fwhm"], base.psf_fwhm), not np.isclose(d["background_rms"],
                      base.background_rms)] for d in draws])
    assert abs(np.mean(both[:, 0] & both[:, 1]) - 0.25) < 0.03             # independent


def test_draw_rule_refuses_bad_rules():
    from lenser.sim.deeplense_like import draw_conditions, image_seed

    s = image_seed(1, 0, 0, 0)
    with pytest.raises(ValueError):
        draw_conditions(s, {"num_pix": RULE["psf_fwhm"]}, _tiny())
    with pytest.raises(ValueError):
        draw_conditions(s, {"psf_fwhm": {"keep_probability": 1.5, "log_uniform": [0.1, 0.2]}}, _tiny())
    with pytest.raises(ValueError):
        draw_conditions(s, {"psf_fwhm": {"keep_probability": 0.5, "log_uniform": [0.3, 0.2]}}, _tiny())


@sim_needed
def test_with_conditions_equals_a_simulator_built_from_the_changed_settings():
    import dataclasses

    from lenser.sim.deeplense_like import DeepLenseLikeSimulator, image_seed, with_conditions

    base = _tiny()
    sim = DeepLenseLikeSimulator(base)
    for label in ("no_sub", "cdm", "axion"):
        seed = image_seed(3, 0, 1, 7)
        a, pa = with_conditions(sim, psf_fwhm=0.3, background_rms=0.05).simulate(label, seed)
        b, pb = DeepLenseLikeSimulator(dataclasses.replace(base, psf_fwhm=0.3, background_rms=0.05)).simulate(label, seed)
        assert np.array_equal(a, b) and pa == pb
    c, _ = sim.simulate("cdm", image_seed(3, 0, 1, 7))                    # the original is unchanged
    d, _ = DeepLenseLikeSimulator(base).simulate("cdm", image_seed(3, 0, 1, 7))
    assert np.array_equal(c, d)
    with pytest.raises(ValueError):
        with_conditions(sim, num_pix=10)


@sim_needed
def test_augmented_split_same_with_one_or_two_workers_and_same_lenses():
    from lenser import data as D
    from lenser.sim.deeplense_like import DeepLenseLikeSimulator, draw_conditions, image_seed, with_conditions

    s = _tiny().to_dict()
    X1, y1, h1 = D.generate_sim_split(s, 5, 0, 4, workers=1, block=3, conditions=RULE)
    X2, y2, h2 = D.generate_sim_split(s, 5, 0, 4, workers=2, block=3, conditions=RULE)
    assert np.array_equal(X1, X2) and h1 == h2
    _, _, h0 = D.generate_sim_split(s, 5, 0, 4, workers=1, block=3)
    assert h0 != h1                                                       # conditions changed some images
    sim = DeepLenseLikeSimulator(_tiny())                                 # image by image, by hand
    seed = image_seed(5, 0, 2, 3)
    img, params = with_conditions(sim, **draw_conditions(seed, RULE, sim.s)).simulate("axion", seed)
    from lenser.hashing import array_sha256

    assert array_sha256(img) == h1[2 * 4 + 3]
    _, params0 = sim.simulate("axion", seed)
    assert params == params0                                              # same lens and source: only conditions


# ------------------------------------------------------------------ the committed config


def test_fix_config_matches_ladder_and_decision():
    from lenser.registry import check_config_against_registry, load_registry
    from lenser.sim.deeplense_like import PRESETS

    cfg = yaml.safe_load((REPO_ROOT / "configs/p4_fix_data_v1.yaml").read_text())
    lad = yaml.safe_load((REPO_ROOT / "configs/p4_ladder_v1.yaml").read_text())
    fin = yaml.safe_load((REPO_ROOT / "configs/p4_final_data_v1.yaml").read_text())
    pools = yaml.safe_load((REPO_ROOT / "configs/p3b_cosmos_inventory_v2.yaml").read_text())["pools"]
    script = load_module("scripts/p4_fix_data_hashes.py", "p4_fix_data_hashes_check")
    check_config_against_registry(script.registry_view(cfg), load_registry())
    assert (cfg["name"], cfg["base_seed"], cfg["preset"]) == (fin["name"], fin["base_seed"], fin["preset"])
    r0 = PRESETS[cfg["preset"]]
    f1 = [v["psf_fwhm"] for k, v in lad["rungs"].items() if k.startswith("F1_")]
    f2 = [v["background_rms"] for k, v in lad["rungs"].items() if k.startswith("F2_")]
    rule = cfg["augment"]["rule"]
    assert rule["psf_fwhm"] == {"keep_probability": 0.5, "log_uniform": [r0.psf_fwhm, max(f1)]}
    assert rule["background_rms"] == {"keep_probability": 0.5, "log_uniform": [r0.background_rms, max(f2)]}
    for sp in cfg["augment"]["splits"].values():                          # same lenses and sizes as the final data
        assert fin["splits"][sp["split"]] == {"split_id": sp["split_id"], "n_per_class": sp["n_per_class"]}
    dt = cfg["dann_target"]
    r4a = dict(lad["rungs"]["R4a"])
    assert {k: v for k, v in dt["settings"].items() if k != "cosmos_buckets"} == \
        {k: v for k, v in r4a.items() if k != "cosmos_buckets"}
    assert [float(b) for b in dt["settings"]["cosmos_buckets"]] == [float(b) for b in pools["train"]]
    assert not set(pools["train"]) & (set(pools["val"]) | set(pools["test"]))
    assert (dt["n_per_class"], dt["train_n_per_class"]) == (11000, 10000)
    vs = cfg["val_shift"]
    assert vs["n_per_class"] == fin["splits"]["val"]["n_per_class"]
    assert vs["conditions"] == {k: (v or {}) for k, v in lad["rungs"].items() if k == "R0" or k[:3] in ("F1_", "F2_")}


@sim_needed
def test_hashing_script_on_a_tiny_config_uses_the_training_hash_space():
    """The validation-shift R0 hashes equal plain training-path hashes of the same split: one hash space."""
    from lenser import data as D

    script = load_module("scripts/p4_fix_data_hashes.py", "p4_fix_data_hashes_tiny")
    tiny = {"num_pix": 24, "pix_scale": 0.2, "n_sub": 3, "vortex_n": 5}
    cfg = {"name": "t", "preset": "deeplensesim_model_I", "overrides": tiny, "base_seed": 9, "block": 2, "workers": 1,
           "augment": {"rule": RULE, "splits": {"aug_train": {"split": "train", "split_id": 0, "n_per_class": 2}}},
           "dann_target": {"split": "dann_target", "split_id": 2, "n_per_class": 2, "train_n_per_class": 1,
                           "settings": {"psf_fwhm": 0.3}},
           "val_shift": {"split": "val_shift", "split_id": 3, "n_per_class": 2,
                         "conditions": {"R0": {}, "F2_noise_x8": {"background_rms": 0.08}}}}
    res = script.run(cfg, log=lambda *_: None)
    assert set(res["splits"]) == {"aug_train", "dann_target", "val_shift__R0", "val_shift__F2_noise_x8"}
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    settings = SimSettings.from_dict(tiny, base=PRESETS["deeplensesim_model_I"]).to_dict()
    _, _, plain = D.generate_sim_split(settings, 9, 3, 2, workers=1, block=2)
    assert res["splits"]["val_shift__R0"]["hashes"] == plain
    assert res["splits"]["val_shift__F2_noise_x8"]["hashes"] != plain
    assert all(v["n"] == 6 and v["n_distinct"] == 6 for v in res["splits"].values())


@sim_needed
def test_source_amp_condition_equals_changed_settings_and_leaves_fix3_draws_alone():
    """D-134: source_amp varies per image like the observing conditions; a rule without it draws exactly as before."""
    import dataclasses

    from lenser.sim.deeplense_like import DeepLenseLikeSimulator, draw_conditions, image_seed, with_conditions

    base = _tiny()
    sim = DeepLenseLikeSimulator(base)
    seed = image_seed(3, 0, 2, 5)
    a, _ = with_conditions(sim, source_amp=80.0).simulate("axion", seed)
    b, _ = DeepLenseLikeSimulator(dataclasses.replace(base, source_amp=80.0)).simulate("axion", seed)
    assert np.array_equal(a, b) and not np.array_equal(a, sim.simulate("axion", seed)[0])
    s = image_seed(1, 0, 0, 3)
    old = draw_conditions(s, RULE, base)
    new = draw_conditions(s, {**RULE, "source_amp": {"keep_probability": 0.25, "log_uniform": [5.0, 200.0]}}, base)
    assert {k: new[k] for k in old} == old and 5.0 <= new["source_amp"] <= 200.0 or new["source_amp"] == base.source_amp
