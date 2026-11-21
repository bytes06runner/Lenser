"""lenser.evaluate (D-060, D-061): every test kind on synthetic data with a planted answer that differs between model
units, the robustness rule, and the rule that only a genuinely undefined statistic may count as 'not supported'."""

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT
from lenser import evaluate as E

FAMILY = yaml.safe_load((REPO_ROOT / "configs/prereg_family_v1.yaml").read_text())
U0, U1, U2 = FAMILY["model_units"]


def _softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def _shift(p, y, cls, frac, rng, conf=0.95):
    """A shortcut-collapse shift: `frac` of true-cls images lost to another class, as many others confidently cls."""
    q = p.copy()
    own, other = np.flatnonzero(y == cls), np.flatnonzero(y != cls)
    k = int(round(frac * len(own)))
    for i in rng.choice(own, k, replace=False):
        q[i] = (1 - conf) / 2
        q[i, (cls + 1) % 3] = conf
    for i in rng.choice(other, k, replace=False):
        q[i] = (1 - conf) / 2
        q[i, cls] = conf
    return q


def _world(n=400, seed=0):
    """Unit 0: no effect anywhere. Unit 1: every effect, in all 5 seeds. Unit 2: every effect in the ensemble but only
    in 3 of 5 seeds (supported, not robust)."""
    rng = np.random.default_rng(seed)
    y = np.repeat(np.arange(3), n)
    lens = np.concatenate([c * 10**9 + np.arange(n) for c in range(3)])
    z = rng.normal(size=(len(y), 3)) * 1.5 + 2.0 * np.eye(3)[y]
    base = _softmax(z)
    rungs = sorted(E.family_rungs(FAMILY))
    index = {r: {"labels": y, "lens": lens} for r in rungs}
    probs, probs_ts, seeds, seeds_ts = {}, {}, {}, {}

    def effects(p, frac):
        # members share the cue that fails, so they fail on the SAME images (fixed rng per shift)
        out = {r: p for r in rungs}
        if frac > 0:
            out["F3_lens_large"] = _shift(p, y, 2, frac, np.random.default_rng(101))   # P-1, P-2, P-5
            out["F5_pyhalo_0.025"] = _shift(p, y, 1, frac, np.random.default_rng(202))  # P-4
        return out

    for unit, fracs in ((U0, [0.0] * 5), (U1, [0.15] * 5), (U2, [0.4, 0.4, 0.4, 0.0, 0.0])):
        members = [effects(base, f) for f in fracs]
        for s, m in enumerate(members):
            for r in rungs:
                seeds[(unit, s, r)] = m[r]
                seeds_ts[(unit, s, r)] = m[r]                                # temperature 1: still overconfident
        for r in rungs:
            probs[(unit, r)] = np.mean([m[r] for m in members], axis=0)
            probs_ts[(unit, r)] = probs[(unit, r)]
    info = {}
    oracle = np.where(y > 0, rng.gamma(3.0, 5.0, len(y)), np.nan)           # the same lens values on every rung, so
    refit = np.where(y > 0, rng.uniform(0, 2, len(y)), np.nan)               # the P-3 setup cannot fake a P-1 effect
    for r in rungs:
        info[(r, "snr_oracle")], info[(r, "snr_refit")] = oracle, refit
        info[(r, "snr_prior")] = refit                                        # P-6 uses the prior-aware S/N
    # P-3 for units 1 and 2: on the pooled rungs their correctness follows the refit S/N, not the oracle S/N
    def refit_driven(p, refit):
        q = p.copy()
        flip = (y > 0) & np.isfinite(refit) & (refit < 0.6)
        q[flip] = np.roll(np.eye(3)[y[flip]], 1, axis=1) * 0.8 + 0.1
        return q / q.sum(axis=1, keepdims=True)

    for unit in (U1, U2):
        for r in FAMILY["tests"][3]["rungs"]:
            refit = info[(r, "snr_refit")]
            for s in range(5):                                                  # each member on its own probabilities
                seeds[(unit, s, r)] = refit_driven(seeds[(unit, s, r)], refit)
            probs[(unit, r)] = np.mean([seeds[(unit, s, r)] for s in range(5)], axis=0)
            probs_ts[(unit, r)] = probs[(unit, r)]
            for s in range(5):
                seeds_ts[(unit, s, r)] = seeds[(unit, s, r)]
    return probs, probs_ts, index, info, seeds, seeds_ts


