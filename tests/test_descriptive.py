"""Descriptive analyses of pre-registration §4 and §7 (lenser.descriptive, scripts/p5_descriptive.py; D-107):
each function checked on synthetic predictions with a known answer."""

import numpy as np
import pytest
import yaml
from scipy.stats import norm

from conftest import REPO_ROOT, load_module, sim_extra
from lenser import descriptive as D


def onehot_probs(pred, conf=0.9):
    pred = np.asarray(pred)
    p = np.full((len(pred), 3), (1 - conf) / 2)
    p[np.arange(len(pred)), pred] = conf
    return p


def test_frozen_threshold_and_selective_rows_use_the_validation_threshold():
    rng = np.random.default_rng(0)
    val = rng.dirichlet([1, 1, 1], size=1000)
    th = D.frozen_threshold(val, 0.8)
    assert np.mean(val.max(axis=1) >= th) == pytest.approx(0.8, abs=1e-3)
    y = np.array([0, 1, 2, 0])
    p = np.array([[0.9, 0.05, 0.05], [0.2, 0.7, 0.1], [0.5, 0.3, 0.2], [0.34, 0.33, 0.33]])
    rows = D.selective_rows({"R0": p}, y, 0.6)          # answered: rows 0 and 1, both right
    assert rows["R0"] == {"coverage": 0.5, "selective_accuracy": 1.0}
    assert D.selective_rows({"R0": p}, y, 0.95)["R0"]["selective_accuracy"] is None    # nothing answered


