"""D-460. Conditional prediction on a public cluster catalogue, no pixel inputs."""
from collections import defaultdict, Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

import numpy as np
import yaml
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.cosmology import FlatLambdaCDM

from lenser import counterimage as model
from lenser.provenance import collect, code_fingerprint
from lenser.results_io import write_results

ROOT = Path(__file__).resolve().parents[1]
PLAN = "b9edd09"
CONFIG = ROOT/"configs/p6_s3_counterimage_v1.yaml"
META = ROOT/"data/manifests/d460_macs1206.json"
TABLE = ROOT/"data/raw/d460/mc1206_all.tsv"
OUT = ROOT/"results/p6/s3_counterimage_v1.json"


def pinned(file):
    content = subprocess.check_output(["git", "show", PLAN+":"+str(file.relative_to(ROOT))], cwd=ROOT)
    if content != file.read_bytes():
        raise ValueError("plan changed")
    return content


def parse(blob, meta):
    if ("#Name: "+meta["table"]+"\n").encode() not in blob:
        raise ValueError("wrong release")
    body = blob[blob.index(b"recno\tIden\t"):]
    if hashlib.sha256(body).hexdigest() != meta["table_sha256"]:
        raise ValueError("table digest mismatch")
    rows = list(csv.DictReader(body.decode().splitlines(), delimiter="\t"))[2:]
    if len(rows) != meta["expected_rows"]:
        raise ValueError("incomplete table")
    return rows


def roster(rows, cfg):
    tagged, ledger = defaultdict(list), {}
    for row in rows:
        tag = row["Mul"].strip()
        if not tag:
            continue
        if not re.fullmatch(r"[0-9]+[.][0-9]+", tag):
            raise ValueError("unexpected image tag")
        tagged[tag.split(".")[0]].append(row)
    kept = {}
    for key, all_rows in sorted(tagged.items(), key=lambda p: int(p[0])):
        tags = [r["Mul"].strip() for r in all_rows]
        z = [float(r["z"]) for r in all_rows]
        if not np.isfinite(z).all():
            raise ValueError("missing redshift")
        valid = [r for r in all_rows if int(r["zconf"]) >= cfg["confidence_min"]
                 and float(r["z"]) > cfg["lens_z"]]
        reasons = []
        if len(set(tags)) != len(tags):
            reasons.append("duplicate_tag")
        if np.ptp(z)/(1+min(z)) > cfg["max_group_dz_over_1pz"]:
            reasons.append("redshift_conflict")
        if len(valid) < 2:
            reasons.append("insufficient_views")
        ledger[key] = dict(reasons=reasons, attempted=tags,
                           rejected=[t for t, r in zip(tags, all_rows) if reasons or r not in valid])
        if not reasons:
            kept[key] = valid
    return kept, ledger


def blocks(kept, cfg):
    ordered = sorted((float(np.median([float(r["z"]) for r in group])), k)
                     for k, group in kept.items())
    bins = []
    prev = None
    for z, key in ordered:
        if prev is None or (z-prev)/(1+prev) > cfg["block_dz_over_1pz"]:
            bins.append([])
        bins[-1].append(key)
        prev = z
    return bins


def geometry(kept, cfg):
    cosmo = FlatLambdaCDM(H0=cfg["H0"], Om0=cfg["Om0"])
    dc = cosmo.comoving_distance(cfg["lens_z"]).value
    center = SkyCoord(*cfg["center_deg"], frame="fk5", unit="deg")
    systems = {}
    for k, members in kept.items():
        z = np.array([float(r["z"]) for r in members])
        coords = SkyCoord([float(r["RAJ2000"]) for r in members],
                          [float(r["DEJ2000"]) for r in members], frame="fk5", unit="deg")
        dx, dy = center.spherical_offsets_to(coords)
        systems[k] = dict(x=np.c_[dx.to_value(u.arcsec), dy.to_value(u.arcsec)],
                          ratio=float(1-dc/cosmo.comoving_distance(np.median(z)).value),
                          anchor_ratios=1-dc/cosmo.comoving_distance(z).value,
                          tags=[r["Mul"].strip() for r in members])
    return systems


