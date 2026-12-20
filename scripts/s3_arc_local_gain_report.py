"""D-353. Compare local and global template protection on fixed apertures."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_local_gain as G, s3_arc_bank_error_report as R


def samples():
    plan,jobs,seed = G.inputs()
    doc = G.D.read_results(G.PATH)
    if not doc["results"]["complete"] or G.D.B.D.archive(doc,G.__file__,seed)!=plan:
        raise ValueError("wrong producer")
    pairs = {}
    for (((job,hard),soft),row) in zip(jobs,doc["results"]["rows"],strict=True):
        prior,fine = job
        ((((task,_),_),_),_),_ = prior
        for other in (hard,soft,fine):
            if any(row[k]!=other[k] for k in ("galaxy","stream","scene","digest")):
                raise ValueError("changed exposure")
        for z,h,s,b in zip(*(r["records"] for r in (row,hard,soft,fine)),strict=True):
            if any(z["site"]!=v["site"] for v in (h,s,b)) or set(z["arms"])!=set(G.ARMS):
                raise ValueError("changed site or arm")
            key = (row["galaxy"],row["stream"],z["site"])
            pair = pairs.setdefault(key,{})
            if row["scene"] in pair:
                raise ValueError("duplicate")
            d = np.linalg.norm(np.asarray(b["grid"])-task[1]["position"],axis=1)
            pair[row["scene"]] = (dict(arms={**h["arms"],**s["arms"],**z["arms"]}),b,d)
    return pairs,plan["meta"]["meta"]["base"]["config"]["localization"]


def summarize(pairs,tol):
    groups = sorted({k[:2] for k in pairs})
    near = np.array([pair[1][2][0]<=tol for pair in pairs.values()])
    if not near.any():
        raise ValueError("no near sites")
    names = ("none","self","high","soft_high",*G.ARMS)
    scores,errors = {},{}
    for k in names:
        v = np.array([R.comparison(pair,k) for pair in pairs.values()])
        scores[k] = v
        errors[k] = np.array([np.mean([r[0] for key,r in zip(pairs,v,strict=True) if key[:2]==g])
                              for g in groups])
    wins = np.all([errors["local_high"]<errors[k] for k in ("none","self","high","soft_high","local_low")],axis=0)
    return groups,near,scores,errors,wins


def main():
    pairs,tol = samples()
    groups,near,scores,errors,wins = summarize(pairs,tol)
    def checks(k):
        v,base = scores[k],scores["none"]
        return (v[:,1]<=base[:,1], v[near,2]<base[near,2], v[near,3]>=base[near,3],
                v[near,4]>=base[near,4])
    def frac(v):
        return f"{v.sum()}/{v.size}"
    passed = wins.all() and all(flag.all() for flag in checks("local_high"))
    print("# Local protection for small changes in halo position\n")
    print("D-353 · [Archive](../../results/p6/s3_arc_local_gain_v1.json) · "
          "[Method](../research/P6_arc_bank_error.md) · Selected development disks, not a blind search.\n")
    print(f"Local high-overlap screen **{'pass' if passed else 'fail'}**. Lower smooth contrast error than "
          f"each required alternative in {frac(wins)} groups. All counts below compare with unchanged "
          "scores. Peaks use every control disk. Other counts and median distances use nearby injections. "
          "Response comparisons use the trial nearest the simulated position.\n")
    print("Method | Control peak no higher | Closer | Frozen preserved | Refit preserved | Median distance (arcsec)")
    print("---|---:|---:|---:|---:|---:")
    for k in scores:
        flags = ["—"]*4 if k=="none" else list(map(frac,checks(k)))
        print(k,*flags,f"{np.median(scores[k][near,2]):.7f}",sep=" | ")
    print("\n## Smooth contrast error by galaxy and exposure\n")
    print("Group | "+" | ".join(scores))
    print("---|"+"|".join(["---:"]*len(scores)))
    for idx,(g,s) in enumerate(groups):
        print(g,"AB"[s],"|"," | ".join(f"{m[idx]:.7f}" for m in errors.values()))
    print("\n## Local high versus unchanged per nearby injection\n")
    print("Galaxy | Stream | Site | Unchanged distance | Local distance | Frozen change | Refit change")
    print("---|---|---|---:|---:|---:|---:")
    for j,(g,s,p) in enumerate(pairs):
        if near[j]:
            u,v = scores["none"][j],scores["local_high"][j]
            print(g,"AB"[s],p,*(f"{x:.7f}" for x in [u[2],v[2],*(v-u)[3:]]),sep=" | ")


if __name__=="__main__":
    main()