def test_worst_group_finds_the_group_with_the_lowest_accuracy():
    n = 90
    y = np.repeat([0, 1, 2], n // 3)
    theta = np.tile(np.linspace(0.5, 2.0, n // 3), 3)
    pred = y.copy()
    small = theta < np.quantile(theta, 1 / 3)
    pred[(y == 2) & small] = 1                       # axion lenses with small radii are all called cdm
    out = D.worst_group(onehot_probs(pred), y, theta, 3)
    assert out["worst"]["class"] == 2 and out["worst"]["accuracy"] == 0.0
    assert out["worst"]["group"] == 0
    assert len(out["rows"]) == 9 and all(r["n"] == 10 for r in out["rows"])
    lo, hi = next(r["theta_e_range"] for r in out["rows"] if r["class"] == 2 and r["group"] == 0)
    assert hi < 1.0
    assert out["overall_accuracy"] == pytest.approx(1 - 10 / 90)


def test_flip_rows_counts_flips_and_their_direction():
    y = np.array([0, 0, 1, 1, 2, 2])
    a = onehot_probs([0, 0, 1, 2, 2, 2])
    b = onehot_probs([0, 1, 1, 1, 2, 0])                # flips at rows 1 (right->wrong), 3 (wrong->right), 5 (r->w)
    out = D.flip_rows(a, b, y)
    assert out["share"] == pytest.approx(0.5)
    assert out["right_to_wrong"] == 2 and out["wrong_to_right"] == 1
    assert out["per_class"] == {0: 0.5, 1: 0.5, 2: 0.5}
    with pytest.raises(ValueError):
        D.flip_rows(a, b[:4], y)


def test_ideal_observer_rows_ceiling_and_two_class_accuracy():
    n = 4
    y = np.repeat([0, 1, 2], n)
    snr = np.full(3 * n, np.nan)
    snr[n:n + 2] = [2.0, 4.0]                            # cdm lenses 0 and 1 have information values
    pred = np.array([0, 1, 0, 0, 1, 1, 0, 1, 2, 2, 2, 2])
    out = D.ideal_observer_rows(onehot_probs(pred), y, snr, 1)
    assert out["n_with_information"] == 2 and out["n_class"] == n
    assert out["ceiling"] == pytest.approx(np.mean(norm.cdf([1.0, 2.0])))
    # same indices of the two classes: no_sub rows 0, 1 (right, wrong) and cdm rows 4, 5 (right, right)
    assert out["two_class_accuracy"] == pytest.approx(3 / 4)
    assert out["two_class_accuracy_all"] == pytest.approx(6 / 8)   # row 6 (cdm called no_sub) is the only miss besides row 1
    nl = np.full(3 * n, np.nan)
    nl[n:n + 2] = [0.5, 1.5]
    assert D.ideal_observer_rows(onehot_probs(pred), y, snr, 1, nl)["share_nonlinear"] == 0.5
    empty = D.ideal_observer_rows(onehot_probs(pred), y, np.full(3 * n, np.nan), 2)
    assert empty["ceiling"] is None and empty["two_class_accuracy"] is None
    with pytest.raises(ValueError):
        D.ideal_observer_rows(onehot_probs(pred), y, snr, 0)


def test_blind_floor_rows_on_separable_and_on_blind_features():
    from lenser import confirmatory as C

    rng = np.random.default_rng(1)
    y = np.repeat([0, 1, 2], 200)
    F_sep = np.column_stack([y + 0.05 * rng.normal(size=len(y)), rng.normal(size=len(y))])
    F_blind = rng.normal(size=(len(y), 2))
    m = C.fit_logistic(F_sep, y, l2=0.01, n_classes=3)
    out = D.blind_floor_rows(m, {"sep": F_sep, "blind": F_blind}, y, 200, lambda r: 7)
    assert out["sep"]["accuracy"] > 0.99
    assert out["blind"]["accuracy"] < 0.6
    iv = out["sep"]["accuracy_interval"]
    assert iv["low"] <= out["sep"]["accuracy"] <= iv["high"] and iv["resamples"] == 200
    assert set(out["sep"]["recall"]) == {0, 1, 2}


def test_bootstrap_interval_is_reproducible_and_counts_undefined():
    y = np.repeat([0, 1], 50)
    x = np.arange(100, dtype=float)
    a = D.bootstrap_interval(lambda i: x[i].mean(), y, 300, 3)
    b = D.bootstrap_interval(lambda i: x[i].mean(), y, 300, 3)
    assert a == b and a["low"] < 49.5 < a["high"] and a["undefined_resamples"] == 0
    c = D.bootstrap_interval(lambda i: np.nan, y, 10, 3)
    assert c["low"] is None and c["undefined_resamples"] == 10


def test_descriptive_config_copies_the_plan():
    cfg = yaml.safe_load((REPO_ROOT / "configs/p5_descriptive_v1.yaml").read_text())
    ladder = yaml.safe_load((REPO_ROOT / "configs/p4_ladder_v1.yaml").read_text())
    plan = (REPO_ROOT / "docs/preregistration.md").read_text()
    assert cfg["abstention_coverage"] == 0.8 and "coverage 0.8 on R0 VALIDATION" in plan
    assert cfg["bootstrap_resamples"] == 2000 and "2,000 for secondary intervals" in plan
    f3 = sorted(r for r in ladder["rungs"] if r.startswith("F3"))
    assert sorted(cfg["worst_group"]["rungs"]) == f3 == sorted(cfg["flips"]["rungs"])
    assert cfg["worst_group"]["n_groups"] == 3 and "Einstein-radius tercile on F3" in plan
    assert cfg["ideal_observer"]["nonlinear_cut"] == 1.0 and "`prior_nonlinearity_max` > 1" in plan
    assert (REPO_ROOT / cfg["blind_floor"]["spec"]).is_file()


def test_los_vectors_places_values_in_canonical_rows():
    script = load_module("scripts/p5_descriptive.py", "p5_descriptive_los")
    doc = {"results": {"variants": {
        "F6_los_1": {"classes": {"cdm": {"per_image": {"snr_prior_los": [1.0, None]}},
                                 "axion": {"per_image": {"snr_prior_los": [3.0, 4.0]}}}},
        "R0": {"classes": {"cdm": {"per_image": {"snr_prior": [5.0, 6.0]}}}}}}}
    out = script.los_vectors([doc], ["R0", "F6_los_1"], "snr_prior_los", 3)
    assert list(out) == ["F6_los_1"]
    v = out["F6_los_1"]
    assert np.isnan(v[:3]).all() and v[3] == 1.0 and np.isnan(v[4:6]).all()
    assert list(v[6:8]) == [3.0, 4.0] and np.isnan(v[8])


@sim_extra
def test_iter_sim_split_blocks_matches_generate_sim_split():
    from lenser.data import digest, generate_sim_split, iter_sim_split_blocks
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    s = SimSettings.from_dict({"num_pix": 32, "n_sub": 3}, base=PRESETS["deeplensesim_model_I"]).to_dict()
    X, y, h = generate_sim_split(s, 5, 0, 5, workers=1, block=2)
    for workers in (1, 2):
        blocks = list(iter_sim_split_blocks(s, 5, 0, 5, workers=workers, block=2))
        assert [(b[0], b[1]) for b in blocks] == [(c, st) for c in range(3) for st in (0, 2, 4)]
        assert np.array_equal(np.concatenate([b[2] for b in blocks]), X)
        assert digest([x for b in blocks for x in b[3]]) == digest(h)


def _synthetic_prepared(n=30):
    """A tiny prepared-input dict as p5_evaluate.prepare returns it: one model unit with 2 seeds, rungs R0,
    F3_lens_large and F6_los_1. The model never predicts axion (class 2)."""
    from lenser.evaluate import Rows

    rng = np.random.default_rng(4)
    y = np.repeat([0, 1, 2], n)
    lens = np.concatenate([c * 10**9 + np.arange(n) for c in range(3)])
    rungs = ["R0", "F3_lens_large", "F6_los_1"]

    def p():
        q = rng.dirichlet([3, 3, 0.2], size=3 * n)
        return q / q.sum(axis=1, keepdims=True)
    probs = {("u", r): Rows(p(), lens) for r in rungs}
    probs_seeds = {("u", s, r): Rows(p(), lens) for s in (0, 1) for r in rungs}
    info = {}
    for r in rungs:
        for m in ("snr_prior", "snr_oracle", "prior_nonlinearity_max"):
            v = np.full(3 * n, np.nan)
            v[n:3 * n] = rng.uniform(0.5, 4.0, 2 * n) if m != "prior_nonlinearity_max" else rng.uniform(0, 2, 2 * n)
            if m == "snr_oracle":
                v[n:3 * n] += 4.0
            info[(r, m)] = Rows(v, lens)
    d = {"family": {"model_units": ["u"]}, "rungs": rungs,
         "rung_index": {r: {"labels": y, "lens": lens} for r in rungs}, "info": info,
         "store": {"probs": probs, "probs_seeds": probs_seeds, "val_probs": {"u": p()},
                   "val_probs_seeds": {("u", s): p() for s in (0, 1)}}}
    cfg = {"reference_rung": "R0", "abstention_coverage": 0.8, "bootstrap_resamples": 20,
           "worst_group": {"rungs": ["F3_lens_large"], "key": "theta_E", "n_groups": 3},
           "flips": {"rungs": ["F3_lens_large"]},
           "ideal_observer": {"yardstick": "snr_prior", "yardstick_los": "snr_prior_los_infl", "upper": "snr_oracle",
                              "nonlinearity": "prior_nonlinearity_max", "nonlinear_cut": 1.0}}
    images = rng.uniform(0, 1, (3 * n, 16, 16)).astype(np.float16)
    theta = rng.uniform(0.8, 1.6, 3 * n)

    def loader(r, keys):
        out = {"lens": lens, "images": images}
        if keys:
            out["meta"] = {"theta_E": theta}
        return out
    notes = {r: {"line_of_sight": r.startswith("F6"), "minimal_nuisance": False, "instrument_grid": False}
             for r in rungs}
    spec = {"features": {"total_flux": {}, "radial_profile": {"bins": 4}}, "l2": 0.01}
    blind = (rng.normal(size=(60, 5)), np.repeat([0, 1, 2], 20))
    return d, cfg, loader, notes, spec, blind, y, n


def test_run_uses_the_inflated_line_of_sight_yardstick_and_flags_undefined_values():
    import json

    script = load_module("scripts/p5_descriptive.py", "p5_descriptive_synth")
    d, cfg, loader, notes, spec, blind, y, n = _synthetic_prepared()
    los_vec = np.array(d["info"][("F6_los_1", "snr_prior")].values) * 0.5
    los_vec[n:n + 3] = np.nan                         # three cdm lenses with no finite t*: flagged, not reported
    res = script.run(d, cfg, loader, blind, spec, {"F6_los_1": los_vec}, notes, log=lambda *_: None)
    json.dumps(res, allow_nan=False, sort_keys=True)
    io = res["ideal_observer"]
    assert io["F6_los_1"]["yardstick"] == "snr_prior_los_infl" and io["F6_los_1"]["line_of_sight"] is True
    assert io["R0"]["yardstick"] == "snr_prior"
    cdm = io["F6_los_1"]["classes"]["cdm"]
    assert cdm["n_flagged"] == 3 and cdm["n_with_information"] == n - 3 and cdm["n_computed"] == n
    assert cdm["ceiling"] <= cdm["ceiling_oracle"]
    # the model never predicts axion: its gap rows are undefined (None), not an error
    rows = res["worst_group"]["F3_lens_large"]["u"]["ensemble"]["rows"]
    assert all(r["gap"] is None and r["n_predicted"] == 0 for r in rows if r["class"] == 2)
    # a line-of-sight rung without line-of-sight values (or values on a rung without one) is refused
    with pytest.raises(SystemExit, match="line-of-sight"):
        script.run(d, cfg, loader, blind, spec, {}, notes, log=lambda *_: None)
    with pytest.raises(SystemExit, match="line-of-sight"):
        script.run(d, cfg, loader, blind, spec, {"F6_los_1": los_vec, "R0": los_vec}, notes, log=lambda *_: None)


def test_run_reports_a_class_with_no_information_values():
    script = load_module("scripts/p5_descriptive.py", "p5_descriptive_synth2")
    d, cfg, loader, notes, spec, blind, y, n = _synthetic_prepared()
    from lenser.evaluate import Rows

    v = np.array(d["info"][("R0", "snr_prior")].values)
    v[2 * n:] = np.nan                                 # no axion values on R0
    d["info"][("R0", "snr_prior")] = Rows(v, d["rung_index"]["R0"]["lens"])
    res = script.run(d, cfg, loader, blind, spec, {"F6_los_1": d["info"][("F6_los_1", "snr_prior")].values},
                     notes, log=lambda *_: None)
    ax = res["ideal_observer"]["R0"]["classes"]["axion"]
    assert ax["ceiling"] is None and ax["n_flagged"] == n


def test_share_nonlinear_counts_undefined_values_as_nonlinear():
    y = np.repeat([0, 1, 2], 4)
    snr = np.full(12, np.nan)
    snr[4:8] = 2.0
    nl = np.full(12, np.nan)
    nl[4:8] = [0.5, np.nan, 2.0, 0.1]
    out = D.ideal_observer_rows(onehot_probs(y), y, snr, 1, nl)
    assert out["share_nonlinear"] == 0.5 and out["n_nonlinearity_undefined"] == 1


def test_rung_notes_follow_the_ladder():
    script = load_module("scripts/p5_descriptive.py", "p5_descriptive_notes")
    ladder = yaml.safe_load((REPO_ROOT / "configs/p4_ladder_v1.yaml").read_text())
    notes = script.rung_notes(ladder)
    assert {r for r, v in notes.items() if v["line_of_sight"]} == {"F6_los_0.5", "F6_los_1", "R4b"}
    assert notes["F4_cosmos"]["minimal_nuisance"] and notes["F4_cosmos_twin"]["minimal_nuisance"]
    assert notes["F7_hst_f160w"]["instrument_grid"] and not notes["R0"]["instrument_grid"]


def test_descriptive_config_names_existing_measures_and_the_tagged_spec():
    from lenser.evaluate import MEASURES

    cfg = yaml.safe_load((REPO_ROOT / "configs/p5_descriptive_v1.yaml").read_text())
    io = cfg["ideal_observer"]
    assert io["yardstick_los"] == "snr_prior_los_infl" and io["yardstick_los"] in MEASURES   # QA D107 H1
    assert io["yardstick"] in MEASURES and io["upper"] in MEASURES
    assert cfg["blind_floor"]["spec"] == "configs/p4_lensing_blind_v1.yaml"
    spec = yaml.safe_load((REPO_ROOT / cfg["blind_floor"]["spec"]).read_text())
    assert spec["train"] == {"data": "configs/p4_final_data_v1.yaml", "split": "train"}


@sim_extra
def test_training_features_checks_the_recorded_digest():
    from lenser.data import digest, generate_sim_split
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    script = load_module("scripts/p5_descriptive.py", "p5_descriptive_train")
    cfg = {"preset": "deeplensesim_model_I", "overrides": {"num_pix": 32, "n_sub": 3}, "base_seed": 5,
           "splits": {"train": {"split_id": 0, "n_per_class": 3}}}
    s = SimSettings.from_dict(cfg["overrides"], base=PRESETS[cfg["preset"]]).to_dict()
    _, _, h = generate_sim_split(s, 5, 0, 3, workers=1)
    spec = {"total_flux": {}, "radial_profile": {"bins": 4}}
    F, y = script.training_features(cfg, digest(h), spec, workers=1, block=2, log=lambda *_: None)
    assert F.shape == (9, 5) and list(y) == [0, 0, 0, 1, 1, 1, 2, 2, 2]
    with pytest.raises(SystemExit, match="differ"):
        script.training_features(cfg, "0" * 64, spec, workers=1, block=2, log=lambda *_: None)
