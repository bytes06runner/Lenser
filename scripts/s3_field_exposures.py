"""D-441. Offline, per-exposure audit of new WFC3/IR footprint opportunities."""
from collections import defaultdict
import csv
from datetime import date
import json
from pathlib import Path
import re
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_positions_report as R

J = R.J
T, F, A = J.T, J.F, J.A.A
PIN = "3649deeb6a94366dbc9a3fd424677ec6c144c998"
CONFIG = ROOT / "configs/p6_s3_field_exposures_v1.yaml"
META = ROOT / "data/manifests/cadc_hst_d441.json"
RAW = ROOT / "data/raw/cadc_hst_d441"
OUT = ROOT / "results/p6/s3_field_exposures_v1.json"
EPOCH = date(1858, 11, 17)


def inside(poly, points):
    """Convex small sky quadrilateral. Test inward great-circle half spaces."""
    words = poly.split()
    if len(words) != 9 or words[0] != "polygon":
        raise ValueError("expected quadrilateral")
    angles = np.asarray(words[1:], float).reshape(4, 2)
    if (not np.isfinite(angles).all() or np.any(abs(angles[:, 1]) > 90)
            or np.any((angles[:, 0] < 0) | (angles[:, 0] >= 360))):
        raise ValueError("invalid corners")
    v = A.unit_vectors(angles)
    normal = np.cross(v, np.roll(v, -1, axis=0))
    norm = np.linalg.norm(normal, axis=1)
    if np.any(norm == 0) or np.min(v @ v.T) <= 0:
        raise ValueError("degenerate footprint")
    normal /= norm[:, None]
    side = normal @ v.mean(axis=0)
    if not (np.all(side > 0) or np.all(side < 0)):
        raise ValueError("inconsistent winding")
    normal *= np.sign(side[:, None])
    tol = 1e-11
    if np.any(v @ normal.T < -tol):
        raise ValueError("non-convex footprint")
    return (points @ normal.T >= -tol).all(axis=1)


def exposures(rows, instrument):
    """Pair each calibrated record with its raw counterpart, never count products."""
    pairs = defaultdict(dict)
    for r in rows:
        key = r["observationID"]
        if (r["instrument_name"] != instrument or r["algorithm_name"] != "exposure"
                or not re.fullmatch(r"i[a-z0-9]{7}[a-z]", key)
                or not r["productID"].startswith(key + "-")):
            raise ValueError("wrong exposure metadata")
        typ = r["productID"][len(key)+1:]
        if typ not in ("RAW_STANDARD", "CALIBRATED", "PRODUCT") or typ in pairs[key]:
            raise ValueError("unexpected or duplicate product")
        pairs[key][typ] = {k: v for k, v in r.items() if k != "productID"}
    out = {}
    for key, pair in pairs.items():
        if "CALIBRATED" not in pair or pair["CALIBRATED"] != pair.get("RAW_STANDARD"):
            raise ValueError("missing or inconsistent raw exposure")
        out[key] = pair["CALIBRATED"]
    if not out:
        raise ValueError("empty exposure inventory")
    return out


def instrument_check(r):
    kw = dict(k.split("=", 1) for k in r["instrument_keywords"].split("|"))
    start, end, seconds = (float(r[k]) for k in ("time_bounds_lower", "time_bounds_upper", "time_exposure"))
    if (not np.isfinite([start, end, seconds]).all() or not (0 < start < end and seconds > 0)
            or r["quality_flag"] or r["requirements_flag"]
            or kw["OBSTYPE"] != "IMAGING" or kw["DETECTOR"] != "IR"
            or kw["FILTER"] != r["energy_bandpassName"]
            or [start, end, seconds] != [float(kw[k]) for k in ("EXPSTART", "EXPEND", "EXPTIME")]):
        raise ValueError("inconsistent imaging exposure")
    return start


