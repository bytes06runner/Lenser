"""Stage-3 Kaggle job launchers (D-162): one pinned commit, the stage-2 CPU package pins, every bank shard once."""

import ast
import json
from pathlib import Path

import pytest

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


def _job():
    import importlib.util

    spec = importlib.util.spec_from_file_location("m7_job", ROOT / "kaggle/jobs/p6_s3_m7/job.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _bank_dir(d: Path, split_id: int, kind: str | None = None):
    d.mkdir(parents=True)
    spec = {"split_id": split_id, "shard_size": 50, "n_lenses": 100}
    if kind:
        spec["kind"] = kind
    (d / "SPEC.json").write_text(json.dumps(spec))


def test_m7_job_finds_banks_sources_teacher_and_checkpoint_by_content(tmp_path):
    import tarfile

    job = _job()
    inp = tmp_path / "input"
    _bank_dir(inp / "lenser-p6-s3-bank-v2-t0" / "s3bank" / "train_v2", 0)
    _bank_dir(inp / "lenser-p6-s3-bank-v2-val" / "s3bank" / "val_v2", 1)
    staged = tmp_path / "staged" / "val_v2_fg"
    _bank_dir(staged, 1, "foreground")
    (inp / "lenser-s3-inputs").mkdir()
    with tarfile.open(inp / "lenser-s3-inputs" / "val_v2_fg.tar", "w") as t:
        t.add(staged, arcname="val_v2_fg")
    for n in ("train_v1.npz", "val_v1.npz"):
        (inp / "lenser-s3-inputs" / n).write_bytes(b"x")
    (inp / "lenser-src").mkdir()
    (inp / "lenser-src" / "lenser.bundle").write_bytes(b"x")
    roots = [inp] + job.unpack_archives([inp], tmp_path / "scratch")
    data = tmp_path / "data"
    s = job.build_data(roots, data)
    assert {k: len(v) for k, v in s.items()} == {"bank/train": 1, "bank/val": 1, "fg/val": 1}
    assert (data / "fg" / "val").exists() and (data / "sources" / "val_v1.npz").exists()
    s2 = job.build_data(roots, tmp_path / "data2", train_from_val=True)
    assert {k: len(v) for k, v in s2.items()} == {"bank/train": 1, "bank/val": 1, "fg/val": 1, "fg/train": 1}
    assert all("val" in f for f in s2["bank/train"] + s2["fg/train"])     # real training folders are left out
    assert job.run_name("student", 15000, 2, "") == "student_n15000_s2"
    assert job.run_name("teacher", None, 0, "") == "teacher_s0"
    assert job.find_one(roots, "s3train/teacher_s0/teacher.pt") is None
    t = inp / "prev" / "s3train" / "teacher_s0"
    t.mkdir(parents=True)
    (t / "teacher.pt").write_bytes(b"x")
    assert job.find_one(roots, "s3train/teacher_s0/teacher.pt") == (t / "teacher.pt").resolve()


def test_m7_launchers_use_the_bank_pins_and_a_gpu():
    ref = _consts(ROOT / "kaggle/jobs/p6_s3_bank_v2_t0/launch.py")
    for j in sorted(p.name for p in (ROOT / "kaggle/jobs").glob("p6_s3_m7_*")):
        c = _consts(ROOT / "kaggle/jobs" / j / "launch.py")
        assert c["JOB"] == "kaggle/jobs/p6_s3_m7/job.py"
        assert c["PIP_PINS"] == ref["PIP_PINS"] and c["EXTRAS"] == ref["EXTRAS"]
        assert c["EXPECTED_PREREG"] == ref["EXPECTED_PREREG"]
        meta = json.loads((ROOT / "kaggle/jobs" / j / "kernel-metadata.json").read_text())
        assert meta["id"] == "srijeetbanerjee/lenser-" + j.replace("_", "-") and meta["enable_gpu"] is True
        assert meta["enable_internet"] is True      # ImageNet weights for the pretrained ResNet-18


def test_bank_folders_found_through_symlinked_folders(tmp_path):
    """The job links input folders in as symlinks; finding them must not rely on Path.rglob following symlinks
    (it does not from Python 3.13 on, the Kaggle image's version)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("s3_train_script", ROOT / "scripts" / "s3_train.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    real = tmp_path / "input" / "x" / "train_v2"
    _bank_dir(real, 0)
    link = tmp_path / "data" / "bank" / "train" / "000"
    link.parent.mkdir(parents=True)
    link.symlink_to(real, target_is_directory=True)
    assert mod.bank_folders(tmp_path / "data", "bank", "train") == [link]
    job = _job()
    assert list(job.walk_files(tmp_path / "data", "SPEC.json")) == [link / "SPEC.json"]


def test_m7_job_pair_mode_builds_two_runs_on_two_gpus(tmp_path, monkeypatch):
    """D-162 'Two runs per session': --also overrides only the keys it names, refuses a no-op or unknown key, and
    the two commands differ only in their run settings and share the bank cache."""
    import types

    job = _job()
    base = {"seed": 0, "n_lenses": 30000, "ablation": None, "tag": ""}
    assert job.parse_also("seed=1", base) == dict(base, seed=1)
    assert job.parse_also("ablation=C", base) == dict(base, ablation="C")
    assert job.parse_also("n_lenses=15000,seed=2", base) == dict(base, n_lenses=15000, seed=2)
    for bad in ("seed=0", "lr=1", "ablation=D", "seed="):
        with pytest.raises(SystemExit):
            job.parse_also(bad, base)
    roots = [tmp_path / "in"]
    t = roots[0] / "k" / "s3train" / "teacher_s0"
    t.mkdir(parents=True)
    (t / "teacher.pt").write_bytes(b"x")
    args = types.SimpleNamespace(stage="student", teacher_run="teacher_s0", resume_steps=None, require_resume=False,
                                 config=job.CONFIG)
    cache = tmp_path / "cache"
    runs = [base, job.parse_also("ablation=B", base)]
    cmds = [job.run_command(args, r, roots, tmp_path, tmp_path / "out", tmp_path / "s", tmp_path / "d", 100.0, cache)
            for r in runs]
    (n0, c0), (n1, c1) = cmds
    assert (n0, n1) == ("student_n30000_s0", "student_n30000_s0_ablationB")
    assert c0[c0.index("--bank-cache") + 1] == c1[c1.index("--bank-cache") + 1] == str(cache)
    assert "--teacher" in c0 and "--teacher" not in c1 and c1[c1.index("--ablation") + 1] == "B"
    isolated = job.parse_also("ablation=teacher_off", base)
    _, c_off = job.run_command(args, isolated, roots, tmp_path, tmp_path / "out", tmp_path / "s",
                               tmp_path / "d", 100.0, cache)
    assert "--teacher" not in c_off and c_off[c_off.index("--ablation") + 1] == "teacher_off"
    monkeypatch.setattr(job, "count_gpus", lambda: 1)
    with pytest.raises(SystemExit, match="two GPUs"):
        job.main(["--out", str(tmp_path / "o"), "--restore-from", str(roots[0]), "--stage", "student",
                  "--n-lenses", "30000", "--also", "seed=1"])