METRICS = ("loss", "fraction", "unmatched")


def average(items):
    return {key: float(np.mean([row[key] for row in items])) for key in METRICS}


def evaluate(systems, bins, cfg, *, image_metric=False):
    if len(bins) < 3:
        raise ValueError("insufficient blocks")
    folds = []
    for held in bins:
        train = [s for key, s in systems.items() if key not in held]
        cap = float(np.median(np.linalg.norm(np.vstack([s["x"] for s in train]), axis=1)))
        fold = dict(held=held, cap=cap, arms={})
        for arm in cfg["arms"]:
            rec = dict(attempts={}, failures=0)
            try:
                p, active = model.fit(train, arm, cfg, image_metric=image_metric)
                rec.update(params=p.tolist(), bounds=active)
            except (ValueError, RuntimeError, np.linalg.LinAlgError) as err:
                rec["fit_error"] = str(err)
            per_system = []
            for key in held:
                s = systems[key]
                trials = []
                for i, name in enumerate(s["tags"]):
                    failure = rec.get("fit_error")
                    if failure is None:
                        try:
                            pred = model.predict(s["x"][i], s["anchor_ratios"][i], p)
                        except (ValueError, RuntimeError, np.linalg.LinAlgError) as err:
                            failure = str(err)
                    if failure is not None:
                        rec["failures"] += 1
                        pred = np.empty((0, 2))
                    row = model.score(pred, np.delete(s["x"], i, axis=0), cap, cfg["match_arcsec"])
                    trials.append(dict(anchor=name, failure=failure, **row))
                rec["attempts"][key] = trials
                per_system.append(average(trials))
            rec.update(average(per_system))
            fold["arms"][arm] = rec
        folds.append(fold)
    return folds


def summarize(folds, cfg):
    result = {}
    for arm in cfg["arms"]:
        records = [fold["arms"][arm] for fold in folds]
        result[arm] = dict(**average(records), failures=sum(x["failures"] for x in records),
                           boundary_fits=sum(bool(x.get("bounds")) for x in records))
    a, b = cfg["arms"][:2]
    base, new = result[a], result[b]
    diff = np.array([f["arms"][a]["loss"] - f["arms"][b]["loss"] for f in folds])
    if base["loss"] <= 0:
        raise ValueError("undefined reduction")
    gain = 1 - new["loss"]/base["loss"]
    loo = (diff.sum()-diff)/(len(diff)-1)
    gates = dict(reduction=gain >= cfg["min_relative_reduction"],
                 majority=int((diff > 0).sum())*2 > len(diff), omission=bool(np.all(loo > 0)),
                 fraction=new["fraction"] >= base["fraction"],
                 unmatched=new["unmatched"] <= base["unmatched"],
                 complete=all(s["failures"] == 0 for s in result.values()))
    return dict(arms=result, gain=gain, wins=int((diff > 0).sum()),
                omission_min=float(loo.min()), gates=gates, passed=all(gates.values()))


def main():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = code_fingerprint(ROOT)
    meta = json.loads(pinned(META))
    blob = TABLE.read_bytes()
    cfg = yaml.safe_load(pinned(CONFIG))
    cfg.update(input=meta, local_sha256=hashlib.sha256(blob).hexdigest(), plan=PLAN)
    prov = collect(seed=cfg["seed"], config=cfg, entry_point=__file__,
                   dataset_version=meta["doi"]+"/"+meta["table_sha256"], repo_root=ROOT)
    if prov["git_dirty"]:
        raise ValueError("commit before fitting")
    rows = parse(blob, meta)
    kept, ledger = roster(rows, cfg)
    bins = blocks(kept, cfg)
    groups = geometry(kept, cfg)
    fits = evaluate(groups, bins, cfg)
    summary = summarize(fits, cfg)
    result = dict(table_rows=len(rows), origin=dict(Counter(r["Idfrom"].strip() for r in rows)),
                  ledger=ledger, blocks=bins, folds=fits, summary=summary)
    if code_fingerprint(ROOT) != before:
        raise ValueError("code changed")
    write_results(OUT, results=result, provenance=prov)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
