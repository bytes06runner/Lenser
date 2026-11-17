"""Kaggle CPU job: render ONLY some blocks of one ladder rung, with the exact stamp and file format of
`scripts/p4_ladder.py generate` (D-071). Used when one rung is too slow for a single 12-hour session: several kernels
render disjoint block subsets in parallel; a final kernel (job.py) restores all of them, renders whatever is still
missing, writes the results file and seals. No results file and no seal here, so nothing from this script can reach
the paper on its own; `generate` re-checks every restored block (count, hashes, shape, dtype, stamp).

Each block is fully determined by (base_seed, split_id, class, start, stop) and the committed code, so which kernel
renders it does not change its images."""

from __future__ import annotations

import argparse
import importlib.util
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

CONFIG = "configs/p4_ladder_v1.yaml"
WORKERS = 4


def _p4_ladder(repo: Path):
    spec = importlib.util.spec_from_file_location("p4_ladder", repo / "scripts/p4_ladder.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def select(plan: list[tuple[int, int, int]], classes: list[str], label: str, starts: list[int]) -> list:
    """The planned (class_id, start, stop) blocks of `label` whose start is in `starts`; refuses unknown starts."""
    c = classes.index(label)
    mine = {s: (cc, s, e) for cc, s, e in plan if cc == c}
    bad = [s for s in starts if s not in mine]
    if bad:
        raise SystemExit(f"no planned {label} block starts at {bad}")
    return [mine[s] for s in starts]


def render_some(P, cfg: dict, rung_name: str, label: str, starts: list[int], out_root: Path, workers: int) -> int:
    """Render the chosen blocks of `label` on `rung_name` into <out_root>/<set>/, exactly as `generate` would.
    Blocks already present with a matching stamp are skipped. Returns the number rendered."""
    from lenser import ladder as L
    from lenser import provenance
    from lenser.parallel import prewarm_caches
    from lenser.sim.deeplense_like import CLASSES

    d = out_root / L.set_name(cfg, rung_name)
    if (d / "SEAL.json").exists():
        raise SystemExit(f"{d} is already sealed")
    d.mkdir(parents=True, exist_ok=True)
    stamp = P.make_stamp(cfg, rung_name)
    num_pix = L.rung(cfg, rung_name).target_num_pix
    plan = L.blocks(int(cfg["n_per_class"]), int(cfg["block"]), len(CLASSES))
    todo = [(int(cfg["split_id"]), c, s, e) for c, s, e in select(plan, list(CLASSES), label, starts)
            if not P._block_done(*P._block_paths(d, CLASSES[c], s), stamp, e - s, num_pix)]
    print(f"{rung_name} {label}: {len(starts)} blocks chosen, {len(todo)} to render; code {stamp['code'][:12]}",
          flush=True)
    if todo:
        prewarm_caches()
        with ProcessPoolExecutor(max_workers=workers, initializer=L.worker_init, initargs=(cfg, rung_name)) as ex:
            for f in as_completed([ex.submit(L.render_block, job) for job in todo]):
                out = f.result()
                P._save_block(d, out, stamp)
                print(f"  {CLASSES[out['class_id']]} {out['start']}: {len(out['hashes'])} images", flush=True)
    if provenance.code_fingerprint(paths=P.RENDER_CODE) != stamp["code"]:
        raise SystemExit("code changed during the run; discard these blocks")
    return len(todo)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--out", required=True)
    ap.add_argument("--restore-from", default=None, help="ignored (launcher compatibility)")
    ap.add_argument("--rung", required=True)
    ap.add_argument("--label", required=True, help="class name, e.g. cdm")
    ap.add_argument("--starts", required=True, help="comma-separated block start indices")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    out = Path(args.out).resolve()
    os.chdir(repo)                       # git-based fingerprints and relative config paths resolve in the checkout
    from lenser import ladder as L
    from lenser import provenance

    P = _p4_ladder(repo)
    cfg = L.load_ladder(repo / CONFIG)
    if provenance.collect(seed=int(cfg["base_seed"]), config={}, dataset_version=args.rung, entry_point=__file__,
                          repo_root=repo)["git_dirty"]:
        raise SystemExit("the checkout is not clean (rule 7)")
    render_some(P, cfg, args.rung, args.label, [int(s) for s in args.starts.split(",") if s],
                out / "sealed", WORKERS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
