"""D-345 endpoint checks and fixed donor screen."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_bank_split as M, s3_arc_bank_error_report as R


def main():
    plan, jobs, seed = M.inputs()
    doc = M.D.read_results(M.PATH)
    if not doc["results"]["complete"] or M.D.B.D.archive(doc,M.__file__,seed) != plan:
        raise ValueError("wrong producer")
    tol = plan["meta"]["meta"]["base"]["config"]["localization"]
    names = [*plan["arms"], plan["candidate"]]
    components = ("direct", "shot", "mask", "fit")
    groups, comparisons, detail = [], [], []
    for pair,row in zip(jobs,doc["results"]["rows"],strict=True):
        (task,_,_,_,x,c),(_,_,_,_,y,i) = pair[0],pair[1]
        g,s = row["galaxy"], row["stream"]
        if (g,s)!=(task[1]["galaxy"],task[3]):
            raise ValueError("changed pairing")
        errors = []
        for rec,u,v,a,b in zip(row["records"],x["records"],y["records"],c["records"],i["records"],strict=True):
            if any(r["site"]!=rec["site"] for r in (u,v,a,b)):
                raise ValueError("site")
            d = np.linalg.norm(np.asarray(u["grid"])-task[1]["position"],axis=1)
            for z,arm in zip((a,b),rec["pool"],strict=True):
                z["arms"]["pool"] = arm
            rows = np.stack([R.comparison({0:(a,u,d),1:(b,v,d)},name) for name in names])
            terms = rec["terms"]
            total = np.array(terms["change"])
            np.testing.assert_allclose(total,np.array(b["arms"]["high"]["prediction"])-a["arms"]["high"]["prediction"],atol=1e-7)
            np.testing.assert_allclose(total,np.sum([terms[k] for k in components],axis=0),atol=1e-7)
            errors.append(rows[:,0])
            near = d[0]<=tol
            base,pool = rows[0],rows[-1]
            comparisons.append([near,pool[1]<=base[1],pool[2]<base[2],pool[3]>=base[3],pool[4]>=base[4]])
            if near:
                j = int(d.argmin())
                info = [terms[name][j] for name in components]
                biggest = np.flatnonzero(abs(np.asarray(info))==np.max(np.abs(info)))
                largest = components[biggest[0]] if len(biggest)==1 else "tie"
                detail.append((g,"AB"[s],rec["site"],*info,total[j],largest))
        groups.append(np.mean(errors,axis=0))
    mse = np.asarray(groups)
    wins = (mse[:,-1:] < mse[:,:-1]).all(1)
    data = np.array(comparisons)
    near = data[data[:,0],2:]
    if not len(near):
        raise ValueError("missing nearby injections")
    def frac(x):
        return f"{x.sum()}/{x.size}"
    ok = wins.all() and data[:,1].all() and near.all()
    print("# What changed when the injected image was refitted?\n")
    print("D-345 · [Archive](../../results/p6/s3_arc_bank_split_v1.json) · "
          "[Method](../research/P6_arc_bank_error.md) · Reused development disks only.\n")
    print("Contributions to the change in the D-343 high-overlap correction at the nearest trial. "
          "A positive total reduces the paired score difference. Fit includes the changed templates, "
          "filters, variance and exterior prediction. Counterfactual combinations are diagnostic only.\n")
    print("Galaxy | Stream | Site | Direct | Shot change | Mask | Fit | Total | Largest absolute")
    print("---|---|---|---:|---:|---:|---:|---:|---")
    for line in detail:
        print(*line[:3], *(f"{v:.7f}" for v in line[3:-1]), line[-1], sep=" | ")
    print("\n## Use the entire pool instead of selecting donors\n")
    print(f"Screen **{'pass' if ok else 'fail'}**. Lower smooth contrast error than all prior alternatives "
          f"in {frac(wins)} groups. Against unchanged scores, control peak no higher in {frac(data[:,1])}, "
          f"winner closer in {frac(near[:,0])}, frozen response preserved in {frac(near[:,1])} "
          f"and refit change preserved in {frac(near[:,2])}.\n")
    print("Group | " + " | ".join(names))
    print("---|" + "|".join(["---:"]*len(names)))
    for row,err in zip(doc["results"]["rows"],groups,strict=True):
        print(row["galaxy"], "AB"[row["stream"]], "|", " | ".join(f"{v:.7f}" for v in err))


if __name__ == "__main__":
    main()
