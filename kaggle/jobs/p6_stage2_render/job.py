"""Kaggle CPU job: render and store stage-2 training sets (scripts/p6_stage2_data.py --store, D-137, D-138) from the
pinned checkout. Outputs: <out>/stage2/<set>.npz and <out>/stage2/<record>.json (the hash record, committed in the repo
before the prereg-v2 tag; the npz files are attached to the GPU jobs, which check them against that record)."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

CONFIG = "configs/p6_stage2_v1.yaml"
WORKERS = 4
COSMOS_REL = Path("data/raw/cosmos_real_galaxy/COSMOS_23.5_training_sample")
COSMOS_MANIFEST = Path("data/manifests/cosmos_23.5.sha256")


def link_cosmos(repo: Path, inputs: Path) -> bool:
    """If the private COSMOS 23.5 dataset (srijeetbanerjee/lenser-cosmos-23-5, CC-BY-4.0) is attached, link it where
    the simulator expects it and check every file against the committed manifest (D-139). Returns True if linked."""
    import hashlib

    found = sorted(p for p in inputs.rglob("real_galaxy_catalog_23.5.fits"))
    if not found:
        return False
    src = found[0].parent
    want = {}
    for line in (repo / COSMOS_MANIFEST).read_text().splitlines():
        if line.strip():
            sha, _size, name = line.split(None, 2)
            want[name] = sha
    for name, sha in want.items():
        h = hashlib.sha256()
        with open(src / name, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 22), b""):
                h.update(chunk)
        if h.hexdigest() != sha:
            raise SystemExit(f"COSMOS file {name} differs from {COSMOS_MANIFEST}")
    dest = repo / COSMOS_REL
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        dest.symlink_to(src, target_is_directory=True)
    print(f"COSMOS linked from {src}; {len(want)} files match the manifest", flush=True)
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", default=None)
    ap.add_argument("--sets", required=True, help="comma-separated set names")
    ap.add_argument("--record", required=True, help="name of the hash record, e.g. stage2_data_k2_v1.json")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out) / "stage2"
    out.mkdir(parents=True, exist_ok=True)
    sets = [s for s in args.sets.split(",") if s]
    if args.restore_from:
        link_cosmos(repo, Path(args.restore_from))
    rec = repo / "results/p6" / args.record
    rc = subprocess.run([sys.executable, str(repo / "scripts/p6_stage2_data.py"), CONFIG, str(rec), "--sets", *sets,
                         "--store", "--workers", str(WORKERS)], cwd=repo).returncode
    if rc:
        return rc
    shutil.copy2(rec, out / args.record)
    for s in sets:
        shutil.move(str(repo / "data/cache/p6_stage2" / f"{s}.npz"), out / f"{s}.npz")
    print(f"stored {len(sets)} sets in {out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
