"""D-444. Cross the same internal centres with compatible later visits."""
from collections import defaultdict
from pathlib import Path
import csv
import json
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_redundancy_report as R

B = R.B
D, F = B.D, B.F
E,V,T = D.E,D.V,D.T
VISIT_PIN = "b7bb610e77c443de109c70e037e6b50da7fe74d2"
OUT = ROOT / "results/p6/s3_field_transfer_v1.json"


def internal(visits, blocks, bands, n):
    by_period = defaultdict(lambda: np.zeros(n, bool))
    for (block,side,_),v in visits.items():
        if all(b in v for b in bands):
            by_period[block,side] |= np.logical_and.reduce([v[b]>=2 for b in bands])
    return D.union((by_period[q,0] & by_period[q,1] for q in blocks),n)


def compare(strict, bands, entries, pairs, omitted):
    """Keep a filter mismatch visible, never admit it as compatible."""
    n = len(strict)
    counts = defaultdict(lambda: np.zeros(n,int))
    trusted = defaultdict(lambda: np.zeros(n,bool))
    for e,mask in entries:
        key = e["program"], e["root"][4:6], e["band"]
        counts[key] += mask
        if e["root"] not in omitted:
            trusted[key] |= mask
    matched = defaultdict(lambda: np.zeros(n,bool))
    for p in pairs:
        b = p["band"]
        x,y = tuple(p["a"])+(b,), tuple(p["b"])+(b,)
        if x == y or x not in trusted or y not in trusted:
            raise ValueError("invalid external visit pair")
        matched[b] |= trusted[x] & trusted[y]

    def masks(filters, omit=None):
        rows = [v for (prog,visit,b),v in counts.items() if b in filters and prog != omit]
        single = D.union((v>0 for v in rows),n)
        backup = D.union((v>=2 for v in rows),n)
        repeat = D.union((v for b,v in matched.items() if b in filters),n)
        return dict(single=int((strict & single).sum()), backup=int((strict & backup).sum()),
                    paired=int((strict & repeat).sum()))

    prog = sorted({p for p,_,b in counts if b in bands})
    all_pairs = D.union(matched.values(),n)
    return dict(strict=int(strict.sum()), bands={b:masks([b]) for b in bands},
                compatible=masks(bands), other_band_pairs=int((strict & D.union(
                    (v for b,v in matched.items() if b not in bands),n)).sum()),
                paired_before_internal=int(all_pairs.sum()),
                without_program={str(p):masks(bands,p)["single"] for p in prog})


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    previous = R.read()
    c, later = D.verified(E.OUT,V.PARENT)
    v, checks = D.verified(V.OUT,VISIT_PIN)
    if v["parent"] != V.PARENT or checks["qualified_ids"] or later["qualified_ids"]:
        raise ValueError("changed external inputs")
    meta = json.loads(T.pinned(E.META,E.PIN))["files"]
    prov = F.collect(seed=F.read_results(B.OUT)["provenance"]["seed"],
                     config=dict(internal=R.PIN, visits=VISIT_PIN, ledger=V.PARENT),
                     dataset_version="CADC/HST/"+E.PIN, entry_point=__file__, repo_root=ROOT)
    fields = {}
    for name,cfg,coords,roots,edge,duration in B.inputs():
        n = len(coords)
        blocks = cfg["fields"][name]["blocks"]
        bands = cfg["bands"]
        key = name.lower()+".csv"
        rows = list(csv.DictReader(T.read_table(E.RAW/key,meta[key]["sha256"],meta[key]["size"])))
        data = E.exposures(rows,c["selection"]["instrument"])
        record = later["fields"][name]
        points = D.A.unit_vectors(coords)
        if E.audit(rows,points,c["selection"]) != record:
            raise ValueError("external replay mismatch")
        visit = checks["fields"][name]
        distances = {}
        for e in record["ledger"]:
            root = e["root"]
            if root[:8] in {k[:8] for k in roots} or e["program"] == cfg["fields"][name]["program"]:
                raise ValueError("parent reuse")
            distances[root] = D.clearance(data[root]["position_bounds"],points)
        fields[name] = {}
        for m in cfg["margins_arcsec"]:
            baseline = previous["fields"][name][str(m)]
            if B.match(roots,edge,duration,blocks,bands,m,n) != baseline:
                raise ValueError("internal replay mismatch")
            _,_,visits = B.masks_at(roots,edge,duration,m,n)
            strict = internal(visits,blocks,bands,n)
            entries = [(e,distances[e["root"]] >= m) for e in record["ledger"]]
            out = compare(strict,bands,entries,visit["pairs"],set(visit["outside_check"]))
            if (out["strict"] != baseline["within_visit"] or
                    (m == 0 and out["paired_before_internal"] != visit["verified"])):
                raise ValueError("changed repeat support")
            fields[name][str(m)] = out
            print(name,m,out)
    if before != F.code_fingerprint(ROOT) or prov["git_dirty"]:
        raise ValueError("dirty producer")
    F.write_results(OUT, results=dict(fields=fields,qualified_ids=[]),provenance=prov)


if __name__ == "__main__":
    run()
