"""Render the position benchmark from committed measurements, without the input table."""
from collections import Counter
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_counterimage as trial
from lenser.results_io import read_results

BASE = ("results/p6/s3_counterimage_v1.json", "d8eb440", "99130bd")


def archive(rel, pin, producer):
    path = ROOT/rel
    if path.read_bytes() != subprocess.check_output(["git", "show", pin+":"+rel], cwd=ROOT):
        raise ValueError("archive mismatch")
    doc = read_results(path)
    p, d = doc["provenance"], doc["results"]
    if p["git_dirty"] or not p["git_commit"].startswith(producer):
        raise ValueError("unverified producer")
    if [f["held"] for f in d["folds"]] != d["blocks"]:
        raise ValueError("fold order")
    for f in d["folds"]:
        for result in f["arms"].values():
            if set(result["attempts"]) != set(f["held"]):
                raise ValueError("missing group")
            means = [trial.average(result["attempts"][key]) for key in f["held"]]
            for k, v in trial.average(means).items():
                if not np.isclose(v, result[k], rtol=1e-12, atol=1e-12):
                    raise ValueError("summary mismatch")
    if trial.summarize(d["folds"], p["config"]) != d["summary"]:
        raise ValueError("gate mismatch")
    return p["config"], d


def table(cfg, d):
    print("Model | Set error (arcsec) ↓ | Matched ↑ | Unmatched predictions per anchor ↓ | Fits at limits | Failures")
    print("---|---:|---:|---:|---:|---:")
    for name in cfg["arms"]:
        s = d["summary"]["arms"][name]
        print(f"{name} | {s['loss']:.3f} | {s['fraction']:.2%} | {s['unmatched']:.3f} | "
              f"{s['boundary_fits']} | {s['failures']}")
    print("\nEach block has equal weight. Within a block average systems equally, then anchors "
          f"within system. Matched is the fraction of other catalogue positions within "
          f"{cfg['match_arcsec']:g} arcsec under one-to-one matching. An empty prediction "
          "gets the full distance penalty.")


def main():
    cfg, d = archive(*BASE)
    ledger = d["ledger"]
    systems = sum(map(len, d["blocks"]))
    total = sum(len(x["attempted"]) for x in ledger.values())
    count = total - sum(len(x["rejected"]) for x in ledger.values())
    print("# D-460 · Predicting other views of one galaxy in MACS1206\n")
    print(f"[Plan](../research/P6_counterimage.md) · [Archive](../../{BASE[0]})\n")
    print(f"{d['table_rows']} published entries. {total} tagged rows in {len(ledger)} systems. "
          f"Retained {count} anchor trials in {systems} catalogue systems across {len(d['blocks'])} "
          "redshift blocks. All come from one cluster.\n")
    for reason, n in sorted(Counter(y for x in ledger.values() for y in x['reasons']).items()):
        print(f"- {reason}: {n} systems")
    print()
    table(cfg, d)
    s = d["summary"]
    print(f"\nOval plus shear reduced the mean set error by {s['gain']:.2%} and won "
          f"{s['wins']}/{len(d['blocks'])} blocks against round plus shear. "
          f"Smallest mean gain after omitting one block was {s['omission_min']:.3f} arcsec. "
          f"Screen passed: {s['passed']}. Failed checks: "
          + ", ".join(k for k, ok in s["gates"].items() if not ok) + ".")
    print("\n## Held blocks\n\nSystem labels | Round + shear | Oval + shear | Oval alone")
    print("---|---:|---:|---:")
    for f in d["folds"]:
        print(", ".join(f["held"]), *[f"{f['arms'][a]['loss']:.3f}" for a in cfg["arms"]], sep=" | ")


if __name__ == "__main__":
    main()
