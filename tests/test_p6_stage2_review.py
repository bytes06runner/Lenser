"""D-148: the rules added to the stage-2 analysis before the prereg-v2 tag, after the independent review
(docs/audits/P6_prereg_v2_review.md)."""

from pathlib import Path

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module
from lenser import stage2_stats as T
from lenser.uncertainty import augrc

st = load_module("scripts/p6_stage2_stats.py", "p6_stage2_stats_review")
CFG = yaml.safe_load((REPO_ROOT / "configs/p6_stage2_v1.yaml").read_text())
TESTS = yaml.safe_load((REPO_ROOT / "configs/p6_stage2_tests_v1.yaml").read_text())
N = 60
Y = np.repeat(np.arange(3), N // 3)
BAD = np.eye(3)[np.full(N, 2)] * 0.97 + 0.01
GOOD = np.eye(3)[Y] * 0.97 + 0.01


def test_augrc_tied_equals_augrc_without_ties_and_ignores_order_with_ties():
    rng = np.random.default_rng(0)
    p = rng.dirichlet(np.ones(3), 300)
    y = rng.integers(0, 3, 300)
    c = rng.uniform(size=300)
    assert T.augrc_tied(p, y, c) == pytest.approx(augrc(p, y, c))
    flat = np.ones(300)                                    # saturated score: every image tied
    perm = rng.permutation(300)
    a, b = T.augrc_tied(p, y, flat), T.augrc_tied(p[perm], y[perm], flat)
    assert a == pytest.approx(b)
    err = np.mean(p.argmax(1) != y)
    assert a == pytest.approx(err * (300 + 1) / (2 * 300))  # expected AUGRC of a random order


def test_m1_fix_needs_coverage_and_a_bound():
    ms = [{"R__p0": BAD, "R__rank": np.where(Y == 2, 0.1, 0.9)} for _ in range(5)]   # answers only the right ones
    good = st.m1_fix(ms, "R", Y, 0.5, 999, 1, None, 0.05, TESTS["m1_fix"])
    assert good["fixed"] and good["coverage"] == pytest.approx(1 / 3)
    tiny = [{"R__p0": BAD, "R__rank": np.where(np.arange(N) == N - 1, 0.1, 0.9)} for _ in range(5)]  # 1 image answered
    low = st.m1_fix(tiny, "R", Y, 0.5, 999, 1, None, 0.05, TESTS["m1_fix"])
    assert low["coverage"] < TESTS["m1_fix"]["min_coverage"] and not low["fixed"]


def _set(prefix, rungs, arrays, galaxy=True):
    out = {}
    for s in range(5):
        m = {"labels": Y, "lens": np.arange(N)}
        for r in rungs:
            for k, v in arrays.items():
                m[f"{r}__{k}"] = GOOD if r == "R0" else v
            m[f"{r}__rank"] = np.where(Y == 2, 0.1, 0.9)
        if galaxy:
            for r in ("R4a", "F4_cosmos", "F4_cosmos_twin", "R4b"):
                m[f"{r}__galaxy"] = np.arange(N) // 2
        out[f"{prefix}__s{s}"] = m
    return out


def _stage1(rungs):
    out = {}
    for u in ("resnet18_pt", "resnet18_scratch", "vit_tiny"):
        out.update(_set(u, rungs, {"p0": BAD, "p2": BAD, "p4": BAD}))
    return out


def _cfg():
    return {**CFG, "statistics": {**CFG["statistics"], "bootstrap_resamples": 999}}


TH = {u: 0.5 for u in ("resnet18_pt", "resnet18_scratch", "vit_tiny", "m5")}


def test_n_is_n1_only_for_m5_and_m6_inherits_m5s_r0_rule():
    rungs = ["R0", "N1_lumpy_source", "N2_psf_0.3_noise_x3"]
    m5 = _set("m5", rungs, {"p0": GOOD})
    for m in m5.values():
        m["N2_psf_0.3_noise_x3__p0"] = BAD                 # M5 fails the covered N2, fixes the unseen N1
    out = st.run(_stage1(rungs), _cfg(), m5, TH, log=lambda *_: None, tests=TESTS)
    assert out["family_verdicts"]["M5/resnet18_pt"]["N"] == {"n_fixed": 1, "n_rungs": 1, "fixed": True}
    assert out["family_verdicts"]["M2/resnet18_pt"]["N"]["n_rungs"] == 2
    assert out["r0_noninferiority"]["M6/resnet18_pt"]["inherited_from"] == "M5"
    assert out["verdict_retraining"]["M6"]["r0_ok"] == out["verdict_retraining"]["M5"]["r0_ok"]


def test_member_count_and_missing_galaxies_are_refused():
    rungs = ["R0", "R4a"]
    s1 = _stage1(rungs)
    del s1["vit_tiny__s4"]
    with pytest.raises(SystemExit, match="expected 5 members"):
        st.run(s1, _cfg(), None, TH, log=lambda *_: None, tests=TESTS)
    s1 = {}
    for u in ("resnet18_pt", "resnet18_scratch", "vit_tiny"):
        s1.update(_set(u, rungs, {"p0": BAD, "p2": BAD, "p4": BAD}, galaxy=False))
    with pytest.raises(SystemExit, match="source-galaxy ids missing"):
        st.run(s1, _cfg(), None, TH, log=lambda *_: None, tests=TESTS)


def test_lens_order_mismatch_is_refused():
    rungs = ["R0", "F7_euclid_vis"]
    m5 = _set("m5", rungs, {"p0": GOOD})
    m5["m5__s2"]["lens"] = np.arange(N)[::-1]
    with pytest.raises(SystemExit, match="lens ids differ"):
        st.run(_stage1(rungs), _cfg(), m5, TH, log=lambda *_: None, tests=TESTS)


def test_which_kind_rule():
    yes, no = {"M2": {"yes": True}}, {"M2": {"yes": False}}
    r_yes, r_no = {"M5": {"yes": True}}, {"M5": {"yes": False}}
    assert st.which_kind(yes, r_no, None) == "post hoc"
    assert st.which_kind(no, r_yes, None) == "retraining"
    assert st.which_kind(no, None, None) == "none"
    assert st.which_kind(yes, r_yes, {"m5_better": 5, "m5_worse": 1}) == "retraining"
    assert st.which_kind(yes, r_yes, {"m5_better": 1, "m5_worse": 5}) == "post hoc"
    assert st.which_kind(yes, r_yes, {"m5_better": 2, "m5_worse": 2}) == "no detectable difference"


def test_m0_replication_and_descriptive_metrics():
    rungs = ["R0", "F1_psf_0.2", "F1_psf_0.45", "F2_noise_x2"]
    out = st.run(_stage1(rungs), _cfg(), None, TH, log=lambda *_: None, tests=TESTS)
    assert out["m0_replication"]["replicated"]                     # always-class-2: Brier near 4/3 everywhere
    assert out["m0_replication"]["per_unit"]["vit_tiny"]["n_rungs"] == 3
    d = out["descriptive"]["M0/resnet18_pt"]["F1_psf_0.2"]
    assert d["brier"] > 2 / 3 and d["accuracy"] == pytest.approx(1 / 3) and d["confident_error_rate"] == 1.0
    assert out["descriptive"]["M0/resnet18_pt/collapse"]["F1_psf_0.2"][0]["max_predicted_share"] == 1.0
    assert out["which_kind"] == "none"


def test_confirm_run_refuses_v1_ladder_and_an_uncommitted_pick(tmp_path, monkeypatch):
    docs = {"c.json": {"provenance": {"git_dirty": False},
                       "results": {"stage": "confirm", "files": {}, "m1_thresholds": {}, "ladder": "configs/p4_ladder_v1.yaml"}}}
    monkeypatch.setattr("lenser.results_io.read_results", lambda p: docs[p.name])
    with pytest.raises(SystemExit, match="p6_ladder_v2"):
        st.main(["--methods", str(tmp_path / "c.json"), "--out", str(tmp_path / "o.json"), "--repo", str(REPO_ROOT)])
    f = REPO_ROOT / "results" / "p6" / "__not_committed_pick__.json"
    try:
        f.write_text("{}")
        with pytest.raises(SystemExit, match="not in the prereg-v2 commit"):
            st.committed_at_tag(f, REPO_ROOT)
    finally:
        f.unlink()


def test_stage1_gate_cannot_open_a_v2_set():
    from lenser.seal import SealError, verify_seal_against_tag

    d = sorted((REPO_ROOT / "data/sealed").glob("p6_ladder_v2__*"))
    if not d:
        pytest.skip("no v2 sealed set on this machine")
    with pytest.raises(SealError):
        verify_seal_against_tag(d[0], REPO_ROOT, "prereg-v1")


def test_checks_follow_the_registered_cut_order():
    ck = load_module("scripts/p6_stage2_checks.py", "p6_stage2_checks_review")
    assert ck.expected_runs(CFG, None) == (["F1", "F2", "F3", "F4", "R4a"], [0, 1, 2])
    assert ck.expected_runs(CFG, "k1") == (["F3", "F4", "R4a"], [0, 1, 2])
    assert ck.expected_runs(CFG, "k1+k2") == (["F3", "F4", "R4a"], [0])


def test_fix_models_wait_for_prereg_v2(tmp_path):
    from lenser.seal import PREREG_V2_TAG, tag_exists

    pf = load_module("scripts/p6_predict_fixes.py", "p6_predict_fixes_review")
    if tag_exists(PREREG_V2_TAG, REPO_ROOT):
        pytest.skip("prereg-v2 exists")
    with pytest.raises(SystemExit, match="before the prereg-v2 tag"):
        pf.run(REPO_ROOT / "configs/p4_ladder_v1.yaml", REPO_ROOT, tmp_path)


def test_gpu_estimate_v2_counts_models_and_sessions():
    ge = load_module("scripts/p6_gpu_estimate_v2.py", "p6_gpu_estimate_v2_review")
    fix3 = {"chunks": [{"train_seconds": 3600.0}] * 5, "data": {"seconds_to_generate": 600.0}}
    jobs = {"a": {"models": ["m"], "seeds": [0, 1, 2, 3, 4], "dataset": "sim", "max_seconds": 3 * 3600 + 600},
            "b": {"models": ["m"], "seeds": [0], "dataset": "npz", "max_seconds": 39600}}
    r = ge.estimate(fix3, jobs)
    assert r["jobs"]["a"]["sessions"] == 2 and r["jobs"]["a"]["gpu_hours"] == pytest.approx(5 + 2 * 600 / 3600)
    assert r["jobs"]["b"]["gpu_hours"] == pytest.approx(1.0) and r["total_gpu_hours"] == pytest.approx(6 + 1200 / 3600)


def test_stats_and_power_main_write_their_files_end_to_end(tmp_path, monkeypatch):
    """D-149: the real entry points, through write_results, on a toy development set that includes a rung where
    every image is refused (all ranks 1.0). Catches non-finite values and provenance mismatches at the write."""
    from lenser import provenance
    from lenser.hashing import file_sha256
    from lenser.results_io import read_results, write_results

    pw = load_module("scripts/p6_power_v2.py", "p6_power_v2_e2e")
    rungs = ["R0", "F1_psf_0.2", "F2_noise_x8", "R4a"]
    s1 = _stage1(rungs)
    files = {}
    for k, m in s1.items():
        m["F2_noise_x8__rank"] = np.ones(N)                           # saturated: M1 answers nothing
        f = tmp_path / f"{k}.npz"
        np.savez(f, **m)
        files[k] = {"path": str(f), "sha256": file_sha256(f)}
    prov = provenance.collect(seed=0, config={"name": "toy"}, dataset_version="toy",
                              entry_point=str(REPO_ROOT / "scripts/verify_bib.py"),        # any committed, rarely edited script
                              repo_root=REPO_ROOT)
    prov["git_dirty"] = False
    write_results(tmp_path / "m.json", results={"stage": "dev", "ladder": "configs/p4_ladder_v1.yaml", "files": files,
                  "m1_thresholds": {u: 0.5 for u in ("resnet18_pt", "resnet18_scratch", "vit_tiny")}},
                  provenance=prov, allow_dirty=True)
    st.main(["--methods", str(tmp_path / "m.json"), "--out", str(tmp_path / "s.json"), "--n-boot", "99",
             "--repo", str(REPO_ROOT), "--allow-dirty"])
    doc = read_results(tmp_path / "s.json")
    assert doc["results"]["m1_fix"]["M1/resnet18_pt/F2_noise_x8"]["gap_upper"] is None
    assert "head_to_head_pick" in doc["results"]
    clean = {**doc, "provenance": {**doc["provenance"], "git_dirty": False}}      # dirty only while code is edited
    import lenser.results_io as rio

    real = rio.read_results
    monkeypatch.setattr(rio, "read_results", lambda p: clean if Path(p).name == "s.json" else real(p))
    pw.main([str(tmp_path / "s.json"), str(tmp_path / "p.json"), "--repo", str(REPO_ROOT), "--allow-dirty"])
    assert real(tmp_path / "p.json")["results"]["M2"]["family_size"] == 3 * 3


def test_negligible_changes_are_not_labelled_helps_or_harms():
    t = {"estimate": -0.004}
    assert T.label_row(t, [-1e-3] * 5, True, False, 4, 0.01) == "negligible change"
    assert T.label_row(t, [-1e-3] * 5, True, True, 4, 0.01) == "negligible change"
    assert T.label_row({"estimate": -0.02}, [-1e-2] * 5, True, False, 4, 0.01) == "helps"
    assert T.label_row({"estimate": 0.004}, [1e-3] * 5, True, False, 4, 0.01) == "negligible change"
    assert T.label_row({"estimate": 0.02}, [1e-2] * 5, True, False, 4, 0.01) == "harms"
    assert T.label_row(t, [-1e-3] * 5, False, False, 4, 0.01) == "no detectable effect"
    assert TESTS["min_effect"] == {"worst_class_brier": 0.01, "augrc_relative": 0.10}


def test_confirm_stats_refuse_m5_or_fix3_files_from_another_ladder(tmp_path, monkeypatch):
    base = {"provenance": {"git_dirty": False}, "results": {"stage": "confirm", "files": {}, "m1_thresholds": {"m5": 0.5},
                                                              "ladder": "configs/p6_ladder_v2.yaml"}}
    bad = {"provenance": {"git_dirty": False}, "results": {**base["results"], "ladder": "configs/p4_ladder_v1.yaml"}}
    docs = {"c.json": base, "m5.json": bad, "f3.json": bad, "dev.json": {"provenance": {"git_dirty": False},
                                                                          "results": {"stage": "dev", "head_to_head_pick": {"pick": "M2"}}}}
    monkeypatch.setattr("lenser.results_io.read_results", lambda p: docs[p.name])
    monkeypatch.setattr(st, "committed_at_tag", lambda p, r: None)
    with pytest.raises(SystemExit, match="--fix3: the confirm run is on"):
        st.main(["--methods", str(tmp_path / "c.json"), "--m5", str(tmp_path / "m5.json"), "--pick", str(tmp_path / "dev.json"),
                 "--fix3", str(tmp_path / "f3.json"), "--out", str(tmp_path / "o.json"), "--repo", str(REPO_ROOT)])
    docs["f3.json"] = base
    with pytest.raises(SystemExit, match="--m5: the confirm run is on"):
        st.main(["--methods", str(tmp_path / "c.json"), "--m5", str(tmp_path / "m5.json"), "--pick", str(tmp_path / "dev.json"),
                 "--fix3", str(tmp_path / "f3.json"), "--out", str(tmp_path / "o.json"), "--repo", str(REPO_ROOT)])
