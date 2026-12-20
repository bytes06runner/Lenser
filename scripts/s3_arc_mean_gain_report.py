"""D-349. Compare partial and hard protection at exactly the same development sites."""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_mean_gain as G, s3_arc_bank_error_report as R


def samples():
    plan, jobs, seed = G.inputs()
    doc = G.D.read_results(G.PATH)
    if not doc["results"]["complete"] or G.D.B.D.archive(doc,G.__file__,seed)!=plan:
        raise ValueError("changed producer")
    pairs = {}
    for ((job,parent),row) in zip(jobs,doc["results"]["rows"],strict=True):
        prior,fine = job
        ((((task,_),_),_),_),_ = prior
        for prev in (parent,fine):
            if any(row[k]!=prev[k] for k in ("galaxy","stream","scene","digest")):
                raise ValueError("changed exposure")
        for z,ref,base in zip(row["records"],parent["records"],fine["records"],strict=True):
            if z["site"]!=ref["site"] or z["site"]!=base["site"] or set(z["arms"])!=set(G.ARMS):
                raise ValueError("changed methods")
            group = (row["galaxy"],row["stream"],z["site"])
            pair = pairs.setdefault(group,{})
            if row["scene"] in pair:
                raise ValueError("duplicate")
            distance = np.linalg.norm(np.asarray(base["grid"])-task[1]["position"],axis=1)
            pair[row["scene"]] = (dict(arms={**ref["arms"],**z["arms"]}),base,distance)
    return pairs, plan["meta"]["meta"]["base"]["config"]["localization"]


def main():
    pairs,tol = samples()
    methods = ("none","self","low","high",*G.ARMS)
    groups = sorted({key[:2] for key in pairs})
    near = np.array([pair[1][2][0]<=tol for pair in pairs.values()])
    if not near.any():
        raise ValueError("no near cases")
    values = {}
    error = {}
    for method in methods:
        v = np.array([R.comparison(pair,method) for pair in pairs.values()])
        values[method] = v
        error[method] = np.array([np.mean([x[0] for k,x in zip(pairs,v,strict=True) if k[:2]==g]) for g in groups])
    def counts(mask):
        return f"{mask.sum()}/{mask.size}"
    def checks(name):
        v,orig = values[name],values["none"]
        return (v[:,1]<=orig[:,1], v[near,2]<orig[near,2], v[near,3]>=orig[near,3],
                v[near,4]>=orig[near,4])
    wins = np.all([error["soft_high"]<error[k] for k in ("none","self","low","soft_low","high")],axis=0)
    passed = wins.all() and all(b.all() for b in checks("soft_high"))
    print("# Does partial protection preserve the injected halo?\n")
    print("D-349 · [Archive](../../results/p6/s3_arc_mean_gain_v1.json) · "
          "[Method](../research/P6_arc_bank_error.md) · [Hard constraint](P6_arc_bank_error.md)\n")
    print(f"Soft high-overlap screen **{'pass' if passed else 'fail'}**. Control contrast error below "
          f"all required alternatives in {counts(wins)} groups. Simulated development diagnostics only.\n")
    print("All counts compare with no correction. Control peaks cover every disk. Position, frozen signed "
          "response and paired change after refit cover near injections only. Absolute drift is the median "
          "absolute change of the correction at the nearest trial, in score units. Template loss is the "
          "median across images and disks of removed power divided by modeled target power. "
          "The hard arm rejects the modeled bank algebraically.\n")
    print("Method | Lower error | Peak no higher | Closer | Frozen preserved | Refit preserved | Absolute drift | Template loss")
    print("---|---:|---:|---:|---:|---:|---:|---:")
    for arm in ("high", *G.ARMS):
        drift = abs(values[arm][near,4]-values["none"][near,4])
        fraction = "—"
        if arm in G.ARMS:
            z = [a["arms"][arm] for p in pairs.values() for a,_,_ in p.values()]
            fraction = f"{np.median([r['removed_power']/r['target_power'] for r in z]):.5g}"
        print(arm,counts(error[arm]<error["none"]),*map(counts,checks(arm)),
              f"{np.median(drift):.7f}",fraction,sep=" | ")
    print("\n## Mean squared error of smooth control score differences\n")
    print("Group | "+" | ".join(methods))
    print("---|"+"|".join(["---:"]*len(methods)))
    for idx,(g,s) in enumerate(groups):
        print(g,"AB"[s],"|"," | ".join(f"{error[k][idx]:.7f}" for k in methods))
    print("\n## Near sites\n")
    print("Galaxy | Stream | Disk | Method | Control peak | Distance in arcsec | Frozen | Paired change")
    print("---|---|---|---|---:|---:|---:|---:")
    for j,(g,s,site) in enumerate(pairs):
        if near[j]:
            for k in ("none","high","soft_high"):
                print(g,"AB"[s],site,k,*(f"{x:.7f}" for x in values[k][j,1:]),sep=" | ")


if __name__=="__main__":
    main()
