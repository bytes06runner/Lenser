"""P6 GPU launchers (D-120): each runs an existing job from a pinned commit that descends from prereg-v1 and holds
that job and its config, with the package pins of the final training."""

import json
import re
import subprocess

import pytest
import yaml

from conftest import REPO_ROOT

LAUNCHERS = {"p6_fix3_aug_v1_s1": "configs/p6_fix3_aug_v1.yaml", "p6_fix4_dann_v1_s1": "configs/p6_fix4_dann_v1.yaml"}
FINAL = (REPO_ROOT / "kaggle/jobs/p4_final_v1_s2_resnet18_pt/launch.py").read_text()


def _const(text, name):
    return re.search(rf'^{name}(?:: [^=]+)? = (.*)$', text, flags=re.M).group(1)


@pytest.mark.parametrize("name", sorted(LAUNCHERS))
def test_launcher_guards_and_pins(name):
    text = (REPO_ROOT / "kaggle/jobs" / name / "launch.py").read_text()
    job = _const(text, "JOB").strip('"')
    assert (REPO_ROOT / job).exists()
    assert "PINNED_COMMIT does not descend from prereg-v1" in text
    for c in ("PIP_PINS", "EXPECTED_PREREG", "EXTRAS"):
        assert _const(text, c) .split("#")[0].strip() == _const(FINAL, c).split("#")[0].strip(), c
    meta = json.loads((REPO_ROOT / "kaggle/jobs" / name / "kernel-metadata.json").read_text())
    assert meta["is_private"] and meta["enable_gpu"] and "srijeetbanerjee/lenser-src" in meta["dataset_sources"]
    assert meta["id"] == "srijeetbanerjee/lenser-" + name.replace("_", "-")
    commit = _const(text, "PINNED_COMMIT").strip('"')
    if set(commit) == {"0"}:
        return                                                       # not pinned yet: the launcher refuses to run
    git = lambda *a: subprocess.run(["git", "-C", str(REPO_ROOT), *a], capture_output=True, text=True)
    assert git("merge-base", "--is-ancestor", "prereg-v1", commit).returncode == 0
    needed = [job, LAUNCHERS[name]]
    cfg = yaml.safe_load((REPO_ROOT / LAUNCHERS[name]).read_text())
    if "target" in cfg:                                   # fix 4 reads these files from the pinned checkout
        needed += [cfg["target"]["render_record"], cfg["target"]["expected_hashes"]]
    for path in needed:
        assert git("cat-file", "-e", f"{commit}:{path}").returncode == 0, path


def test_dann_launcher_attaches_the_target():
    meta = json.loads((REPO_ROOT / "kaggle/jobs/p6_fix4_dann_v1_s1/kernel-metadata.json").read_text())
    assert "srijeetbanerjee/lenser-p6-dann-target" in meta["dataset_sources"]
    assert '"--target-root"' in (REPO_ROOT / "kaggle/jobs/p6_fix4_dann_v1_s1/launch.py").read_text()
