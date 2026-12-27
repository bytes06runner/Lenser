"""D-441 follow-up. Confirm same-filter repeats against archived visit windows."""
from collections import defaultdict
import csv
from datetime import datetime
from itertools import combinations
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_exposures as E

F, T, A = E.F, E.T, E.A
PARENT = "2a6cb9f6e8abbb587b05053f684d3da801ea0410"
PIN = "dd6046d089e9279e81ccd8da31dc387b83c54837"
MANIFEST = ROOT / "data/manifests/stsci_visits_d441.json"
OUT = ROOT / "results/p6/s3_field_visit_check_v1.json"


def windows(html, program):
    if f"Visit Status Report for HST {program}" not in html:
        raise ValueError("wrong programme")
    result = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        cols = [re.sub("<[^>]+>", " ", s).strip() for s in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cols) < 7 or cols[1] != "Archived" or "WFC3/IR" not in cols[3]:
            continue
        key = (int(program), cols[0].lower())
        start, end = [datetime.strptime(t, "%b %d, %Y %H:%M:%S") for t in cols[5:7]]
        if key in result or end <= start:
            raise ValueError("ambiguous visit")
        result[key] = (start, end)
    if not result:
        raise ValueError("no visit windows")
    return result


def check_pairs(entries, data, points, times):
    groups = defaultdict(dict)
    missing = []
    size = len(points)
    for e in entries:
        root = e["root"]
        prog = e["program"]
        row = data[root]
        mask = E.inside(row["position_bounds"], points)
        if (int(row["proposal_id"]) != prog or row["energy_bandpassName"] != e["band"]
                or int(mask.sum()) != e["centres"] or E.instrument_check(row) != e["start_mjd"]):
            raise ValueError("ledger mismatch")
        if not mask.any():
            continue
        key = (prog, root[4:6])
        if key not in times:
            missing.append(root)
            continue
        a, b = times[key]
        epoch = datetime.combine(E.EPOCH, datetime.min.time())
        if not ((a-epoch).total_seconds()/86400 <= e["start_mjd"]
                < float(row["time_bounds_upper"]) <= (b-epoch).total_seconds()/86400):
            missing.append(root)
            continue
        groups[e["band"]].setdefault(key, np.zeros(size, bool))
        groups[e["band"]][key] |= mask

    by_band = {}
    supported = []
    included = set()
    for band, masks in sorted(groups.items()):
        for x, y in combinations(sorted(masks), 2):
            overlap = masks[x] & masks[y]
            if not overlap.any() or not (times[x][1] < times[y][0] or times[y][1] < times[x][0]):
                continue
            by_band.setdefault(band, np.zeros(size, bool))
            by_band[band] |= overlap
            supported.append((x,y,band,overlap))
            included.update((x,y))

    def union(exclude=None):
        keep = np.zeros(size, bool)
        for x,y,_,mask in supported:
            if exclude not in (x[0],y[0]):
                keep |= mask
        return int(keep.sum())

    return dict(verified=union(), by_band={b:int(m.sum()) for b,m in by_band.items()},
                without_program={str(p):union(p) for p in sorted({p for p,_ in included})},
                pairs=[dict(a=x,b=y,band=b,centres=int(m.sum())) for x,y,b,m in supported],
                visits=[dict(program=p, visit=v, start=times[p,v][0].isoformat(), end=times[p,v][1].isoformat())
                        for p,v in sorted(included)],
                outside_check=missing)


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    cfg, original = T.P.S.R.verified(E.OUT, PARENT)
    if cfg["manifest"] != F.digest(E.META) or original["qualified_ids"]:
        raise ValueError("different CADC input")
    meta = json.loads(T.pinned(E.META,E.PIN))["files"]
    reports = json.loads(T.pinned(MANIFEST,PIN))["reports"]
    prov = F.collect(seed=F.read_results(E.OUT)["provenance"]["seed"],
                     config=dict(parent=PARENT, manifest=F.digest(MANIFEST)),
                     dataset_version="STScI/HST/"+PIN, entry_point=__file__, repo_root=ROOT)
    times = {}
    for p,r in reports.items():
        times.update(windows("\n".join(T.read_table(E.RAW/r["name"],r["sha256"],r["size"])),p))
    c, d, photo = A.R.read()
    _, caps = T.P.S.R.verified(T.P.S.OUT, T.P.PIN)
    _, base = T.P.S.R.verified(F.OUT,T.P.S.R.PIN)
    _, prior = T.P.S.R.verified(A.OUT,E.J.A.PIN)
    fields = {}
    for name, table in c["tables"].items():
        rec = photo["files"][name]
        stat, ids = A.field(name, table, rec, c, d["counts"][name], base["candidate_radius_deg"],
                            caps["field_checks"][name]["center_deg"])
        if stat["roster_sha256"] != prior["fields"][name]["roster_sha256"]:
            raise ValueError("changed roster")
        phot = T.read_table(T.RAW/table["name"],rec["sha256"],rec["size"])
        points = A.unit_vectors([r[1:3] for r in T.rows(phot, table) if int(r[0]) in ids])
        key = name.lower()+".csv"
        raw = T.read_table(E.RAW/key,meta[key]["sha256"],meta[key]["size"])
        data = E.exposures(csv.DictReader(raw),cfg["selection"]["instrument"])
        fields[name] = check_pairs(original["fields"][name]["ledger"], data, points, times)
        print(name,{k:v for k,v in fields[name].items() if k not in ("pairs","visits","outside_check")},
              len(fields[name]["outside_check"]))
    if before != F.code_fingerprint(ROOT) or prov["git_dirty"]:
        raise ValueError("unclean producer")
    F.write_results(OUT,results=dict(fields=fields, qualified_ids=[],
                    transfer_bytes=sum(r["size"] for r in reports.values())),provenance=prov)


if __name__ == "__main__":
    run()