def _wrap(store, lens):
    return None if store is None else {k: E.Rows(np.asarray(v), lens) for k, v in store.items()}


def _run(family, probs, probs_ts, index, info, probs_seeds=None, probs_ts_seeds=None, **kw):
    """run_family on plain arrays from _world: wrap them with the R0 lens ids (the rows _world builds)."""
    lens = index["R0"]["lens"]
    return E.run_family(family, _wrap(probs, lens), _wrap(probs_ts, lens), index, _wrap(info, lens),
                        probs_seeds=_wrap(probs_seeds, lens), probs_ts_seeds=_wrap(probs_ts_seeds, lens),
                        allow_fewer_resamples=True, **kw)


def test_family_expands_to_sixteen_tests_and_checks_fields():
    tests = E.expand_family(FAMILY)
    assert len(tests) == 19 and len({t["test_id"] for t in tests}) == 19
    lv = E.holm_levels(19, 0.05)
    assert lv[0] == pytest.approx(0.05 / 19) and lv[-1] == pytest.approx(0.05)
    with pytest.raises(ValueError):
        E.expand_family(dict(FAMILY, tests=[dict(FAMILY["tests"][1], **{"class": "vortex"})]))   # typo
    with pytest.raises(ValueError):
        E.expand_family(dict(FAMILY, tests=[{k: v for k, v in FAMILY["tests"][2].items() if k != "versus"}]))
    with pytest.raises(ValueError):
        E.expand_family(dict(FAMILY, tests=[dict(FAMILY["tests"][3], better="snr_magic")]))


def test_planted_answers_per_unit_and_robustness():
    probs, probs_ts, index, info, seeds, seeds_ts = _world()
    res = _run(FAMILY, probs, probs_ts, index, info, n_boot=499, probs_seeds=seeds, probs_ts_seeds=seeds_ts)
    by = {t["test_id"]: t for t in res["tests"]}
    assert not any("undefined" in t for t in res["tests"])
    for h in ("P-1", "P-2", "P-3", "P-4", "P-5"):
        assert not by[f"{h}:{U0}"]["supported"], h                      # no effect planted
        assert by[f"{h}:{U1}"]["supported"] and by[f"{h}:{U1}"]["robust"], h
    for h in ("P-1", "P-2", "P-4"):
        assert by[f"{h}:{U2}"]["supported"] and not by[f"{h}:{U2}"]["robust"], h   # 3 of 5 seeds only
        assert by[f"{h}:{U2}"]["seeds_with_effect"] == 3
    assert by["C2"]["supported"] and "robust" not in by["C2"]
    # P-3 is directional: swapping the two measures removes the effect
    swapped = dict(FAMILY, tests=[dict(t, better=t["worse"], worse=t["better"]) if t["kind"] == "auc_difference"
                                  else t for t in FAMILY["tests"]])
    res2 = _run(swapped, probs, probs_ts, index, info, n_boot=199)
    assert not {t["test_id"]: t for t in res2["tests"]}[f"P-3:{U1}"]["supported"]
    # P-5 uses the temperature-scaled probabilities: well-calibrated scaled probabilities remove the effect
    calm_ts = {k: (probs[(k[0], "R0")] if k[1] == "F3_lens_large" else v) for k, v in probs_ts.items()}
    res3 = _run(FAMILY, probs, calm_ts, index, info, n_boot=199)
    assert not {t["test_id"]: t for t in res3["tests"]}[f"P-5:{U1}"]["supported"]


