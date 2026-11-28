#!/usr/bin/env python3
"""Stage-2 power analysis (docs/preregistration_v2_draft.md §6; D-144), from the DEVELOPMENT statistics
(scripts/p6_stage2_stats.py on the v1 development outputs).

In plain words: for each registered test, how large would an improvement have to be for the test to detect it 80% of
the time at its Holm-corrected level? The bootstrap interval of each development test gives the standard error of
the change (half-width / 1.96); the minimal detectable change is SE x (z for two-sided alpha/m + z for 80% power), with
m the family size (Bonferroni, the worst case of Holm). Beside it: the spread of the member-level changes, a view of
seed-to-seed variation. Nothing here is a test of a method; it states what the registered tests can see.

Usage: python scripts/p6_power_v2.py results/p6/stage2_stats_dev_v1.json results/p6/power_v2.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np


def mde(half_width: float, alpha: float, m: int, power: float = 0.8) -> float:
    from scipy.stats import norm

    se = half_width / 1.959963984540054
    return float(se * (norm.ppf(1 - alpha / (2 * m)) + norm.ppf(power)))


def run(stats: dict, cfg: dict) -> dict:
    st = cfg["statistics"]
    alphas = {"M1": st["holm_alpha"]["posthoc_each"], "M2": st["holm_alpha"]["posthoc_each"],
              "M4": st["holm_alpha"]["posthoc_each"], "M5": st["holm_alpha"]["retraining_each"],
              "M6": st["holm_alpha"]["retraining_each"]}
    out = {}
    for meth, rows in stats["families"].items():
        m = len(rows)
        vals = []
        for r in rows:
            hw = (r["test"]["ci95"][1] - r["test"]["ci95"][0]) / 2
            vals.append({"unit": r["unit"], "rung": r["rung"], "mde": mde(hw, alphas[meth], m),
                         "member_change_sd": float(np.std(r["members"], ddof=1)) if len(r["members"]) > 1 else None})
        md = np.array([v["mde"] for v in vals])
        out[meth] = {"family_size": m, "alpha": alphas[meth], "mde_median": float(np.median(md)),
                     "mde_max": float(md.max()), "rows": vals,
                     "metric": "AUGRC" if meth in ("M1", "M6") else "worst-class Brier"}
    return out


def main(argv: list[str] | None = None) -> int:
    import yaml

    from lenser import provenance
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stats")
    ap.add_argument("out")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    doc = read_results(Path(args.stats))
    if doc["provenance"].get("git_dirty") or doc["results"]["stage"] != "dev":
        raise SystemExit("power is computed from a clean DEVELOPMENT statistics file")
    cfg = yaml.safe_load((repo / "configs/p6_stage2_v1.yaml").read_text())
    prov = provenance.collect(seed=0, config={"name": "p6_power_v2", "stats": args.stats}, dataset_version="v1 development",
                              entry_point=__file__, repo_root=repo)
    res = run(doc["results"], cfg)
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    for k, v in res.items():
        print(f"{k}: median minimal detectable change {v['mde_median']:.4f} ({v['metric']}), max {v['mde_max']:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
