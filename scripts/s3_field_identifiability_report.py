"""D-445. Print design results from the exact archive."""
from pathlib import Path
import sys
import json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_identifiability as I

PIN = "aa82dfc13d3f937d40407cea21a59bb02ed18c83"


def report():
    c,d = I.R.X.D.verified(I.OUT,PIN)
    I.R.read()
    if (c["parent"] != I.R.PIN or c["order"] != list(I.NAMES) or d["qualified_ids"]
            or d["designs"] != json.loads(json.dumps(I.study()))):
        raise ValueError("changed design")
    print("# D-445 · What can repeated positions tell us?\n")
    print("[Derivation](../research/P6_field_identifiability.md) · [Review](../audits/P6_field_identifiability_review.md)"
          " · [Exact operators](../../results/p6/s3_field_identifiability_v1.json)\n")
    print("Design mathematics only. Order from left to right · "+", ".join(c["order"])+". "
          "Internal allows only early–late covariance. Within pairs also allows covariance between the later visits. "
          "Nullity counts unresolved parameter directions.\n")
    print("Measurements | Error model | Unknowns | Rank | Nullity | Individual variances identifiable")
    print("---:|---|---:|---:|---:|---")
    for n,models in d["designs"].items():
        for k,x in models.items():
            names = [c["order"][i] for i in x["identified"]]
            print(n,k,x["unknowns"],x["rank"],x["nullity"],", ".join(names) or "none",sep=" | ")
    print("\nFor the within-pairs case, increase both internal variances and their covariance by a "
          "small common amount. Decrease both later variances and their covariance by that same amount. "
          "Every difference variance stays fixed. No observed position or halo scores entered this analysis.")


if __name__ == "__main__":
    report()
