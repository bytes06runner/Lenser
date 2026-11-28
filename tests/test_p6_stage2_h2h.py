"""D-146: the head-to-head pick and test, hypothesis H-M5c (M5 vs the stage-1 fix-3 ensemble), the fix-3 mode of the
methods script, and the stage-2 model freeze (scripts/p6_freeze_v2.py)."""

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module
from lenser.hashing import file_sha256

st = load_module("scripts/p6_stage2_stats.py", "p6_stage2_stats_h2h")
CFG = yaml.safe_load((REPO_ROOT / "configs/p6_stage2_v1.yaml").read_text())
TESTS = yaml.safe_load((REPO_ROOT / "configs/p6_stage2_tests_v1.yaml").read_text())
RUNGS = ["R0", "F7_euclid_vis", "R4a"]
N = 60
Y = np.repeat(np.arange(3), N // 3)
BAD = np.eye(3)[np.full(N, 2)] * 0.97 + 0.01            # always class 2, confidently
GOOD = np.eye(3)[Y] * 0.97 + 0.01


def _set(prefix, arrays, rank=False):
    out = {}
    for s in range(5):
        m = {"labels": Y, "lens": np.arange(N)}
        for r in RUNGS:
            for k, v in arrays.items():
                m[f"{r}__{k}"] = GOOD if r == "R0" else v
            if rank:
                m[f"{r}__rank"] = np.where(Y == 2, 0.1, 0.9)
        m["R4a__galaxy"] = np.arange(N) // 2                     # R4a is resampled by source galaxy
        out[f"{prefix}__s{s}"] = m
    return out


def _stage1():
    out = {}
    for u in ("resnet18_pt", "resnet18_scratch", "vit_tiny"):
        out.update(_set(u, {"p0": BAD, "p2": BAD, "p4": GOOD}, rank=True))
    return out


def _cfg():
    return {**CFG, "statistics": {**CFG["statistics"], "bootstrap_resamples": 1999}}


def test_config_matches_the_plan():
    assert TESTS["head_to_head"]["candidates"] == {"M2": "p2", "M4": "p4"}
    assert TESTS["head_to_head"]["alpha"] == pytest.approx(0.05 / 3)
    assert TESTS["h_m5c"]["rungs"] == ["F7_euclid_vis", "R4a"]
    assert set(TESTS["h_m5c"]["rungs"]) <= set(CFG["families"]["shifted_rungs"])


def test_pick_is_the_lower_mean_and_ties_go_to_m4():
    s1 = _stage1()
    p = st.head_to_head_pick(s1, ["F7_euclid_vis", "R4a"], Y, TESTS)
    assert p["pick"] == "M4" and p["mean_worst_class_brier"]["M4"] < p["mean_worst_class_brier"]["M2"]
    for m in s1.values():
        for r in RUNGS:
            m[f"{r}__p4"] = BAD
    assert st.head_to_head_pick(s1, ["F7_euclid_vis", "R4a"], Y, TESTS)["pick"] == "M4"        # tie
    for m in s1.values():
        m["R4a__p2"] = GOOD
    assert st.head_to_head_pick(s1, ["F7_euclid_vis", "R4a"], Y, TESTS)["pick"] == "M2"


def test_development_run_records_the_pick():
    out = st.run(_stage1(), _cfg(), None, {u: 0.5 for u in ("resnet18_pt", "resnet18_scratch", "vit_tiny")},
                 log=lambda *_: None, tests=TESTS)
    assert out["head_to_head_pick"]["pick"] == "M4" and "H2H" not in out["families"]


def test_head_to_head_and_h_m5c():
    th = {u: 0.5 for u in ("resnet18_pt", "resnet18_scratch", "vit_tiny", "m5")}
    m5 = _set("m5", {"p0": GOOD}, rank=True)
    fix3_bad = _set("fix3", {"p0": BAD})
    out = st.run(_stage1(), _cfg(), m5, th, log=lambda *_: None, tests=TESTS, pick="M2", fix3=fix3_bad)
    assert set(out["labels"]["H2H/resnet18_pt"].values()) == {"fixes"}            # M5 beats the (bad) M2
    assert out["head_to_head"] == {"against": "M2", "m5_better": 2, "m5_worse": 0, "n_rungs": 2}
    assert out["h_m5c"]["supported"] and "H-M5c/resnet18_pt" not in out["family_verdicts"]
    assert "H2H/resnet18_pt" not in out["r0_noninferiority"]
    out2 = st.run(_stage1(), _cfg(), m5, th, log=lambda *_: None, tests=TESTS, pick="M4", fix3=_set("fix3", {"p0": GOOD}))
    assert set(out2["labels"]["H2H/resnet18_pt"].values()) == {"no detectable effect"}
    assert not out2["h_m5c"]["supported"]


def test_label_order_mismatch_is_refused():
    th = {u: 0.5 for u in ("resnet18_pt", "resnet18_scratch", "vit_tiny", "m5")}
    fix3 = _set("fix3", {"p0": BAD})
    fix3["fix3__s0"]["labels"] = Y[::-1]
    with pytest.raises(SystemExit, match="labels differ"):
        st.run(_stage1(), _cfg(), _set("m5", {"p0": GOOD}, rank=True), th, log=lambda *_: None, tests=TESTS,
               pick="M4", fix3=fix3)


def test_confirm_stats_need_pick_and_fix3(tmp_path, monkeypatch):
    docs = {"c.json": {"provenance": {"git_dirty": False}, "results": {"stage": "confirm", "files": {}, "m1_thresholds": {},
                                                                       "ladder": "configs/p6_ladder_v2.yaml"}},
            "m5.json": {"provenance": {"git_dirty": False}, "results": {"stage": "confirm", "files": {}, "m1_thresholds": {"m5": 0.5}}},
            "dev.json": {"provenance": {"git_dirty": False}, "results": {"stage": "confirm"}}}
    monkeypatch.setattr("lenser.results_io.read_results", lambda p: docs[p.name])
    with pytest.raises(SystemExit, match="needs --pick"):
        st.main(["--methods", str(tmp_path / "c.json"), "--m5", str(tmp_path / "m5.json"), "--out", str(tmp_path / "o.json"), "--repo", str(REPO_ROOT)])
    with pytest.raises(SystemExit, match="DEVELOPMENT"):
        st.main(["--methods", str(tmp_path / "c.json"), "--m5", str(tmp_path / "m5.json"), "--pick", str(tmp_path / "dev.json"),
                 "--fix3", str(tmp_path / "m5.json"), "--out", str(tmp_path / "o.json"), "--repo", str(REPO_ROOT)])
    with pytest.raises(SystemExit, match="go with --m5"):
        st.main(["--methods", str(tmp_path / "c.json"), "--fix3", str(tmp_path / "m5.json"), "--out", str(tmp_path / "o.json"), "--repo", str(REPO_ROOT)])


def test_methods_fix3_mode_only_at_confirm(tmp_path):
    mt = load_module("scripts/p6_stage2_methods.py", "p6_stage2_methods_h2h")
    with pytest.raises(SystemExit, match="dev stage runs on configs/p4_ladder_v1.yaml"):     # D-151
        mt.main(["--ladder", "configs/p6_ladder_v2.yaml", "--out", str(tmp_path / "x.json"), "--models", "fix3",
                 "--repo", str(REPO_ROOT)])
    with pytest.raises(SystemExit, match="confirm stage"):
        mt.main(["--ladder", "configs/p4_ladder_v1.yaml", "--out", str(tmp_path / "x.json"), "--models", "fix3",
                 "--repo", str(REPO_ROOT)])
    with pytest.raises(SystemExit, match="confirm stage runs on configs/p6_ladder_v2.yaml"):
        mt.main(["--ladder", "configs/p4_ladder_v1.yaml", "--stage", "confirm", "--out", str(tmp_path / "x.json"),
                 "--repo", str(REPO_ROOT)])
    text = (REPO_ROOT / "scripts/p6_stage2_methods.py").read_text()
    body = text.split("def run_fix3", 1)[1].split("\ndef ", 1)[0]
    assert "open_sealed_set_stage2(" in body and "stage2_model_path(" in body and "frozen_model_path" not in body


# ------------------------------------------------------------------ freeze

fz = load_module("scripts/p6_freeze_v2.py", "p6_freeze_v2")


def _job(tmp, name, seeds, dirty=False, cfg=None):
    cfg = cfg or yaml.safe_load((REPO_ROOT / fz.JOBS[name]).read_text())
    d = tmp / "models" / "p6_stage2" / name
    (d / "models").mkdir(parents=True)
    chunks = []
    for s in seeds:
        p = d / "models" / f"resnet18_pt__s{s}.pt"
        p.write_bytes(f"{name}{s}".encode())
        chunks.append({"model": "resnet18_pt", "seed": s, "files": {"model": {"path": f"models/{p.name}", "sha256": file_sha256(p)}}})
    return {"provenance": {"git_dirty": dirty, "config": cfg, "git_commit": "c" * 40}, "results": {"chunks": chunks}}, d


def _all_jobs(tmp, monkeypatch, k2_seeds=(0, 1, 2), skip=()):
    (tmp / "configs").mkdir(parents=True, exist_ok=True)
    for f in fz.JOBS.values():
        (tmp / f).write_text((REPO_ROOT / f).read_text())
    docs, runs = {}, []
    for name in fz.JOBS:
        if name in skip:
            continue
        seeds = {"p6_m5_v1": range(5), "p6_k2_v1": k2_seeds}.get(name, [0])
        doc, d = _job(tmp, name, seeds)
        docs[f"{name}.json"] = doc
        runs.append((tmp / f"{name}.json", d))
    monkeypatch.setattr(fz, "read_results", lambda p: docs[p.name])
    monkeypatch.setattr(fz, "config_at_tag", lambda rel, repo: yaml.safe_load((REPO_ROOT / rel).read_text()))
    fix = {f"models/p6_fix3/models/resnet18_pt__s{s}.pt": "a" * 64 for s in range(5)}
    fix["models/p6_fix4/models/dann_resnet18_pt__s0.pt"] = "b" * 64
    return runs, fix, docs


def test_freeze_v2_lists_every_run_and_the_fix3_comparator(tmp_path, monkeypatch):
    runs, fix, _ = _all_jobs(tmp_path, monkeypatch)
    m = fz.manifest(runs, tmp_path, fix, descends=lambda c: True)
    assert len(m["models"]) == 5 + 5 + 3 + 5 and not m["gpu_cut_rule_applied"]
    assert sum("/p6_fix3/" in k for k in m["models"]) == 5 and not any("/p6_fix4/" in k for k in m["models"])
    assert sum("/p6_k1_" in k for k in m["models"]) == 5 and sum("/p6_k2_v1/" in k for k in m["models"]) == 3
    with pytest.raises(SystemExit, match="does not descend"):
        fz.manifest(runs, tmp_path, fix, descends=lambda c: False)


def test_freeze_v2_refuses_missing_runs_unless_the_cut_rule_allows(tmp_path, monkeypatch):
    runs, fix, _ = _all_jobs(tmp_path, monkeypatch, k2_seeds=(0,), skip=("p6_k1_F1_v1", "p6_k1_F2_v1"))
    with pytest.raises(SystemExit):
        fz.manifest(runs, tmp_path, fix, descends=lambda c: True)
    m = fz.manifest(runs, tmp_path, fix, descends=lambda c: True, cut=CFG["gpu_cut_rule"])
    assert m["gpu_cut_rule_applied"] and m["gpu_cut_level"] == "k1+k2" and len(m["models"]) == 5 + 3 + 1 + 5
    with pytest.raises(SystemExit, match="differ from the config"):               # K1-only cut keeps 3 K2 seeds
        fz.manifest(runs, tmp_path, fix, descends=lambda c: True, cut={**CFG["gpu_cut_rule"], "k2": False})


def test_freeze_v2_reads_the_config_at_the_tag(tmp_path, monkeypatch):
    runs, fix, docs = _all_jobs(tmp_path, monkeypatch)
    changed = lambda rel: {**yaml.safe_load((REPO_ROOT / rel).read_text()), "seeds": [9]}   # noqa: E731
    with pytest.raises(SystemExit, match="not the registered"):
        fz.manifest(runs, tmp_path, fix, descends=lambda c: True, registered=changed)
    src = (REPO_ROOT / "scripts/p6_freeze_v2.py").read_text()
    assert "refs/tags/{PREREG_V2_TAG}:{rel}" in src


def test_freeze_v2_refuses_dirty_or_changed_weights(tmp_path, monkeypatch):
    runs, fix, docs = _all_jobs(tmp_path, monkeypatch)
    (runs[0][1] / "models" / "resnet18_pt__s1.pt").write_bytes(b"retrained")
    with pytest.raises(SystemExit, match="differs"):
        fz.manifest(runs, tmp_path, fix, descends=lambda c: True)
    runs, fix, docs = _all_jobs(tmp_path / "b", monkeypatch)
    docs["p6_k2_v1.json"]["provenance"]["git_dirty"] = True
    with pytest.raises(SystemExit, match="dirty"):
        fz.manifest(runs, tmp_path / "b", fix, descends=lambda c: True)