def coverage(entries, size):
    sets = {}
    bands = defaultdict(set)
    for e, mask in entries:
        group = (e["program"], e["root"][:6])
        sets.setdefault(group, np.zeros(size, bool))
        sets[group] |= mask
        bands[e["band"]].add(group)
    count = sum(sets.values(), np.zeros(size, int))
    same = np.zeros(size, bool)
    for band, groups in bands.items():
        by_set = {g: np.zeros(size, bool) for g in groups}
        for e, mask in entries:
            if e["band"] == band:
                by_set[e["program"], e["root"][:6]] |= mask
        same |= sum(by_set.values()) >= 2
    return dict(exposures=len(entries), sets=len(sets), covered=int((count > 0).sum()),
                repeated=int((count >= 2).sum()), same_band=int(same.sum()))


def audit(rows, points, cfg):
    all_rows = exposures(rows, cfg["instrument"])
    parents = {p for m in cfg["parents"].values() for ids in m.values() for p in ids}
    bands = {b for m in cfg["parents"].values() for b in m}
    since = (date(cfg["publication_year"] + 1, 1, 1) - EPOCH).days
    primary, generous, veto = [], [], []
    for key, r in sorted(all_rows.items()):
        band = r["energy_bandpassName"]
        if band not in bands:
            continue
        start = instrument_check(r)
        program = int(r["proposal_id"])
        if program in parents:
            veto.append(key)
            continue
        mask = inside(r["position_bounds"], points)
        entry = dict(root=key, program=program, band=band, start_mjd=start, centres=int(mask.sum()))
        generous.append((entry, mask))
        if start >= since:
            primary.append((entry, mask))
    return dict(records=len(rows), unique=len(all_rows), parent_veto=len(veto), roster=len(points),
                primary=coverage(primary, len(points)), all_dates=coverage(generous, len(points)),
                ledger=[e for e, _ in primary])


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    cfg = yaml.safe_load(T.pinned(CONFIG, PIN))
    meta = json.loads(T.pinned(META, PIN))
    previous, positions = T.P.S.R.verified(J.OUT, R.PIN)
    _, prior = T.P.S.R.verified(A.OUT, J.A.PIN)
    c, d, photo = A.R.read()
    _, caps = T.P.S.R.verified(T.P.S.OUT, T.P.PIN)
    _, base = T.P.S.R.verified(F.OUT, T.P.S.R.PIN)
    if (positions["qualified_ids"] or previous["parent"] != J.A.PIN
            or set(cfg["parents"]) != set(c["tables"])):
        raise ValueError("scope changed")
    prov = F.collect(seed=F.read_results(J.OUT)["provenance"]["seed"],
                     config=dict(parent=R.PIN, manifest=F.digest(META), protocol=F.digest(CONFIG),
                                 roster=F.digest(A.OUT), selection=cfg),
                     dataset_version="CADC/HST/"+PIN, entry_point=__file__, repo_root=ROOT)
    files = meta["files"]
    tables = {k: T.read_table(RAW/k, rec["sha256"], rec["size"]) for k, rec in files.items()}
    fields = {}
    for name, table in c["tables"].items():
        rec = photo["files"][name]
        stat, ids = A.field(name, table, rec, c, d["counts"][name], base["candidate_radius_deg"],
                            caps["field_checks"][name]["center_deg"])
        if stat["roster_sha256"] != prior["fields"][name]["roster_sha256"]:
            raise ValueError("changed source roster")
        phot = T.read_table(T.RAW/table["name"], rec["sha256"], rec["size"])
        points = A.unit_vectors([r[1:3] for r in T.rows(phot, table) if int(r[0]) in ids])
        key = name.lower()+".csv"
        rows = list(csv.DictReader(tables[key]))
        check = "totals"+name[0]
        if (tables[check] != ["nrows", str(len(rows))] or len(rows) >= meta["parameters"]["MAXREC"]
                or files[check]["query"].split(" FROM ")[1] != files[key]["query"].split(" FROM ")[1]):
            raise ValueError("incomplete inventory")
        fields[name] = audit(rows, points, cfg)
    result = dict(fields=fields, required=prior["required"], qualified_ids=[],
                  transfer_bytes=sum(r["size"] for r in files.values()))
    if before != F.code_fingerprint(ROOT) or prov["git_dirty"]:
        raise ValueError("unclean producer")
    F.write_results(OUT, results=result, provenance=prov)
    for name, row in fields.items():
        print(name, {k:v for k,v in row.items() if k != "ledger"})


if __name__ == "__main__":
    run()
