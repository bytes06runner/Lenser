"""D-442. Screen disjoint CANDELS epochs using frozen metadata only."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_visit_check as V

E, F, T, A = V.E, V.F, V.T, V.A
verified = T.P.S.R.verified
PIN = "0cfe2b3b31461f5c66e6efb0dba7f5f1f0945d30"
CONFIG = ROOT / "configs/p6_s3_field_epochs_v1.yaml"
OUT = ROOT / "results/p6/s3_field_epochs_v1.json"


def source_inputs():
    cfg = yaml.safe_load(T.pinned(CONFIG, PIN))
    previous, earlier = verified(E.OUT, V.PARENT)
    _, prior = verified(A.OUT, E.J.A.PIN)
    c, d, photo = A.R.read()
    _, caps = verified(T.P.S.OUT, T.P.PIN)
    _, base = verified(F.OUT, T.P.S.R.PIN)
    meta = json.loads(T.pinned(E.META, E.PIN))["files"]
    if (previous["manifest"] != F.digest(E.META) or previous["roster"] != F.digest(A.OUT)
            or earlier["qualified_ids"] or set(cfg["fields"]) != set(c["tables"])):
        raise ValueError("changed scope")
    for name, table in c["tables"].items():
        rec = photo["files"][name]
        stat, ids = A.field(name, table, rec, c, d["counts"][name], base["candidate_radius_deg"],
                            caps["field_checks"][name]["center_deg"])
        if stat["roster_sha256"] != prior["fields"][name]["roster_sha256"]:
            raise ValueError("changed roster")
        lines = T.read_table(T.RAW/table["name"], rec["sha256"], rec["size"])
        coords = np.array([r[1:3] for r in T.rows(lines, table) if int(r[0]) in ids])
        key = name.lower()+".csv"
        raw = T.read_table(E.RAW/key, meta[key]["sha256"], meta[key]["size"])
        rows = E.exposures(csv.DictReader(raw), previous["selection"]["instrument"])
        if len(rows) != earlier["fields"][name]["unique"] or len(coords) != len(ids):
            raise ValueError("inventory mismatch")
        yield name, cfg, rows, coords


def schedule(rows, name, cfg):
    rule = cfg["fields"][name]
    expected = {}
    for block, dates in rule["blocks"].items():
        half = (dates[1] - dates[0]) * cfg["window_fraction"]
        if not 0 < 2 * half < dates[1] - dates[0]:
            raise ValueError("invalid epoch separation")
        for side, mean in enumerate(dates):
            for visit in cfg["sets"][block][side].split():
                if visit in expected or visit in rule["failed"]:
                    raise ValueError("ambiguous visit")
                expected[visit] = (block, side, mean-half, mean+half)
    accepted, rejected, by_visit, stems = {}, [], defaultdict(list), set()
    for root, row in sorted(rows.items()):
        if int(row["proposal_id"]) != rule["program"]:
            continue
        visit = root[4:6]
        if visit in rule["failed"]:
            rejected.append(root)
            continue
        if (visit not in expected or root[:8] in stems or row["energy_bandpassName"] not in cfg["bands"]):
            raise ValueError("unexpected visit, repeated exposure or filter")
        stems.add(root[:8])
        block, side, lo, hi = expected[visit]
        start = E.instrument_check(row)
        end = float(row["time_bounds_upper"])
        if not lo <= start < end <= hi:
            raise ValueError("exposure outside locked window")
        accepted[root] = (block, side, row["energy_bandpassName"], visit)
        by_visit[visit].append(root)
    if (set(by_visit) != set(expected) or {r[4:6] for r in rejected} != set(rule["failed"])
            or not set(rule["replacements"].values()) <= set(by_visit)):
        raise ValueError("incomplete visit inventory")
    return accepted, rejected, by_visit


def clearance(poly, points):
    """Minimum signed great-circle edge distance, arcseconds."""
    baseline = E.inside(poly, points)
    v = A.unit_vectors(np.array(poly.split()[1:], float).reshape(4,2))
    normals = np.cross(v, np.roll(v, -1, axis=0))
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    normals *= np.sign(normals @ v.mean(axis=0))[:, None]
    dist = np.min(points @ normals.T, axis=1)
    if not np.array_equal(baseline, dist >= -1e-11):
        raise ValueError("inconsistent geometry")
    return 3600*np.rad2deg(np.arcsin(np.clip(dist, -1, 1)))


def union(masks, n):
    result = np.zeros(n, bool)
    for m in masks:
        result |= m
    return result


def pairs(masks, blocks, bands, n):
    """Match within block and band before union, retaining joint-band overlap."""
    by_block, any_band, both_bands = {}, [], []
    for block in blocks:
        records, joint = {}, []
        for band in bands:
            x,y = [masks.get((block, s, band), np.zeros(n,bool)) for s in (0,1)]
            hit = x & y
            joint.append(hit)
            records[band] = [int(a.sum()) for a in (x, y, hit)]
        any_band.append(union(joint,n))
        both_bands.append(np.logical_and.reduce(joint))
        by_block[block] = records
    return by_block, union(any_band,n), union(both_bands,n)


def frame_data(rows, name, cfg, coords):
    accepted, rejected, visits = schedule(rows,name,cfg)
    points = A.unit_vectors(coords)
    edge = {r: clearance(rows[r]["position_bounds"],points) for r in accepted}
    return accepted, rejected, visits, edge


def audit(rows, name, cfg, coords):
    accepted, rejected, visits, edge = frame_data(rows,name,cfg,coords)
    bands = cfg["bands"]
    blocks = cfg["fields"][name]["blocks"]
    n = len(coords)
    margins = {}
    for m in cfg["margins_arcsec"]:
        count = defaultdict(lambda: np.zeros(n, int))
        for root, (block, side, band, _) in accepted.items():
            count[block,side,band] += edge[root] >= m
        masks = {k:a>0 for k,a in count.items()}
        details, single, both = pairs(masks, blocks, bands, n)
        drops = {}
        for v, roots in visits.items():
            adjusted = dict(masks)
            for k in {accepted[r][:3] for r in roots}:
                lost = sum(edge[r]>=m for r in roots if accepted[r][:3]==k)
                adjusted[k] = count[k] > lost
            _, retained, _ = pairs(adjusted, blocks, bands, n)
            drops[v] = int((single & ~retained).sum())
        per_band = {b:int(pairs(masks, blocks,[b],n)[1].sum()) for b in bands}
        margins[str(m)] = dict(blocks=details, by_band=per_band, any_band=int(single.sum()),
                               both_bands=int(both.sum()), loss_by_visit=drops)
    return dict(roster=n, visits=len(visits), exposures=len(accepted), excluded=rejected,
                absent=cfg["absent_in_extract"][name], roots=accepted,
                per_visit={v:dict(Counter(accepted[r][2] for r in rs)) for v,rs in visits.items()},
                margins=margins)


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    _, prev = verified(E.OUT,V.PARENT)
    prov = F.collect(seed=F.read_results(E.OUT)["provenance"]["seed"],
                     config=dict(parent=V.PARENT, protocol=F.digest(CONFIG), metadata=F.digest(E.META)),
                     dataset_version="CADC/HST/"+E.PIN, entry_point=__file__, repo_root=ROOT)
    fields = {}
    for name, cfg, rows, coords in source_inputs():
        out = fields[name] = audit(rows,name,cfg,coords)
        print(name, out["visits"], out["exposures"])
        for m, d in out["margins"].items():
            print(m,{k:v for k,v in d.items() if k!="loss_by_visit"}, max(d["loss_by_visit"].values()))
    if prov["git_dirty"] or before != F.code_fingerprint(ROOT):
        raise ValueError("dirty producer")
    F.write_results(OUT, results=dict(fields=fields, required=prev["required"], qualified_ids=[]),
                    provenance=prov)


if __name__ == "__main__":
    run()