def test_pipeline_errors_stop_the_run_instead_of_counting_as_not_supported():
    probs, probs_ts, index, info, _, _ = _world(n=60)
    bad = dict(probs)
    bad[(U1, "F3_lens_large")] = bad[(U1, "F3_lens_large")][:-5]                 # truncated
    with pytest.raises(ValueError):
        _run(FAMILY, bad, probs_ts, index, info, n_boot=20)
    short = dict(info)
    short[("R0", "snr_refit")] = short[("R0", "snr_refit")][:-1]
    with pytest.raises(ValueError):
        _run(FAMILY, probs, probs_ts, index, short, n_boot=20)
    perm = dict(index)
    perm["F2_noise_x2"] = {"labels": index["R0"]["labels"], "lens": np.roll(index["R0"]["lens"], 1)}
    with pytest.raises(ValueError):                                             # rows not the same lenses
        _run(FAMILY, probs, probs_ts, perm, info, n_boot=20)
    missing = {k: v for k, v in probs.items() if k != (U2, "R0")}
    with pytest.raises(ValueError):
        _run(FAMILY, missing, probs_ts, index, info, n_boot=20)


def test_only_an_undefined_statistic_counts_as_not_supported():
    probs, probs_ts, index, info, _, _ = _world(n=60)
    for k in list(probs):
        probs[k] = np.tile([1.0, 0.0, 0.0], (len(index["R0"]["labels"]), 1))   # nothing predicted as cdm or vortex
        probs_ts[k] = probs[k]
    res = _run(FAMILY, probs, probs_ts, index, info, n_boot=30)
    gap = [t for t in res["tests"] if t["hypothesis"] in ("P-2", "P-4", "P-5")]
    assert all(t["p_value"] == 1.0 and "undefined" in t and not t["supported"] for t in gap)


def test_missing_information_values_are_counted():
    probs, probs_ts, index, info, _, _ = _world(n=60)
    holes = dict(info)
    v = holes[("F5_pyhalo_0.025", "snr_refit")].copy()
    cdm_rows = np.flatnonzero(index["R0"]["labels"] == 1)
    v[cdm_rows[:7]] = np.nan
    holes[("F5_pyhalo_0.025", "snr_refit")] = v
    res = _run(FAMILY, probs, probs_ts, index, holes, n_boot=20)
    c2 = next(t for t in res["tests"] if t["test_id"] == "C2")
    assert c2["n_missing_information"] == 7 and c2["n"] == 60 - 7


def test_lensing_blind_feature_list_is_informative_on_model_inputs():
    """Every committed feature varies across min-max scaled images (a constant feature carries no information)."""
    import importlib.util

    if not importlib.util.find_spec("lenstronomy"):
        pytest.skip("needs the sim extra")
    from lenser.confirmatory import image_statistics
    from lenser.data import generate_sim_split
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    cfg = yaml.safe_load((REPO_ROOT / "configs/p4_lensing_blind_v1.yaml").read_text())
    assert "peak_flux" not in cfg["features"]
    s = SimSettings.from_dict({"num_pix": 40, "pix_scale": 0.15, "n_sub": 5, "vortex_n": 10},
                              base=PRESETS["deeplensesim_model_I"]).to_dict()
    X, _, _ = generate_sim_split(s, 5, 0, 6, workers=1)
    F = image_statistics(X.astype(np.float64), cfg["features"])
    assert np.all(F.std(axis=0) > 0)
    peak = image_statistics(X.astype(np.float64), {"peak_flux": {}})
    assert np.allclose(peak, 1.0)                                        # why peak_flux was dropped


