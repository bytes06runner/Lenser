#!/usr/bin/env python3
"""Print and check the pre-registered confirmatory family before the prereg-v1 tag (WP5; D-060).

Reads configs/prereg_family_v1.yaml, expands it (lenser.evaluate.expand_family) and checks:
  - every rung it needs exists in the ladder config;
  - every hypothesis id appears in docs/preregistration.md, and the family size written there equals the count;
  - the bootstrap can resolve the smallest Holm level: 1 / (B + 1) < alpha / m.
Writes the count, the Holm levels and the test list to a results file.

Usage: python scripts/p4_family.py configs/prereg_family_v1.yaml results/p4/family_v1.json
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml


def check(family: dict, repo: Path) -> dict:
    from lenser import evaluate as E

    tests = E.expand_family(family)         # also checks each kind's fields, class and measure names
    units = family["model_units"]
    if len(units) != 3 or len(set(units)) != 3:
        raise SystemExit("the pre-registration has three model types (§2)")
    if not 0 < float(family["robustness"]["share_of_seeds"]) <= 1:
        raise SystemExit("robustness.share_of_seeds must be in (0, 1]")
    m, alpha, B = len(tests), float(family["alpha"]), int(family["bootstrap_resamples"])
    ladder = yaml.safe_load((repo / family["ladder"]).read_text())
    missing = sorted(E.family_rungs(family) - set(ladder["rungs"]))
    if missing:
        raise SystemExit(f"rungs not in the ladder: {missing}")
    text = (repo / "docs/preregistration.md").read_text()
    absent = [t["id"] for t in family["tests"] if t["id"] not in text]
    if absent:
        raise SystemExit(f"hypotheses not in the pre-registration: {absent}")
    stated = re.findall(r"Family: (\d+) tests", text)
    if stated != [str(m)]:
        raise SystemExit(f"the pre-registration states family size {stated}, the family file gives {m}")
    levels = E.holm_levels(m, alpha)
    if not 1.0 / (B + 1) < min(levels):
        raise SystemExit(f"{B} bootstrap resamples cannot resolve the smallest Holm level {min(levels)}")
    return {"name": family["name"], "n_tests": m, "alpha": alpha, "holm_levels": levels,
            "smallest_bootstrap_p": 1.0 / (B + 1), "bootstrap_resamples": B,
            "tests": [{k: t[k] for k in ("test_id", "id", "kind", "model")} for t in tests]}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("family")
    ap.add_argument("out")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    family = yaml.safe_load(Path(args.family).read_text())
    res = check(family, Path("."))
    for t in res["tests"]:
        print(f"  {t['test_id']}")
    print(f"p4_family: {res['n_tests']} tests; Holm levels from {min(res['holm_levels']):.6f} to "
          f"{max(res['holm_levels']):.3f}; smallest bootstrap p-value {res['smallest_bootstrap_p']:.6f}")
    prov = provenance.collect(seed=0, config=family, dataset_version="family definition", entry_point=__file__)
    write_results(args.out, results=res, provenance=prov)
    return 0


if __name__ == "__main__":
    sys.exit(main())
