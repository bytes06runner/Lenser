"""configs/p6_stage2_v1.yaml (D-136) agrees with the plan's fixed numbers, the design results, the registry, the
ladder and the stage-1 recipe."""

import json

import yaml

from conftest import REPO_ROOT

CFG = yaml.safe_load((REPO_ROOT / "configs/p6_stage2_v1.yaml").read_text())
LADDER = yaml.safe_load((REPO_ROOT / "configs/p6_ladder_v2.yaml").read_text())
DESIGN = json.loads((REPO_ROOT / "results/p6/stage2_design_v1.json").read_text())["results"]
FIXDATA = yaml.safe_load((REPO_ROOT / "configs/p4_fix_data_v1.yaml").read_text())


def test_m5_conditions_and_design_numbers():
    c = CFG["data"]["m5"]["conditions"]
    assert c["source_amp"]["log_uniform"][1] == DESIGN["a_hi"]["value"]
    assert c["psf_fwhm"] == {"keep_probability": 0.25, "log_uniform": [0.06, 0.8]}
    assert c["background_rms"] == {"keep_probability": 0.25, "log_uniform": [0.005, 0.16]}
    assert LADDER["rungs"]["C2_euclid_contrast"]["control"]["extra_noise_rms"] == DESIGN["c2_extra_noise_rms"]["value"]
    o = CFG["data"]["m5"]["overrides"]
    big = LADDER["rungs"]["F3_lens_large"]
    assert all(o[k] > big[k] for k in big)                                  # wider than the largest F3 rung


def test_every_stage2_split_is_registered_and_distinct():
    from lenser.registry import load_registry

    reg = load_registry()
    keys = {(e["dataset"], e["split"]): e for e in reg if e["base_seed"] == CFG["base_seed"]}
    d = CFG["data"]
    want = [(d["m5"]["registry"], s, v["split_id"]) for s, v in d["m5"]["splits"].items()]
    want += [(d["val_shift"]["registry"], d["val_shift"]["split"], d["val_shift"]["split_id"])]
    for f in d["k1"].values():
        want += [(f["registry"], "train", f["train_split_id"]), (f["registry"], "val", f["val_split_id"])]
    want += [(d["k2"]["registry"], s, v["split_id"]) for s, v in d["k2"]["splits"].items()]
    for ds, split, sid in want:
        assert keys[(ds, split)]["split_id"] == sid, (ds, split)
    assert len({sid for _, _, sid in want}) == len(want)                    # no two training sets share a stream
    assert LADDER["base_seed"] == CFG["base_seed"] and LADDER["split_id"] not in {sid for _, _, sid in want}


def test_families_cover_the_ladder_and_the_stage1_conditions():
    rungs = set(LADDER["rungs"])
    fam = CFG["families"]
    assert set(fam["shifted_rungs"]) == rungs - {"R0", "C1_resample_euclid", "C2_euclid_contrast"}
    assert sorted(r for v in fam["factor_families"].values() for r in v) == sorted(fam["shifted_rungs"])
    assert set(fam["m5_unseen"]) | set(fam["m5_covered"]) | set(fam["m5_contrast_covered"]) == set(fam["factor_families"])
    assert CFG["data"]["val_shift"]["conditions"] == FIXDATA["val_shift"]["conditions"]
    for f in ("F4", "R4a"):
        assert 8.0 not in CFG["data"]["k1"][f]["rung"]["cosmos_buckets"]  # bucket 8 is the v2 test pool
    assert all(LADDER["rungs"][r].get("cosmos_buckets", [8.0]) == [8.0] for r in rungs)


def test_attainable_p_is_below_every_holm_first_step():
    s = CFG["statistics"]
    p_min = 2.0 / (s["bootstrap_resamples"] + 1)
    n = len(CFG["families"]["shifted_rungs"]) * 3
    assert p_min < s["holm_alpha"]["posthoc_each"] / n and p_min < s["holm_alpha"]["retraining_each"] / (n / 3)
