"""D-443. Redundant internal overlap and duration balance, metadata only."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_epochs_report as R

D = R.D
F = D.F
OUT = ROOT / "results/p6/s3_field_redundancy_v1.json"


def masks_at(accepted, edge, duration, m, n):
    """Per-band period masks and the stricter, single-visit both-band masks."""
    counts = defaultdict(lambda: np.zeros(n, int))
    times = defaultdict(lambda: np.zeros(n))
    visits = defaultdict(lambda: defaultdict(lambda: np.zeros(n, int)))
    for root,(block,side,band,visit) in accepted.items():
        key = (block,side,band)
        if not np.isfinite(duration[root]) or duration[root] <= 0:
            raise ValueError("invalid duration")
        mask = edge[root] >= m
        counts[key] += mask
        times[key] += mask*duration[root]
        visits[block,side,visit][band] += mask
    return counts, times, visits


def match(accepted, edge, duration, blocks, bands, m, n):
    counts, times, visits = masks_at(accepted,edge,duration,m,n)
    single = {key:val >= 1 for key,val in counts.items()}
    backup = {key:val >= 2 for key,val in counts.items()}
    _,base,base_joint = D.pairs(single,blocks,bands,n)
    _,either,joint = D.pairs(backup,blocks,bands,n)
    by_band = {b:int(D.pairs(backup,blocks,[b],n)[1].sum()) for b in bands}
    strict = np.zeros(n,bool)
    balance = {}
    for block in blocks:
        period = []
        for side in (0,1):
            good = (np.logical_and.reduce([v[b] >= 2 for b in bands])
                    for (k,s,_),v in visits.items() if k == block and s == side)
            period.append(D.union(good,n))
        strict |= period[0] & period[1]
        both = D.pairs(backup,[block],bands,n)[2]
        ratios = {}
        for b in bands:
            x,y = [times[block,s,b][both] for s in (0,1)]
            ratios[b] = (np.quantile(np.minimum(x,y)/np.maximum(x,y), [0,.5,1]).tolist()
                         if x.size else None)
        balance[block] = dict(count=int(both.sum()), ratios=ratios)
    if np.any((strict & ~joint) | (joint & ~either) | (either & ~base)):
        raise ValueError("inconsistent coverage")
    return dict(once=int(base.sum()), once_joint=int(base_joint.sum()),
                any_band=int(either.sum()), both_bands=int(joint.sum()),
                within_visit=int(strict.sum()), by_band=by_band, balance=balance)


def inputs():
    prev, _ = R.read()
    for name,cfg,rows,coords in D.source_inputs():
        old = prev["fields"][name]
        if F.read_results(D.OUT)["results"]["fields"][name] != old:
            raise ValueError("changed baseline")
        if D.json.loads(D.json.dumps(D.audit(rows,name,cfg,coords))) != old:
            raise ValueError("epoch replay failed")
        accepted, _, _, edge = D.frame_data(rows,name,cfg,coords)
        duration = {r:float(rows[r]["time_exposure"]) for r in accepted}
        yield name,cfg,coords,accepted,edge,duration


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    prev, _ = R.read()
    prov = F.collect(seed=F.read_results(D.OUT)["provenance"]["seed"],
                     config=dict(parent=R.PIN, protocol=F.digest(D.CONFIG), minimum_exposures=2),
                     dataset_version="CADC/HST/"+D.E.PIN, entry_point=__file__, repo_root=ROOT)
    fields = {}
    for name,cfg,coords,accepted,edge,duration in inputs():
        fields[name] = {}
        for m in cfg["margins_arcsec"]:
            x = match(accepted,edge,duration,cfg["fields"][name]["blocks"],cfg["bands"],m,len(coords))
            old = prev["fields"][name]["margins"][str(m)]
            if (x["once"],x["once_joint"]) != (old["any_band"], old["both_bands"]):
                raise ValueError("changed geometry")
            fields[name][str(m)] = x
            print(name,m,{k:v for k,v in x.items() if k!="balance"})
    if before != F.code_fingerprint(ROOT) or prov["git_dirty"]:
        raise ValueError("dirty producer")
    F.write_results(OUT,results=dict(fields=fields,required=prev["required"],qualified_ids=[]),provenance=prov)


if __name__ == "__main__":
    run()
