"""Kaggle CPU jobs for the sealed-ladder information runs (D-087): one launcher per Kaggle config, same pins,
tag guard, and a job body that restores finished blocks from an attached dataset."""

import json
import re
import sys

from conftest import REPO_ROOT, load_module

KAGGLE_PARTS = ("a1", "a2", "b", "d")


def _launchers():
    return {x: (REPO_ROOT / f"kaggle/jobs/p4_info_sealed_v1_{x}/launch.py").read_text() for x in KAGGLE_PARTS}


def test_each_launcher_runs_its_own_config_with_shared_pins_and_tag_guard():
    pins, commits = set(), set()
    for x, text in _launchers().items():
        cfg = re.search(r'^CONFIG = "(.*)"$', text, flags=re.M).group(1)
        assert cfg == f"configs/p4_info_sealed_v1_{x}.yaml" and (REPO_ROOT / cfg).exists()
        pins.add(re.search(r"^PIP_PINS: list\[str\] = (.*)$", text, flags=re.M).group(1))
        commits.add(re.search(r'^PINNED_COMMIT = "(.*)"$', text, flags=re.M).group(1))
        assert 'EXTRAS = "[sim,halo]"' in text
        assert '"merge-base", "--is-ancestor", "prereg-v1", "HEAD"' in text
        meta = json.loads((REPO_ROOT / f"kaggle/jobs/p4_info_sealed_v1_{x}/kernel-metadata.json").read_text())
        assert meta["enable_gpu"] is False and meta["is_private"] is True
        assert meta["id"].endswith(f"lenser-p4-info-sealed-v1-{x}") and meta["code_file"] == "launch.py"
    assert len(pins) == 1 and len(commits) == 1


def test_every_info_config_is_run_somewhere():
    """Kaggle runs a1, a2, b, d; c and e need the local COSMOS cache and run on the Mac (D-087)."""
    configs = {p.stem.removeprefix("p4_info_sealed_v1_") for p in (REPO_ROOT / "configs").glob("p4_info_sealed_v1_*.yaml")}
    assert configs == set(KAGGLE_PARTS) | {"c", "e"}


def test_job_restores_chunks_and_calls_the_script(monkeypatch, tmp_path):
    job = load_module("kaggle/jobs/p4_info_sealed/job.py", "p4_info_sealed_job")
    prev = tmp_path / "in/old-session/info_sealed_v1_b.json.chunks"
    prev.mkdir(parents=True)
    (prev / "block_000000.json").write_text("{}")
    (prev / "notes.txt").write_text("x")
    calls = []

    class Done:
        returncode = 0

    monkeypatch.setattr(job.subprocess, "run", lambda cmd, cwd=None: calls.append(cmd) or Done())
    rc = job.main(["--repo", str(REPO_ROOT), "--out", str(tmp_path / "out"), "--restore-from", str(tmp_path / "in"),
                   "--config", "configs/p4_info_sealed_v1_b.yaml"])
    assert rc == 0
    chunks = tmp_path / "out/info_sealed_v1_b.json.chunks"
    assert [p.name for p in chunks.iterdir()] == ["block_000000.json"]
    cmd = calls[0]
    assert cmd[0] == sys.executable and cmd[1].endswith("scripts/p3_information.py")
    assert cmd[2].endswith("configs/p4_info_sealed_v1_b.yaml") and cmd[3].endswith("info_sealed_v1_b.json")
    assert cmd[4:] == ["--checkpoint-dir", str(chunks)]


def test_launchers_pin_the_exact_prereg_commit():
    """QA 2026-11-21 L-5: every post-tag launcher checks that prereg-v1 points at the registered commit."""
    import subprocess

    tag = subprocess.run(["git", "-C", str(REPO_ROOT), "rev-parse", "-q", "--verify", "refs/tags/prereg-v1^{commit}"],
                         capture_output=True, text=True).stdout.strip()
    dirs = sorted((REPO_ROOT / "kaggle/jobs").glob("p4_info_sealed_v1_*")) + sorted((REPO_ROOT / "kaggle/jobs").glob("p4_final_v1_*"))
    assert len(dirs) == 9
    for d in dirs:
        text = (d / "launch.py").read_text()
        exp = re.search(r'^EXPECTED_PREREG = "([0-9a-f]{40})"', text, flags=re.M).group(1)
        assert 'rev-parse", "refs/tags/prereg-v1^{commit}"' in text and "tagged != EXPECTED_PREREG" in text, d.name
        if tag:                    # a shallow CI checkout has no tags
            assert exp == tag, d.name