def test_misaligned_or_unlabelled_arrays_are_refused():
    """Code QA 2026-11-21 Q2: a permuted array, a plain array or too few resamples cannot reach the tests."""
    probs, probs_ts, index, info, _, _ = _world(n=60)
    lens = index["R0"]["lens"]
    P, PT, INF = _wrap(probs, lens), _wrap(probs_ts, lens), _wrap(info, lens)
    perm = np.random.default_rng(0).permutation(len(lens))
    k = (U1, "F3_lens_large")
    moved = dict(P)
    moved[k] = E.Rows(P[k].values[perm], lens[perm])           # rows permuted together with their ids
    with pytest.raises(ValueError, match="canonical order"):
        E.run_family(FAMILY, moved, PT, index, INF, allow_fewer_resamples=True, n_boot=20)
    plain = dict(P)
    plain[k] = probs[k]
    with pytest.raises(ValueError, match="Rows"):
        E.run_family(FAMILY, plain, PT, index, INF, allow_fewer_resamples=True, n_boot=20)
    with pytest.raises(ValueError, match="registered"):
        E.run_family(FAMILY, P, PT, index, INF, n_boot=20)


def test_information_vectors_from_runs_and_seals():
    """Code QA Q3: rows filled from the runs; an unchanged class takes R0's values only when its sealed files are
    byte-identical to R0's; a changed class with no run stays NaN; base seed and split must match."""
    n = 4

    def doc(variants, n_pc=n, seed=7, split=3):
        return {"provenance": {"config": {"name": "x", "base_seed": seed, "split_id": split, "n_per_class": n_pc}},
                "results": {"variants": {r: {"classes": {c: {"per_image": {"snr_refit": vals}}
                                                          for c, vals in cl.items()}} for r, cl in variants.items()}}}
    r0 = doc({"R0": {"cdm": [1.0, 2.0, 3.0, 4.0], "axion": [5.0, 6.0, 7.0, 8.0]}})
    f5 = doc({"F5": {"cdm": [0.1, None]}}, n_pc=2)                         # first 2 cdm images only, one undefined
    files = {f"images_{c}_000000.npy": f"h_{c}" for c in ("no_sub", "cdm", "axion")}
    seals = {"R0": {"files": files}, "F5": {"files": {**files, "images_cdm_000000.npy": "changed"}},
             "F6": {"files": {k: "other" for k in files}}}
    info, rep = E.information_vectors([r0, f5], seals, ["R0", "F5", "F6"], ["snr_refit"], n, 7, 3)
    v = info[("F5", "snr_refit")]
    assert np.array_equal(v.lens, E.lens_ids(n))
    assert np.all(np.isnan(v.values[:n]))                                        # no_sub rows
    assert v.values[n] == 0.1 and np.all(np.isnan(v.values[n + 1:2 * n]))       # computed subset, rest NaN
    assert list(v.values[2 * n:]) == [5.0, 6.0, 7.0, 8.0]                         # axion files identical -> R0 values
    assert rep["F5/axion"].startswith("R0") and rep["F6/cdm"] == "missing"
    assert np.all(np.isnan(info[("F6", "snr_refit")].values))
    with pytest.raises(ValueError, match="base_seed"):
        E.information_vectors([doc({"R0": {"cdm": [1.0], "axion": [1.0]}}, seed=8)], seals, ["R0"], ["snr_refit"], n, 7, 3)
    with pytest.raises(ValueError, match="two runs"):
        E.information_vectors([r0, r0], seals, ["R0"], ["snr_refit"], n, 7, 3)


