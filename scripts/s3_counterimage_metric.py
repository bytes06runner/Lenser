"""D-461. Change the metric at fit time and compare with the archived D-460 arm."""
from pathlib import Path
import hashlib
import json
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_counterimage_report as report

T = report.trial
OUT = ROOT/"results/p6/s3_counterimage_metric_v1.json"


def compare(base, new, cfg):
    paired = []
    for old, fit in zip(base["folds"], new, strict=True):
        if old["held"] != fit["held"] or old["cap"] != fit["cap"]:
            raise ValueError("changed block or penalty")
        a, b = [x["arms"]["oval_shear"] for x in (old, fit)]
        for k in old["held"]:
            def roster(arm):
                return [(t["anchor"], t["targets"]) for t in arm["attempts"][k]]
            if roster(a) != roster(b):
                raise ValueError("changed anchors")
        paired.append(dict(arms={"source_metric": a, "image_metric": b}))
    summary = T.summarize(paired, dict(cfg, arms=["source_metric", "image_metric"]))
    summary["gates"]["complete"] = all(
        not arm["failures"] for f in new for arm in f["arms"].values())
    summary["passed"] = all(summary["gates"].values())
    return summary


def main():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = T.code_fingerprint(ROOT)
    cfg, old = report.archive(*report.BASE)
    blob = T.TABLE.read_bytes()
    # A re-query changes the timestamp. parse() still requires identical table bytes.
    rows = T.parse(blob, cfg["input"])
    cfg["local_sha256"] = hashlib.sha256(blob).hexdigest()
    cfg.update(metric="joint_linearized_image_shift", plan461="955a61b",
               baseline=hashlib.sha256(T.OUT.read_bytes()).hexdigest())
    prov = T.collect(seed=cfg["seed"], config=cfg, entry_point=__file__,
                     dataset_version=cfg["input"]["doi"]+"/"+cfg["input"]["table_sha256"],
                     repo_root=ROOT)
    if prov["git_dirty"]:
        raise ValueError("commit before fitting")
    kept, ledger = T.roster(rows, cfg)
    bins = T.blocks(kept, cfg)
    if bins != old["blocks"] or ledger != old["ledger"]:
        raise ValueError("changed partition")
    fits = T.evaluate(T.geometry(kept, cfg), bins, cfg, image_metric=True)
    results = dict(blocks=bins, ledger=ledger, folds=fits, summary=T.summarize(fits, cfg),
                   comparison=compare(old, fits, cfg))
    if T.code_fingerprint(ROOT) != before:
        raise ValueError("changed code")
    T.write_results(OUT, results=results, provenance=prov)
    print(json.dumps(results["comparison"], indent=2))
    print(results["summary"]["arms"])


if __name__ == "__main__":
    main()
