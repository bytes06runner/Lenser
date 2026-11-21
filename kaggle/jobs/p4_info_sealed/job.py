"""Kaggle job body for the information-limit runs on the sealed ladder (pre-registration §4; D-074, D-087).

Runs scripts/p3_information.py on ONE config from the pinned checkout. The script itself refuses before the
prereg-v1 tag (D-084/D-085 guard). Resume: finished blocks are checkpoints (<out>.chunks/); a previous session's
chunk folder, attached as a ZIPPED dataset (D-069), is copied in first; blocks are reused only if their stamp
(config, code fingerprint, package versions) matches.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", default=None)
    ap.add_argument("--config", required=True)
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    name = Path(args.config).stem.replace("p4_info_sealed_v1_", "info_sealed_v1_")
    result = out / f"{name}.json"
    chunks = Path(str(result) + ".chunks")
    chunks.mkdir(parents=True, exist_ok=True)
    if args.restore_from:
        for prev in sorted(Path(args.restore_from).rglob(f"{name}.json.chunks")):
            for f in prev.glob("*.json"):
                if not (chunks / f.name).exists():
                    shutil.copy2(f, chunks / f.name)
    print(f"restored {len(list(chunks.glob('*.json')))} block(s) into {chunks}", flush=True)
    cmd = [sys.executable, str(repo / "scripts/p3_information.py"), str(repo / args.config), str(result),
           "--checkpoint-dir", str(chunks)]
    return subprocess.run(cmd, cwd=repo).returncode


if __name__ == "__main__":
    sys.exit(main())
