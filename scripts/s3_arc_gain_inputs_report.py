"""D-348. Contributions to the D-346 fitted gain difference."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_gain_inputs as G


def main():
    plan, jobs, seed = G.inputs()
    doc = G.D.read_results(G.PATH)
    if not doc["results"]["complete"] or G.D.B.D.archive(doc,G.__file__,seed) != plan:
        raise ValueError("wrong producer")
    tol = plan["meta"]["meta"]["base"]["config"]["localization"]
    rows = []
    for (((pair,_), parent), row) in zip(jobs,doc["results"]["rows"],strict=True):
        task,_,_,_,fine,_ = pair[1]
        g,s = row["galaxy"], row["stream"]
        if (g,s)!=(task[1]["galaxy"],task[3]) or (g,s)!=(parent["galaxy"],parent["stream"]):
            raise ValueError("pairing")
        for p,r,b in zip(parent["records"],row["records"],fine["records"],strict=True):
            if r["site"]!=p["site"] or r["site"]!=b["site"]:
                raise ValueError("site")
            total = np.asarray(p["terms"][G.F.NAMES.index("gain")])
            parts = np.asarray(r["parts"])
            np.testing.assert_allclose(parts.sum(0),total,atol=1e-7,rtol=1e-7)
            d = np.linalg.norm(np.asarray(b["grid"])-task[1]["position"],axis=1)
            if d[0]<=tol:
                j = d.argmin()
                x,y = parts[:,j]
                label = "tie" if abs(x)==abs(y) else ("bank" if abs(x)<abs(y) else "covariance")
                rows.append([g,"AB"[s],p["site"],x,y,total[j],label])
    print("# Why did the donor gain change?\n")
    print("D-348 · [Archive](../../results/p6/s3_arc_gain_inputs_v1.json) · "
          "[Parent](P6_arc_bank_factors.md) · [Method](../research/P6_arc_bank_error.md)\n")
    print("Nearest available trials at previously selected development sites. These signed contributions "
          "sum to the gain term alone. Positive values subtract from the paired score. "
          "The bank includes the exterior response. This is a diagnostic of the fitted model.\n")
    print("Galaxy | Stream | Site | Covariance | Bank | Gain | Largest absolute")
    print("---|---|---|---:|---:|---:|---")
    for row in rows:
        print(*row[:3],*(f"{v:.7f}" for v in row[3:-1]),row[-1],sep=" | ")
    print()
    for name in plan["gain_inputs"]:
        print(f"- {name} largest in {sum(r[-1]==name for r in rows)}/{len(rows)}.")


if __name__=="__main__":
    main()
