"""Kaggle GPU job: stage-3 M7 training (scripts/s3_train.py; D-160, D-161, D-162) from the pinned checkout.

Inputs (attached to the kernel, found by content, not by path):
- triplet-bank folders (SPEC.json without "kind") and foreground-bank folders (SPEC.json with kind "foreground"),
  from the bank kernels' outputs or a dataset; part from SPEC split_id (0 train, 1 val). Archives (.tar, .zip) that
  hold such folders are unpacked first.
- the packed galaxies train_v1.npz and val_v1.npz (their SHA-256 is checked against the committed records).
- for --stage student: the teacher run's output (s3train/<teacher-run>/teacher.pt).
- to resume an interrupted run: that run's earlier output (s3train/<run>/checkpoint.pt).

Output: <out>/s3train/<run>/ (results.json, checkpoint.pt, teacher.pt or student.pt). The merged-bank links go to a
scratch folder outside <out>. The script stops itself before Kaggle's session limit (--max-hours) after saving a
checkpoint; the job then exits 0 so the output is kept, and a new session with this output attached resumes.

--train-from-val (timing only): the validation bank stands in for the training bank, so seconds per step can be
measured before the training bank is complete. A results file made this way records it in its arguments.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
import zipfile
from pathlib import Path

CONFIG = "configs/p6_s3_m7_v1.yaml"
PARTS = {0: "train", 1: "val"}


def walk_files(root: Path, name: str | None = None):
    """Every file under root (named `name` if given), following symlinked folders (Path.rglob does not from
    Python 3.13 on, the Kaggle image's version)."""
    for dirpath, _dirs, files in os.walk(root, followlinks=True):
        for f in sorted(files):
            if name is None or f == name:
                yield Path(dirpath) / f


def unpack_archives(roots: list[Path], dest: Path) -> list[Path]:
    """Unpack every .tar / .tar.gz / .zip under roots into dest (each into its own folder); returns the folders."""
    out = []
    for root in roots:
        for a in sorted(walk_files(root)):
            if not a.is_file():
                continue
            name = a.name
            if name.endswith((".tar", ".tar.gz", ".tgz")):
                d = dest / f"{len(out):03d}_{name.split('.')[0]}"
                d.mkdir(parents=True, exist_ok=True)
                with tarfile.open(a) as t:
                    t.extractall(d, filter="data")
            elif name.endswith(".zip"):
                d = dest / f"{len(out):03d}_{name[:-4]}"
                d.mkdir(parents=True, exist_ok=True)
                with zipfile.ZipFile(a) as z:
                    z.extractall(d)
            else:
                continue
            out.append(d)
    return out


def build_data(roots: list[Path], data: Path, train_from_val: bool = False) -> dict:
    """Link every bank folder found under roots into data/{bank,fg}/{train,val}/NNN and the galaxy packs into
    data/sources/. Returns a summary (folders per kind and part)."""
    summary: dict = {}
    n = 0
    for root in roots:
        for spec_path in sorted(walk_files(root, "SPEC.json")):
            spec = json.loads(spec_path.read_text())
            if "split_id" not in spec or "shard_size" not in spec:
                continue
            kind = "fg" if spec.get("kind") == "foreground" else "bank"
            parts = [PARTS[int(spec["split_id"])]]
            if train_from_val:
                if parts == ["train"]:
                    continue                    # timing only: the validation bank stands in for the training bank
                parts.append("train")
            for part in parts:
                link = data / kind / part / f"{n:03d}"
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(spec_path.parent.resolve(), target_is_directory=True)
                summary.setdefault(f"{kind}/{part}", []).append(str(spec_path.parent))
            n += 1
    (data / "sources").mkdir(parents=True, exist_ok=True)
    for name in ("train_v1.npz", "val_v1.npz"):
        hits = sorted({p.resolve() for r in roots for p in walk_files(r, name)})
        if len(hits) != 1:
            raise SystemExit(f"expected exactly one {name} in the inputs, found {[str(h) for h in hits]}")
        (data / "sources" / name).symlink_to(hits[0])
    return summary


def find_one(roots: list[Path], rel: str) -> Path | None:
    hits = sorted({p.resolve() for r in roots for p in walk_files(r, rel.split("/")[-1]) if p.as_posix().endswith(rel)})
    if len(hits) > 1:
        raise SystemExit(f"more than one {rel} in the inputs: {[str(h) for h in hits]}")
    return hits[0] if hits else None


def run_name(stage: str, n_lenses: int | None, seed: int, tag: str) -> str:
    if stage == "time":
        name = "time"
    elif stage == "teacher":
        name = f"teacher_s{seed}"
    else:
        name = f"student_n{n_lenses if n_lenses else 'all'}_s{seed}"
    return f"{name}_{tag}" if tag else name


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", required=True, help="the attached inputs (/kaggle/input)")
    ap.add_argument("--stage", required=True, choices=["time", "teacher", "student"])
    ap.add_argument("--n-lenses", type=int, default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--teacher-run", default="teacher_s0")
    ap.add_argument("--ablation", default=None, choices=["A", "B", "C"], help="D-160 ablation (student stage)")
    ap.add_argument("--tag", default="", help="suffix for the run folder (default: ablation<name>)")
    ap.add_argument("--max-hours", type=float, default=11.0)
    ap.add_argument("--train-from-val", action="store_true", help="timing only")
    ap.add_argument("--scratch", default="/tmp/s3scratch")
    args = ap.parse_args(argv)
    if args.train_from_val and args.stage != "time":
        raise SystemExit("--train-from-val is for the timing stage only")
    t0 = time.time()
    repo, out_root, scratch = Path(args.repo), Path(args.out), Path(args.scratch)
    roots = [Path(args.restore_from)]
    roots += unpack_archives(roots, scratch / "unpacked")
    data = scratch / "data"
    if data.exists():
        shutil.rmtree(data)
    summary = build_data(roots, data, train_from_val=args.train_from_val)
    print("inputs:", json.dumps({k: len(v) for k, v in summary.items()}), flush=True)

    tag = args.tag or (f"ablation{args.ablation}" if args.ablation else "")
    run = run_name(args.stage, args.n_lenses, args.seed, tag)
    out = out_root / "s3train" / run
    out.mkdir(parents=True, exist_ok=True)
    prev = find_one(roots, f"s3train/{run}/checkpoint.pt")
    if prev is not None and not (out / "checkpoint.pt").exists():
        shutil.copy2(prev, out / "checkpoint.pt")
        print(f"resuming from {prev}", flush=True)
    cmd = [sys.executable, str(repo / "scripts/s3_train.py"), "--config", CONFIG, "--stage", args.stage,
           "--data", str(data), "--out", str(out), "--work", str(scratch / "work" / run), "--seed", str(args.seed),
           "--max-seconds", str(args.max_hours * 3600 - (time.time() - t0))]
    if args.n_lenses:
        cmd += ["--n-lenses", str(args.n_lenses)]
    if args.ablation:
        cmd += ["--ablation", args.ablation]
    if args.stage == "student" and args.ablation != "B":        # ablation B trains without the teacher
        tp = find_one(roots, f"s3train/{args.teacher_run}/teacher.pt")
        if tp is None:
            raise SystemExit(f"no s3train/{args.teacher_run}/teacher.pt in the inputs")
        cmd += ["--teacher", str(tp)]
    rc = subprocess.run(cmd, cwd=repo).returncode
    print(f"m7 job: run={run} rc={rc} in {(time.time() - t0) / 3600:.2f} h", flush=True)
    if rc == 3:
        print("time limit reached with a checkpoint saved: attach this output to a new session to resume", flush=True)
        return 0
    return rc


if __name__ == "__main__":
    sys.exit(main())
