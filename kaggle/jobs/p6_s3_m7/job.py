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

--also KEY=VALUE[,KEY=VALUE] (D-162 "Two runs per session"): a second run in the same session on the second GPU, with
the first run's settings except the keys given (seed, n_lenses, ablation, tag), e.g. --also seed=1. Kaggle charges
the whole T4 x2 session, and one run uses one GPU, so a pair costs the GPU hours of one run. Both runs read one
memory-mapped copy of the banks (scripts/s3_train.py --bank-cache), so the RAM holds the bank once.

--train-from-val (timing only): the validation bank stands in for the training bank, so seconds per step can be
measured before the training bank is complete. A results file made this way records it in its arguments.
"""

from __future__ import annotations

import argparse
import hashlib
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
INPUT_MANIFEST = "data/manifests/s3_m7_bank_inputs_v1.json"
RESUME_SMOKE_PASSED = 4
ABLATIONS = ("A", "B", "C", "teacher_off", "lens_groups")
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


def verify_inputs(summary: dict, record: Path) -> None:
    actual = {part: sorted(hashlib.sha256((Path(folder) / "BANK.json").read_bytes()).hexdigest()
                           for folder in folders) for part, folders in summary.items()}
    if actual != json.loads(record.read_text())["parts"]:
        raise SystemExit("mounted bank manifests differ from the committed M7 inputs")


def run_name(stage: str, n_lenses: int | None, seed: int, tag: str) -> str:
    if stage == "time":
        name = "time"
    elif stage == "teacher":
        name = f"teacher_s{seed}"
    else:
        name = f"student_n{n_lenses if n_lenses else 'all'}_s{seed}"
    return f"{name}_{tag}" if tag else name


def parse_also(text: str, base: dict) -> dict:
    """The second run's settings: the first run's (base) with the KEY=VALUE pairs of --also replacing them."""
    out = dict(base)
    for item in filter(None, (t.strip() for t in text.split(","))):
        k, _, v = item.partition("=")
        k = k.strip().replace("-", "_")
        if k not in ("seed", "n_lenses", "ablation", "tag") or not v:
            raise SystemExit(f"--also: unknown or empty setting {item!r} (seed, n_lenses, ablation, tag)")
        out[k] = int(v) if k in ("seed", "n_lenses") else v
    if out.get("ablation") not in (None, *ABLATIONS):
        raise SystemExit(f"--also: unknown ablation {out['ablation']!r}")
    if out == base:
        raise SystemExit("--also must change at least one setting")
    return out


def count_gpus() -> int:
    try:
        r = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return 0
    return sum(1 for line in r.stdout.splitlines() if line.startswith("GPU "))


def run_command(args, run: dict, roots: list[Path], repo: Path, out_root: Path, scratch: Path, data: Path,
                max_seconds: float, bank_cache: Path | None) -> tuple[str, list[str]]:
    """(run folder name, command) for one training run; copies an earlier checkpoint of the same run in to resume."""
    tag = run["tag"] or (f"ablation{run['ablation']}" if run["ablation"] else "")
    name = run_name(args.stage, run["n_lenses"], run["seed"], tag)
    out = out_root / "s3train" / name
    out.mkdir(parents=True, exist_ok=True)
    prev = find_one(roots, f"s3train/{name}/checkpoint.pt")
    if args.resume_steps is not None:
        digests = json.loads((repo / INPUT_MANIFEST).read_text())["pilot_checkpoints"]
        if prev is None:
            raise SystemExit(f"no original checkpoint found for {name}")
        with prev.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digests.get(str(run["n_lenses"])):
                raise SystemExit(f"wrong original checkpoint for {name}")
    if prev is not None and not (out / "checkpoint.pt").exists():
        shutil.copy2(prev, out / "checkpoint.pt")
        print(f"{name}: resuming from {prev}", flush=True)
    if args.require_resume and prev is None:
        raise SystemExit(f"no checkpoint found for required continuation {name}")
    cmd = [sys.executable, str(repo / "scripts/s3_train.py"), "--config", args.config, "--stage", args.stage,
           "--data", str(data), "--out", str(out), "--work", str(scratch / "work" / name), "--seed", str(run["seed"]),
           "--max-seconds", str(max_seconds)]
    if bank_cache is not None:
        cmd += ["--bank-cache", str(bank_cache)]
    if run["n_lenses"]:
        cmd += ["--n-lenses", str(run["n_lenses"])]
    if run["ablation"]:
        cmd += ["--ablation", run["ablation"]]
    if args.resume_steps is not None:
        cmd += ["--resume-steps", str(args.resume_steps), "--require-legacy-resume"]
    if args.stage == "student" and run["ablation"] not in ("B", "teacher_off", "lens_groups"):
        tp = find_one(roots, f"s3train/{args.teacher_run}/teacher.pt")
        if tp is None:
            raise SystemExit(f"no s3train/{args.teacher_run}/teacher.pt in the inputs")
        cmd += ["--teacher", str(tp)]
    return name, cmd


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--config", default=CONFIG)
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", required=True, help="the attached inputs (/kaggle/input)")
    ap.add_argument("--stage", required=True, choices=["time", "teacher", "student"])
    ap.add_argument("--n-lenses", type=int, default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--teacher-run", default="teacher_s0")
    ap.add_argument("--ablation", default=None, choices=ABLATIONS, help="student training ablation")
    ap.add_argument("--tag", default="", help="suffix for the run folder (default: ablation<name>)")
    ap.add_argument("--also", default=None, help="a second run on the second GPU: KEY=VALUE[,KEY=VALUE]")
    ap.add_argument("--max-hours", type=float, default=11.0)
    ap.add_argument("--require-resume", action="store_true", help="refuse to start training without a checkpoint")
    ap.add_argument("--resume-steps", type=int, help="stop each restored run after this number of training steps")
    ap.add_argument("--train-from-val", action="store_true", help="timing only")
    ap.add_argument("--scratch", default="/tmp/s3scratch")
    args = ap.parse_args(argv)
    if args.train_from_val and args.stage != "time":
        raise SystemExit("--train-from-val is for the timing stage only")
    t0 = time.time()
    base = {"seed": args.seed, "n_lenses": args.n_lenses, "ablation": args.ablation, "tag": args.tag}
    runs = [base] if args.also is None else [base, parse_also(args.also, base)]
    if len(runs) == 2 and count_gpus() < 2:
        raise SystemExit("--also needs two GPUs (T4 x2)")
    repo, out_root, scratch = Path(args.repo), Path(args.out), Path(args.scratch)
    roots = [Path(args.restore_from)]
    roots += unpack_archives(roots, scratch / "unpacked")
    data = scratch / "data"
    if data.exists():
        shutil.rmtree(data)
    summary = build_data(roots, data, train_from_val=args.train_from_val)
    if not args.train_from_val:
        verify_inputs(summary, repo / INPUT_MANIFEST)
    print("inputs:", json.dumps({k: len(v) for k, v in summary.items()}), flush=True)

    bank_cache = scratch / "bankcache" if len(runs) == 2 else None
    max_seconds = args.max_hours * 3600 - (time.time() - t0)
    if max_seconds <= 0:
        raise SystemExit("preparation used the entire job time budget")
    cmds = [run_command(args, r, roots, repo, out_root, scratch, data, max_seconds, bank_cache) for r in runs]
    if len({name for name, _ in cmds}) != len(cmds):
        raise SystemExit(f"the two runs would share a folder: {[name for name, _ in cmds]}")
    procs = []
    for gpu, (name, cmd) in enumerate(cmds):
        env = dict(os.environ)
        if len(cmds) == 2:
            env["CUDA_VISIBLE_DEVICES"] = str(gpu)
        print(f"m7 job: starting {name}" + (f" on GPU {gpu}" if len(cmds) == 2 else ""), flush=True)
        procs.append(subprocess.Popen(cmd, cwd=repo, env=env))
    rcs = [p.wait() for p in procs]
    worst = 0
    for (name, _), rc in zip(cmds, rcs):
        print(f"m7 job: run={name} rc={rc} in {(time.time() - t0) / 3600:.2f} h", flush=True)
        if args.resume_steps is not None:
            if rc != RESUME_SMOKE_PASSED:
                worst = worst or 1
        elif rc == 3:
            print(f"{name}: time limit reached with a checkpoint saved: attach this output to a new session to resume",
                  flush=True)
        elif rc != 0:
            worst = worst or rc
    return worst


if __name__ == "__main__":
    sys.exit(main())
