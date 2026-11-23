#!/usr/bin/env python3
"""U11 step 3: the descriptive summaries of amendment A3 from the saved model outputs (D-103). Exploratory and
label-free: no p-values, no tests, nothing here enters any confirmatory or secondary family.

Usage: python scripts/u11_analyse.py configs/u11_protocol_v1.yaml results/u11/infer_v1.json results/u11/analysis_v3.json \
         [--predict results/p5/predict_v1.json]

Per model unit (the ensemble of its frozen seeds) and per sample/variant: the symmetry lower bound on errors and the
confident-inconsistency share, abstention at the unit's frozen R0-validation threshold (coverage 0.8), the share of
confident substructure calls (wrong by construction on the controls H0, E0), ensemble mutual information, predicted
class shares; the same on the comparison rungs with their true error rate; OOD scores (max softmax, energy,
Mahalanobis fitted on R0 validation features) and their AUROC for every pair A3 lists; Cohen's kappa (with the raw
agreement) between the three units; per-lens outputs for SDSS J0946+1006 (context only). Since D-112 also: the same
summaries per ensemble member (A3: "for each model unit and each member"), the sub-sample E1m (E1 lenses with an
Einstein radius in [1.0, 1.6] arcsec, ids from the preparation record), and abstention at the frozen threshold on
every sealed rung (from the hash-checked P5 logits, unrotated). Since D-113: E0m (the E0 control patches of the E1m
lenses) with the pair E1m vs E0m, and the OOD scores, their AUROCs and the every-rung abstention per member as well
(per-member mutual information is 0 by construction: one member cannot disagree with itself). The input files (inference, preparation, P5
predictions) are recorded with their SHA-256. A value that is undefined by construction (kappa 0/0) is None and listed
in `undefined` (as key lists); any other non-finite value stops the run.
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


def check_finite(x, keys: tuple = ()) -> None:
    """Refuse any non-finite float in the results (D-112: only values undefined by construction may be None)."""
    if isinstance(x, dict):
        for k, v in x.items():
            check_finite(v, keys + (k,))
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x):
            check_finite(v, keys + (i,))
    elif isinstance(x, (float, np.floating)) and not np.isfinite(x):
        raise SystemExit(f"non-finite value at {list(keys)}: not undefined by construction, so it is not stored")


def add_subsample(groups: dict, src: str, dst: str, keep_ids: list) -> int:
    """Add the rows of sample head `src` (e.g. E1/primary) whose ids are in keep_ids as head `dst` (e.g. E1m/primary)."""
    keep = set(str(i) for i in keep_ids)
    n = 0
    for (head, u), members in list(groups.items()):
        if head != src:
            continue
        out = {}
        for tag, a in members.items():
            m = np.array([str(i) in keep for i in a["ids"]])
            out[tag] = {"ids": a["ids"][m], "logits_views": a["logits_views"][:, m], "features": a["features"][m]}
            n = int(m.sum())
        groups[(dst, u)] = out
    return n


def _file_record(path: Path) -> dict:
    return {"path": str(path), "sha256": _sha(path)}


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser import u11 as U
    from lenser.confirmatory import coverage_threshold
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("protocol")
    ap.add_argument("infer")
    ap.add_argument("out")
    ap.add_argument("--predict", default=None, help="results/p5/predict_v1.json: abstention on every sealed rung")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists: results are never overwritten")
    proto = yaml.safe_load(Path(args.protocol).read_text())
    prov = provenance.collect(seed=0, config=proto, dataset_version="U11 real images (A3)", entry_point=__file__)
    infer = read_results(Path(args.infer))["results"]
    inputs = {"infer": _file_record(Path(args.infer))}
    prepared = None
    if "prepared" in infer:
        pp = Path(infer["prepared"]["path"])
        if _sha(pp) != infer["prepared"]["sha256"]:
            raise SystemExit(f"{pp}: differs from the record in {args.infer}")
        inputs["prepared"] = _file_record(pp)
        prepared = read_results(pp)["results"]
    arrays = load(infer)
    B = 2000
    # group member keys: kind/.../tag  with tag = <arch>__s<seed>
    groups = defaultdict(dict)
    for key, a in arrays.items():
        head, tag = key.rsplit("/", 1)
        arch = tag.split("__s")[0]
        groups[(head, UNIT_OF_MODEL[arch])][tag] = a
    res = {"thresholds": {}, "member_thresholds": {}, "samples": {}, "members": {}, "rungs": {}, "ood": {},
           "kappa": {}, "context": {}, "subsamples": {}}
    if prepared is not None and "E1m_ids" in prepared:                               # A3 sub-analysis (QA M-1)
        for v in ("primary", "raw", "clip"):
            for src, dst in ((f"E1/{v}", f"E1m/{v}"), (f"E0/{v}", f"E0m/{v}")):        # E0m: D-113
                if any(h == src for h, _ in groups):
                    res["subsamples"][dst] = {"from": src, "n_images": add_subsample(groups, src, dst, prepared["E1m_ids"]),
                                              "n_ids": len(prepared["E1m_ids"])}
    units = sorted({u for _, u in groups})
    maha, member_ood = {}, {}
    for u in units:
        val = groups[("r0val", u)]
        p_val = np.mean([U.softmax(a["logits"]) for a in val.values()], axis=0)
        res["thresholds"][u] = coverage_threshold(p_val.max(axis=1), 0.8)
        for t, a in val.items():
            res["member_thresholds"][t] = coverage_threshold(U.softmax(a["logits"]).max(axis=1), 0.8)
        maha[u] = {t: U.MahalanobisScorer(a["features"], a["labels"]) for t, a in val.items()}
    for (head, u), members in sorted(groups.items()):
        if head == "r0val":
            continue
        tags = sorted(members)
        logits = [members[t]["logits_views"] for t in tags]
        labels = members[tags[0]].get("labels")
        seed = int.from_bytes(hashlib.sha256(f"{head}|{u}".encode()).digest()[:4], "big")
        s = U.unit_summary(logits, res["thresholds"][u], B, seed, labels)
        for t in tags:                                                               # per member (QA M-1)
            ms = int.from_bytes(hashlib.sha256(f"{head}|{t}".encode()).digest()[:4], "big")
            res["members"].setdefault(head, {})[t] = U.unit_summary([members[t]["logits_views"]],
                                                                    res["member_thresholds"][t], B, ms, labels)
        z0 = np.stack([members[t]["logits_views"][0] for t in tags])            # (members, n, 3), unrotated view
        scores = {"max_softmax": -U.softmax(z0).mean(axis=0).max(axis=1),
                  "energy": np.mean([U.energy(z) for z in z0], axis=0),
                  "mahalanobis": np.mean([maha[u][t].score(members[t]["features"]) for t in tags], axis=0)}
        (res["rungs"] if head.startswith("rung/") else res["samples"]).setdefault(head, {})[u] = s
        res["ood"].setdefault(head, {})[u] = scores
        for j, t in enumerate(tags):                                                 # per member (D-113)
            member_ood.setdefault(head, {})[t] = {"max_softmax": -U.softmax(z0[j]).max(axis=1),
                                                  "energy": U.energy(z0[j]),
                                                  "mahalanobis": maha[u][t].score(members[t]["features"])}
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
    for ctrl, lens in (("H0", "H1"), ("E0", "E1"), ("E0m", "E1m")):
        for v in ("primary", "raw", "clip"):
            pairs.append((f"{lens}/{v}", f"{ctrl}/{v}"))
    auroc = {}
    for a, b in pairs:
        if a not in res["ood"] or b not in res["ood"]:
            continue
        for u in units:
            auroc[f"{a} vs {b}|{u}"] = {k: U.auroc(res["ood"][a][u][k], res["ood"][b][u][k]) for k in res["ood"][a][u]}
    res["ood_auroc"] = auroc
    res["members_ood_auroc"] = {f"{a} vs {b}|{t}": {k: U.auroc(member_ood[a][t][k], member_ood[b][t][k])
                                                    for k in member_ood[a][t]}
                                for a, b in pairs if a in member_ood and b in member_ood
                                for t in sorted(member_ood[a]) if t in member_ood[b]}
    res["members_ood"] = {h: {t: {k: float(np.mean(v)) for k, v in d.items()} for t, d in x.items()}
                          for h, x in member_ood.items()}
    res["ood"] = {h: {u: {k: float(np.mean(v)) for k, v in d.items()} for u, d in x.items()} for h, x in res["ood"].items()}
    undefined = []
    for (head, _), _m in groups.items():
        if head == "r0val" or head in res["kappa"]:
            continue
        preds = {u: np.mean([U.softmax(a["logits_views"][0]) for a in groups[(head, u)].values()], axis=0).argmax(1)
                 for u in units if (head, u) in groups}
        res["kappa"][head] = {}
        for i, x in enumerate(units):
            for y in units[i + 1:]:
                if x in preds and y in preds:
                    k = U.cohen_kappa(preds[x], preds[y])
                    res["kappa"][head][f"{x}|{y}"] = {"kappa": k, "agreement": float(np.mean(preds[x] == preds[y]))}
                    if k is None:
                        undefined.append(["kappa", head, f"{x}|{y}", "kappa"])        # QA L-3: a key list
    if args.predict:                                                                 # abstention on every rung (M-1)
        pred = read_results(Path(args.predict))
        if pred["provenance"]["git_dirty"]:
            raise SystemExit(f"{args.predict}: written from a dirty tree")
        inputs["predict"] = _file_record(Path(args.predict))
        by_rung = defaultdict(dict)
        for key, f in pred["results"]["files"].items():
            p = Path(f["path"])
            if _sha(p) != f["sha256"]:
                raise SystemExit(f"{p}: differs from the prediction record")
            rung, tag = key.rsplit("/", 1)
            with np.load(p, allow_pickle=False) as z:
                by_rung[rung][tag] = z["logits"]
        res["abstention_all_rungs"] = {}
        for rung, members in sorted(by_rung.items()):
            for u in units:
                tags = sorted(t for t in members if UNIT_OF_MODEL[t.split("__s")[0]] == u)
                p0 = np.mean([U.softmax(members[t]) for t in tags], axis=0)
                seed = int.from_bytes(hashlib.sha256(f"abstain|{rung}|{u}".encode()).digest()[:4], "big")
                res["abstention_all_rungs"].setdefault(rung, {})[u] = {
                    **U.bootstrap_mean((p0.max(axis=1) < res["thresholds"][u]).astype(float), B, seed),
                    "n_members": len(tags)}
                for t in tags:                                                       # per member (D-113)
                    ms = int.from_bytes(hashlib.sha256(f"abstain|{rung}|{t}".encode()).digest()[:4], "big")
                    pm = U.softmax(members[t])
                    res.setdefault("members_abstention_all_rungs", {}).setdefault(rung, {})[t] = U.bootstrap_mean(
                        (pm.max(axis=1) < res["member_thresholds"][t]).astype(float), B, ms)
    res["inputs"] = inputs                                                           # QA M-2
    res["undefined"] = sorted(undefined)
    check_finite(res)                                                                # QA L-2
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
