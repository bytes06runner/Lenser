"""scripts/p6_stage2_data.py (D-137): every registered stage-2 set is specified; the M5 path reproduces
lenser.data's images and hashes; hash-only and stored renders agree."""

import numpy as np
import yaml

from conftest import REPO_ROOT, load_module

sd = load_module("scripts/p6_stage2_data.py", "p6_stage2_data_t")
CFG = yaml.safe_load((REPO_ROOT / "configs/p6_stage2_v1.yaml").read_text())


def test_specs_cover_every_registered_set():
    s = sd.set_specs(CFG)
    assert {"m5_train", "m5_val", "k2_train", "k2_val", "k2_test"} <= set(s)
    assert sum(k.startswith("val_shift__") for k in s) == 7 and sum(k.startswith("k1_") for k in s) == 10
    for spec in s.values():
        sd.check_registered(CFG, spec)
    assert s["m5_train"]["n"] == 30000 and s["k1_R4a_train"]["rung"]["instrument"] == "euclid_vis"


def test_m5_path_matches_generate_sim_split_and_keep_flag(tmp_path, monkeypatch):
    from lenser.data import generate_sim_split
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    spec = {**sd.set_specs(CFG)["m5_val"], "n": 2}
    a = sd.render_conditions(CFG, spec, workers=1, keep=True)
    b = sd.render_conditions(CFG, spec, workers=1, keep=False)
    settings = SimSettings.from_dict(spec["overrides"], base=PRESETS[CFG["preset"]]).to_dict()
    X, y, h = generate_sim_split(settings, CFG["base_seed"], spec["split_id"], 2, conditions=spec["conditions"])
    assert a["hashes"] == b["hashes"] == h and np.array_equal(a["images"], X) and b["images"] is None
    assert list(a["labels"]) == list(y)


def test_ladder_path_hash_only_equals_stored(tmp_path, monkeypatch):
    monkeypatch.setattr(sd, "OUT_DIR", tmp_path)
    spec = {**sd.set_specs(CFG)["val_shift__F2_noise_x2"], "n": 2}
    a = sd.render_ladder(CFG, "val_shift__F2_noise_x2", spec, workers=1, block=2, keep=True)
    b = sd.render_ladder(CFG, "val_shift__F2_noise_x2", spec, workers=1, block=2, keep=False)
    assert a["hashes"] == b["hashes"] and b["images"] is None and a["images"].shape == (6, 150, 150)
