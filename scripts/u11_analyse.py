#!/usr/bin/env python3
"""U11 step 3: the descriptive summaries of amendment A3 from the saved model outputs (D-103). Exploratory and
label-free: no p-values, no tests, nothing here enters any confirmatory or secondary family.

Usage: python scripts/u11_analyse.py configs/u11_protocol_v1.yaml results/u11/infer_v1.json results/u11/analysis_v1.json

Per model unit (the ensemble of its frozen seeds) and per sample/variant: the symmetry lower bound on errors and the
confident-inconsistency share, abstention at the unit's frozen R0-validation threshold (coverage 0.8), the share of
confident substructure calls (wrong by construction on the controls H0, E0), ensemble mutual information, predicted
class shares; the same on the comparison rungs with their true error rate; OOD scores (max softmax, energy,
Mahalanobis fitted on R0 validation features) and their AUROC for every pair A3 lists; Cohen's kappa between the
three units; per-lens outputs for SDSS J0946+1006 (context only).
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml

UNIT_OF_MODEL = {"resnet18": "resnet18_scratch", "resnet18_pt": "resnet18_pt", "vit_tiny": "vit_tiny"}


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load(infer: dict) -> dict:
    """key -> arrays, every file re-hashed against the inference record."""
    out = {}
    for key, f in infer["files"].items():
        p = Path(f["path"])
        if _sha(p) != f["sha256"]:
            raise SystemExit(f"{p}: differs from the inference record")
        with np.load(p, allow_pickle=False) as z:
            out[key] = {k: z[k] for k in z.files}
    return out


def undefined_to_none(x, path: str, found: list):
    """Replace every non-finite float by None and record where (D-111): e.g. Cohen's kappa is 0/0 when both units
    give one class to every image. Nothing is dropped; `results.undefined` lists every path."""
    if isinstance(x, dict):
        return {k: undefined_to_none(v, f"{path}/{k}", found) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [undefined_to_none(v, f"{path}[{i}]", found) for i, v in enumerate(x)]
    if isinstance(x, (float, np.floating)) and not np.isfinite(x):
        found.append(path)
        return None
    return x


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser import u11 as U
    from lenser.confirmatory import coverage_threshold
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("protocol")
    ap.add_argument("infer")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists: results are never overwritten")
    proto = yaml.safe_load(Path(args.protocol).read_text())
    prov = provenance.collect(seed=0, config=proto, dataset_version="U11 real images (A3)", entry_point=__file__)
    arrays = load(read_results(Path(args.infer))["results"])
    B = 2000
    # group member keys: kind/.../tag  with tag = <arch>__s<seed>
    groups = defaultdict(dict)
    for key, a in arrays.items():
        head, tag = key.rsplit("/", 1)
        arch = tag.split("__s")[0]
        groups[(head, UNIT_OF_MODEL[arch])][tag] = a
    units = sorted({u for _, u in groups})
    res = {"thresholds": {}, "samples": {}, "rungs": {}, "ood": {}, "kappa": {}, "context": {}}
    maha = {}
    for u in units:
        val = groups[("r0val", u)]
        p_val = np.mean([U.softmax(a["logits"]) for a in val.values()], axis=0)
        res["thresholds"][u] = coverage_threshold(p_val.max(axis=1), 0.8)
        maha[u] = {t: U.MahalanobisScorer(a["features"], a["labels"]) for t, a in val.items()}
    for (head, u), members in sorted(groups.items()):
        if head == "r0val":
            continue
        tags = sorted(members)
        logits = [members[t]["logits_views"] for t in tags]
        labels = members[tags[0]].get("labels")
        seed = int.from_bytes(hashlib.sha256(f"{head}|{u}".encode()).digest()[:4], "big")
        s = U.unit_summary(logits, res["thresholds"][u], B, seed, labels)
        z0 = np.stack([members[t]["logits_views"][0] for t in tags])            # (members, n, 3), unrotated view
        scores = {"max_softmax": -U.softmax(z0).mean(axis=0).max(axis=1),
                  "energy": np.mean([U.energy(z) for z in z0], axis=0),
                  "mahalanobis": np.mean([maha[u][t].score(members[t]["features"]) for t in tags], axis=0)}
        (res["rungs"] if head.startswith("rung/") else res["samples"]).setdefault(head, {})[u] = s
        res["ood"].setdefault(head, {})[u] = scores
        if "ids" in members[tags[0]]:
            ids = [str(i) for i in members[tags[0]]["ids"]]
            if "J0946+1006" in ids:
                k = ids.index("J0946+1006")
                res["context"].setdefault(head, {})[u] = {"probs_unrotated": U.softmax(z0[:, k]).mean(axis=0).tolist()}
    pairs = []
    for head in list(res["ood"]):
        if head.startswith("rung/"):
            continue
        sample = head.split("/")[0]
        comps = ["rung/R0", "rung/R4a", "rung/R4b"] + (["rung/F7_hst_f160w"] if sample.startswith("H") else ["rung/F7_euclid_vis"])
        pairs += [(head, c) for c in comps]
    for ctrl, lens in (("H0", "H1"), ("E0", "E1")):
        for v in ("primary", "raw", "clip"):
            pairs.append((f"{lens}/{v}", f"{ctrl}/{v}"))
    auroc = {}
    for a, b in pairs:
        if a not in res["ood"] or b not in res["ood"]:
            continue
        for u in units:
            auroc[f"{a} vs {b}|{u}"] = {k: U.auroc(res["ood"][a][u][k], res["ood"][b][u][k]) for k in res["ood"][a][u]}
    res["ood_auroc"] = auroc
    res["ood"] = {h: {u: {k: float(np.mean(v)) for k, v in d.items()} for u, d in x.items()} for h, x in res["ood"].items()}
    for (head, _), _m in groups.items():
        if head == "r0val" or head in res["kappa"]:
            continue
        preds = {u: np.mean([U.softmax(a["logits_views"][0]) for a in groups[(head, u)].values()], axis=0).argmax(1)
                 for u in units if (head, u) in groups}
        res["kappa"][head] = {f"{x}|{y}": U.cohen_kappa(preds[x], preds[y]) for i, x in enumerate(units)
                              for y in units[i + 1:] if x in preds and y in preds}
    found: list = []
    res = undefined_to_none(res, "", found)
    res["undefined"] = sorted(found)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
