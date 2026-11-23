"""P6 fix 3 (D-120): the job config is the registered fix (tagged configs), and the augmented renders it would
train on reproduce the hashes recorded before the tag."""

from pathlib import Path

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT
from lenser import baselines

CFG = yaml.safe_load((REPO_ROOT / "configs/p6_fix3_aug_v1.yaml").read_text())
FIXES = yaml.safe_load((REPO_ROOT / "configs/p6_fixes_v1.yaml").read_text())
DATA = yaml.safe_load((REPO_ROOT / "configs/p4_fix_data_v1.yaml").read_text())
FINAL = yaml.safe_load((REPO_ROOT / "configs/p4_final_models_v1.yaml").read_text())


def test_config_is_the_registered_fix():
    aug = FIXES["augmentation"]
    assert CFG["models"] == [aug["model"]] and CFG["seeds"] == aug["seeds"]
    assert CFG["train"][aug["model"]] == FINAL["train"][aug["recipe_from"]]          # recipe unchanged
    assert CFG["train"][aug["model"]]["augment"] is aug["dihedral_augmentation"]
    assert CFG["sim"]["conditions"] == DATA["augment"]["rule"]
    assert CFG["sim"]["registry_name"] == DATA["name"] and CFG["sim"]["base_seed"] == DATA["base_seed"]
    assert CFG["sim"]["preset"] == DATA["preset"] == FINAL["sim"]["preset"]
    for split, rec_name in CFG["sim"]["expected_hash_names"].items():
        reg = DATA["augment"]["splits"][rec_name]
        assert reg["split"] == split and reg["split_id"] == CFG["sim"]["splits"][split]["split_id"]
        assert reg["n_per_class"] == CFG["sim"]["splits"][split]["n_per_class"]
    assert {aug["train_split"], aug["val_split"]} == set(CFG["sim"]["expected_hash_names"].values())


def _tiny(n_per_class=2):
    sc = {**CFG["sim"], "splits": {k: {**v} for k, v in CFG["sim"]["splits"].items()},
          "expected_hashes": str(REPO_ROOT / CFG["sim"]["expected_hashes"]), "workers": 1}
    return sc


def test_precheck_reproduces_the_recorded_augmented_hashes():
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    sc = _tiny()
    settings = SimSettings.from_dict({}, base=PRESETS[sc["preset"]]).to_dict()
    baselines.precheck_recorded_hashes(settings, sc, Path(sc["expected_hashes"]), sc["conditions"])
    with pytest.raises(SystemExit, match="do not reproduce"):                  # without the rule: other images
        baselines.precheck_recorded_hashes(settings, sc, Path(sc["expected_hashes"]), None)


def test_renamed_record_must_cover_exactly_the_splits():
    sc = _tiny()
    with pytest.raises(SystemExit, match="exactly the splits"):
        baselines._recorded_splits({**sc, "expected_hash_names": {"train": "aug_train"}}, Path(sc["expected_hashes"]))
    with pytest.raises(SystemExit, match="not recorded"):
        baselines._recorded_splits({**sc, "expected_hash_names": {"train": "aug_train", "val": "nope"}},
                                   Path(sc["expected_hashes"]))
    rec = baselines._recorded_splits(sc, Path(sc["expected_hashes"]))
    assert rec["train"]["split_id"] == 0 and rec["val"]["n"] == 9000


def test_full_split_check_refuses_a_partial_render():
    sc = _tiny()
    with pytest.raises(SystemExit, match="do not reproduce"):
        baselines.check_recorded_hashes({"train": ["x"], "val": ["y"]}, sc, Path(sc["expected_hashes"]))
