"""Stage-3 Kaggle job launchers (D-162): one pinned commit, the stage-2 CPU package pins, every bank shard once."""

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK = [f"p6_s3_bank_v2_t{k}" for k in range(4)] + ["p6_s3_bank_v2_val"]


def _consts(path: Path) -> dict:
    out = {}
    for node in ast.parse(path.read_text()).body:
        target = node.targets[0] if isinstance(node, ast.Assign) else getattr(node, "target", None)
        if isinstance(target, ast.Name) and getattr(node, "value", None) is not None:
            try:
                out[target.id] = ast.literal_eval(node.value)
            except ValueError:
                pass
    return out


def test_bank_launchers_share_commit_and_pins_and_cover_every_shard_once():
    ref = _consts(ROOT / "kaggle/jobs/p6_stage2_render_k1/launch.py")
    consts = [_consts(ROOT / "kaggle/jobs" / j / "launch.py") for j in BANK]
    assert len({c["PINNED_COMMIT"] for c in consts}) == 1
    for c in consts:
        assert c["JOB"] == "kaggle/jobs/p6_s3_bank_v2/job.py"
        assert c["PIP_PINS"] == ref["PIP_PINS"] and c["EXTRAS"] == ref["EXTRAS"]
        assert c["EXPECTED_PREREG"] == ref["EXPECTED_PREREG"]
    parts = [c["JOB_ARGS"] for c in consts]
    train = sorted(a[a.index("--only") + 1] for a in parts if a[1] == "train")
    assert train == [f"{k}/4" for k in range(4)]
    assert ["--part", "val"] in parts
    for j in BANK:
        meta = json.loads((ROOT / "kaggle/jobs" / j / "kernel-metadata.json").read_text())
        assert meta["id"] == "srijeetbanerjee/lenser-" + j.replace("_", "-") and meta["enable_gpu"] is False
        assert meta["code_file"] == "launch.py" and meta["is_private"] is True


FG = [f"p6_s3_fg_v2_t{k}" for k in range(2)]


def test_foreground_launchers_cover_every_shard_once():
    ref = _consts(ROOT / "kaggle/jobs/p6_stage2_render_k1/launch.py")
    consts = [_consts(ROOT / "kaggle/jobs" / j / "launch.py") for j in FG]
    assert len({c["PINNED_COMMIT"] for c in consts}) == 1
    for c in consts:
        assert c["JOB"] == "kaggle/jobs/p6_s3_bank_v2/job.py" and c["PIP_PINS"] == ref["PIP_PINS"]
        a = c["JOB_ARGS"]
        assert a[a.index("--kind") + 1] == "foreground" and a[a.index("--part") + 1] == "train"
    assert sorted(c["JOB_ARGS"][c["JOB_ARGS"].index("--only") + 1] for c in consts) == ["0/2", "1/2"]
    for j in FG:
        meta = __import__("json").loads((ROOT / "kaggle/jobs" / j / "kernel-metadata.json").read_text())
        assert meta["id"] == "srijeetbanerjee/lenser-" + j.replace("_", "-") and meta["enable_gpu"] is False
