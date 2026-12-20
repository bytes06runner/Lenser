"""D-346. Verify each change against D-345 before restricting to nearby sites."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_bank_factors as F


def main():
    plan, jobs, seed = F.inputs()
    doc = F.D.read_results(F.PATH)
    if not doc["results"]["complete"] or F.D.B.D.archive(doc,F.__file__,seed) != plan:
        raise ValueError("wrong run")
    tol = plan["meta"]["meta"]["base"]["config"]["localization"]
    rows = []
    for (pair, parent), row in zip(jobs,doc["results"]["rows"],strict=True):
        task,_,_,_,fine,_ = pair[1]
        g,s = row["galaxy"], row["stream"]
        if (g,s) != (task[1]["galaxy"],task[3]) or (g,s) != (parent["galaxy"],parent["stream"]):
            raise ValueError("changed pair")
        for z,r,b in zip(row["records"], parent["records"], fine["records"], strict=True):
            if z["site"] != r["site"] or z["site"] != b["site"]:
                raise ValueError("changed site")
            a = np.array(z["terms"])
            total = np.array(r["terms"]["fit"])
            np.testing.assert_allclose(a.sum(0),total,rtol=1e-7,atol=1e-7)
            d = np.linalg.norm(np.asarray(b["grid"])-task[1]["position"],axis=1)
            if d[0] <= tol:
                j = d.argmin()
                largest = np.flatnonzero(np.abs(a[:,j]) == np.abs(a[:,j]).max())
                label = F.NAMES[largest[0]] if len(largest)==1 else "tie"
                rows.append([g,"AB"[s],z["site"],*a[:,j],total[j],label])
    print("# Which part of the fitted correction moved?\n")
    print("D-346 · [Archive](../../results/p6/s3_arc_bank_factors_v1.json) · "
          "[Method](../research/P6_arc_bank_error.md) · [Parent split](P6_arc_bank_split.md)\n")
    print("At the nearest trial on previously selected near disks. Signed contributions to the change in "
          "the subtracted score, averaged over replacement orders and masks. Only the fit term of the "
          "parent split is shown. A positive change lowers the paired score. No causal inference.\n")
    print("Galaxy | Stream | Site | Filter | Gain | Exterior | Fit | Largest absolute")
    print("---|---|---|---:|---:|---:|---:|---")
    for r in rows:
        print(*r[:3],*(f"{v:.7f}" for v in r[3:-1]),r[-1],sep=" | ")
    print()
    for name in F.NAMES:
        print(f"- {name} largest in {sum(r[-1]==name for r in rows)}/{len(rows)}.")


if __name__ == "__main__":
    main()
