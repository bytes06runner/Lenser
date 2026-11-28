"""scripts/p6_stage2_methods.py (D-138): ensemble scoring and the stage-2 Kaggle CPU launchers."""

import json
from pathlib import Path
import re

import numpy as np
import pytest

from conftest import REPO_ROOT, load_module

sm = load_module("scripts/p6_stage2_methods.py", "p6_stage2_methods_t")


def test_ensemble_scores_known_answers():
    y = np.array([0, 1, 2, 0])
    sure = np.eye(3)[[0, 1, 2, 1]] * 0.97 + 0.01                  # last image confidently wrong (rows sum to 1)
    ranks = [np.array([0.1, 0.2, 0.3, 0.95])] * 2                 # and the unfamiliarity score flags it
    r = sm.ensemble_scores([sure, sure], ranks, y, thr_rank=0.8)
    assert r["accuracy"] == 0.75 and r["confident_error_rate"] == 1.0
    assert r["m1_at_threshold"] == {"coverage": 0.75, "selective_risk": 0.0}
    assert r["augrc_m1"] < r["augrc_msp"] + 1e-12
    assert r["worst_class_brier"] == pytest.approx(max(r["class_brier"].values()))
    u = np.full((4, 3), 1 / 3)
    assert sm.ensemble_scores([u, u], ranks, y, 0.8)["nll_exact"] == pytest.approx(np.log(3))


def test_ensemble_scores_when_every_image_is_refused_can_be_written():
    """D-149: a rung that lies wholly outside the reference (every rank 1.0) answers nothing; the summary must still
    be valid JSON (the development run of 2026-11-28 failed at the write for this reason)."""
    y = np.array([0, 1, 2, 0])
    p = np.eye(3)[[0, 1, 2, 1]] * 0.97 + 0.01
    r = sm.ensemble_scores([p, p], [np.ones(4)] * 2, y, thr_rank=0.8)
    assert r["m1_at_threshold"] == {"coverage": 0.0, "selective_risk": None}
    json.dumps(r, allow_nan=False)


CPU_JOBS = ["p6_stage2_render_k1", "p6_stage2_render_k2", "p6_ladder_v2_gen_a", "p6_ladder_v2_gen_b",
            "p6_ladder_v2_gen_c", "p6_ladder_v2_gen_d", "p6_ladder_v2_gen_e"]


@pytest.mark.parametrize("name", CPU_JOBS)
def test_stage2_cpu_launchers(name):
    text = (REPO_ROOT / "kaggle/jobs" / name / "launch.py").read_text()
    job = re.search(r'^JOB = "(.*)"$', text, flags=re.M).group(1)
    assert (REPO_ROOT / job).exists() and "PINNED_COMMIT does not descend from prereg-v1" in text
    meta = json.loads((REPO_ROOT / "kaggle/jobs" / name / "kernel-metadata.json").read_text())
    assert meta["is_private"] and not meta["enable_gpu"] and meta["id"] == "srijeetbanerjee/lenser-" + name.replace("_", "-")


def test_ladder_v2_sessions_cover_every_rung_once():
    import yaml

    rungs = set(yaml.safe_load((REPO_ROOT / "configs/p6_ladder_v2.yaml").read_text())["rungs"])
    got = []
    for name in ("p6_ladder_v2_gen_a", "p6_ladder_v2_gen_b"):   # gen_c-e re-run gen_b's unfinished rungs (D-145)
        text = (REPO_ROOT / "kaggle/jobs" / name / "launch.py").read_text()
        got += re.search(r'"--rungs", "([^"]+)"', text).group(1).split(",")
    assert sorted(got) == sorted(rungs)


def test_render_sessions_cover_the_slow_sets():
    import yaml

    sd = load_module("scripts/p6_stage2_data.py", "p6_stage2_data_t2")
    specs = sd.set_specs(yaml.safe_load((REPO_ROOT / "configs/p6_stage2_v1.yaml").read_text()))
    got = []
    for name in ("p6_stage2_render_k1", "p6_stage2_render_k2"):
        text = (REPO_ROOT / "kaggle/jobs" / name / "launch.py").read_text()
        got += re.search(r'"--sets", "([^"]+)"', text).group(1).split(",")
    assert set(got) <= set(specs) and {"k2_train", "k1_R4a_train", "k1_F4_train"} <= set(got)


def test_cosmos_link_checks_every_file(tmp_path):
    job = load_module("kaggle/jobs/p6_stage2_render/job.py", "p6_stage2_render_job_t")
    repo, inputs = tmp_path / "repo", tmp_path / "in" / "COSMOS_23.5_training_sample"
    (repo / "data/manifests").mkdir(parents=True)
    inputs.mkdir(parents=True)
    import hashlib

    files = {"real_galaxy_catalog_23.5.fits": b"cat", "x.fits": b"x"}
    lines = []
    for n, b in files.items():
        (inputs / n).write_bytes(b)
        lines.append(f"{hashlib.sha256(b).hexdigest()}  {len(b)}  {n}")
    (repo / "data/manifests/cosmos_23.5.sha256").write_text("\n".join(lines) + "\n")
    assert job.link_cosmos(repo, tmp_path / "in")
    assert (repo / job.COSMOS_REL / "x.fits").read_bytes() == b"x"
    assert not job.link_cosmos(repo, tmp_path / "nothing")
    (inputs / "x.fits").write_bytes(b"changed")
    import pytest as _pt

    with _pt.raises(SystemExit, match="differs"):
        job.link_cosmos(tmp_path / "repo", tmp_path / "in")


def test_k1_render_attaches_cosmos():
    meta = json.loads((REPO_ROOT / "kaggle/jobs/p6_stage2_render_k1/kernel-metadata.json").read_text())
    assert "srijeetbanerjee/lenser-cosmos-23-5" in meta["dataset_sources"]


def test_final_split_reads_stage2_records_and_refuses_a_mismatch(tmp_path):
    """The M5 branch reads the stage-2 record (key `sets`, renamed splits) and refuses images that differ."""
    import shutil

    import yaml

    cfg = yaml.safe_load((REPO_ROOT / "configs/p6_m5_v1.yaml").read_text())
    cfg["sim"]["splits"]["val"]["n_per_class"] = 2                         # a different split than recorded
    (tmp_path / "configs").mkdir()
    (tmp_path / "configs/m5_small.yaml").write_text(yaml.safe_dump(cfg))
    (tmp_path / "results/p6").mkdir(parents=True)
    shutil.copy(REPO_ROOT / cfg["sim"]["expected_hashes"], tmp_path / cfg["sim"]["expected_hashes"])
    with pytest.raises(SystemExit, match="differs from the recorded"):
        sm.final_split(tmp_path, "val", log=lambda *_: None, config=Path("configs/m5_small.yaml"))