def test_p6_information_versus_confidence_planted():
    """P-6 (D-083): supported when correctness follows the information value and confidence is uninformative; not
    supported when confidence already ranks the errors (here: confidence is a function of correctness)."""
    rng = np.random.default_rng(5)
    n = 300
    y = np.repeat(np.arange(3), n)
    lens = E.lens_ids(n)
    snr = np.where(y > 0, rng.gamma(2.0, 2.0, len(y)), np.nan)
    correct = np.where(y > 0, rng.random(len(y)) < 1 / (1 + np.exp(-(snr - 4.0))), True)
    pred = np.where(correct, y, (y + 1) % 3)
    conf = rng.uniform(0.4, 0.99, len(y))                                    # unrelated to correctness
    p = np.full((len(y), 3), 0.0)
    p[np.arange(len(y)), pred] = conf
    for k in range(len(y)):
        others = [c for c in range(3) if c != pred[k]]
        p[k, others] = (1 - conf[k]) / 2
    t = {"kind": "information_vs_confidence", "rung": "F3_lens_large", "classes": ["cdm", "axion"],
         "measure": "snr_prior", "test_id": "P-6:u", "model": "u"}
    info = {("F3_lens_large", "snr_prior"): snr}
    r = E.run_test(t, {("u", "F3_lens_large"): p}, {}, y, lens, info, 499)
    assert r["estimate"] > 0.2 and r["p_value"] < 0.01 and r["n_rows"] == 2 * n
    assert r["auc_information"] > r["auc_confidence"]
    honest = p.copy()                                                         # confidence high exactly when right
    honest_conf = np.where(correct, 0.99, 0.4)
    for k in range(len(y)):
        honest[k] = (1 - honest_conf[k]) / 2
        honest[k, pred[k]] = honest_conf[k]
    r2 = E.run_test(t, {("u", "F3_lens_large"): honest}, {}, y, lens, info, 499)
    assert r2["estimate"] < 0 and r2["p_value"] > 0.5


def test_information_vectors_refuse_wrong_lengths_and_unknown_rungs():
    n = 2
    files = {f"images_{c}_000000.npy": c for c in ("no_sub", "cdm", "axion")}
    seals = {"R0": {"files": files}}

    def doc(vals, rung="R0"):
        return {"provenance": {"config": {"name": "x", "base_seed": 1, "split_id": 2, "n_per_class": n}},
                "results": {"variants": {rung: {"classes": {c: {"per_image": {"snr_refit": vals}} for c in ("cdm", "axion")}}}}}
    with pytest.raises(ValueError, match="expected 2"):
        E.information_vectors([doc([1.0])], seals, ["R0"], ["snr_refit"], n, 1, 2)
    with pytest.raises(ValueError, match="not a rung"):
        E.information_vectors([doc([1.0, 2.0], rung="R9")], seals, ["R0"], ["snr_refit"], n, 1, 2)


def test_p6_undefined_per_class_auc_is_written_as_none(tmp_repo, entry):
    """D-085 check L-5: a class with no errors has an undefined AUC; the results file must still be writable."""
    from lenser import provenance
    from lenser.results_io import write_results

    n = 40
    y = np.repeat(np.arange(3), n)
    lens = E.lens_ids(n)
    rng = np.random.default_rng(1)
    snr = np.where(y > 0, rng.gamma(2.0, 2.0, len(y)), np.nan)
    pred = y.copy()
    wrong = (y == 2) & (rng.random(len(y)) < 0.5)                        # cdm always right, axion half wrong
    pred[wrong] = 0
    p = np.full((len(y), 3), 0.1)
    p[np.arange(len(y)), pred] = 0.8
    t = {"kind": "information_vs_confidence", "rung": "F3_lens_large", "classes": ["cdm", "axion"],
         "measure": "snr_prior", "test_id": "P-6:u", "model": "u"}
    r = E.run_test(t, {("u", "F3_lens_large"): p}, {}, y, lens, {("F3_lens_large", "snr_prior"): snr}, 99)
    assert r["per_class"]["cdm"]["auc_information"] is None and r["per_class"]["cdm"]["auc_confidence"] is None
    assert isinstance(r["per_class"]["axion"]["auc_information"], float)
    prov = provenance.collect(seed=0, config={}, dataset_version="t", entry_point=entry, repo_root=tmp_repo)
    write_results(tmp_repo / "p6.json", results={"P-6": r}, provenance=prov)
