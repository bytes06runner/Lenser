"""configs/p6_fixes_v1.yaml (D-084) agrees with D-078, the fix-data config, the final-model recipe and the ladder."""

import yaml

from conftest import REPO_ROOT

CFG = yaml.safe_load((REPO_ROOT / "configs/p6_fixes_v1.yaml").read_text())
FIX = yaml.safe_load((REPO_ROOT / CFG["fix_data"]).read_text())
FINAL = yaml.safe_load((REPO_ROOT / CFG["final_models"]).read_text())
LADDER = yaml.safe_load((REPO_ROOT / "configs/p4_ladder_v1.yaml").read_text())


def test_fix_splits_exist_in_the_hashed_fix_data():
    assert CFG["augmentation"]["train_split"] in FIX["augment"]["splits"]
    assert CFG["augmentation"]["val_split"] in FIX["augment"]["splits"]
    assert CFG["dann"]["target_split"] == FIX["dann_target"]["split"]
    lo, hi = CFG["dann"]["target_diagnostic_indices"]
    assert lo == FIX["dann_target"]["train_n_per_class"] and hi == FIX["dann_target"]["n_per_class"] - 1
    assert CFG["condition_temperature"]["fit_split"] == FIX["val_shift"]["split"]


def test_recipes_are_model_b_unchanged():
    for fix in ("augmentation", "dann"):
        assert CFG[fix]["model"] == "resnet18_pt" and CFG[fix]["recipe_from"] == "resnet18_pt"
        assert CFG[fix]["model"] in FINAL["models"]
    assert set(CFG["augmentation"]["seeds"]) <= set(FINAL["seeds"]) and len(CFG["augmentation"]["seeds"]) == 5
    assert CFG["dann"]["seeds"] == [0, 1, 2]
    assert FINAL["train"]["resnet18_pt"]["epochs"] == 50


def test_dann_settings_of_d078():
    d = CFG["dann"]
    assert d["head"]["layers"] == [512, 1024, 1024, 1] and d["grl_lambda"]["gamma"] == 10.0
    assert d["checkpoint"] == {"metric": "r0_val_nll", "min_progress": 0.5}
    assert d["matched_rung"] in LADDER["rungs"]


def test_condition_temperature_rungs_partition_the_ladder():
    t = CFG["condition_temperature"]
    assert set(t["applies_to"]) | set(t["not_applicable"]) == set(LADDER["rungs"])
    assert not set(t["applies_to"]) & set(t["not_applicable"])
    for r in t["not_applicable"]:                   # exactly the rungs with their own instrument
        assert "instrument" in LADDER["rungs"][r] or "instrument_settings" in str(LADDER["rungs"][r])
    assert t["form"] == {"psf_reference": 0.087, "noise_reference": 0.01}
    assert set(FIX["val_shift"]["conditions"]) == {"R0", "F1_psf_0.2", "F1_psf_0.45", "F1_psf_0.6",
                                                    "F2_noise_x2", "F2_noise_x4", "F2_noise_x8"}


def test_covered_rungs_are_the_augmentation_ranges():
    rule = FIX["augment"]["rule"]
    for r in CFG["augmentation"]["covered_rungs"]:
        s = LADDER["rungs"][r]
        key = "psf_fwhm" if "psf_fwhm" in s else "background_rms"
        lo, hi = rule[key]["log_uniform"]
        assert lo <= s[key] <= hi
