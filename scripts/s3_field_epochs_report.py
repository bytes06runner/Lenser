"""D-442. Print the frozen epoch screen and worst pointing losses."""
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_epochs as D

PIN = "9609c4d41404eb6dfda97642817c2abb9e602774"


def read():
    c, d = D.verified(D.OUT, PIN)
    _, parent = D.verified(D.E.OUT,D.V.PARENT)
    if (c["parent"] != D.V.PARENT or c["protocol"] != D.F.digest(D.CONFIG)
            or c["metadata"] != D.F.digest(D.E.META) or d["qualified_ids"]
            or d["required"] != parent["required"] or set(d["fields"]) != set(parent["fields"])):
        raise ValueError("scope changed")
    for k,r in d["fields"].items():
        if r["roster"] != parent["fields"][k]["roster"] or r["exposures"] != len(r["roots"]):
            raise ValueError("changed input")
        for v in r["margins"].values():
            if not 0 <= v["both_bands"] <= v["any_band"] <= r["roster"]:
                raise ValueError("coverage mismatch")
    return d, parent


def report():
    d, parent = read()
    fields = d["fields"]
    total = lambda m,k: sum(r["margins"][m][k] for r in fields.values())
    old = sum(r["primary"]["same_band"] for r in parent["fields"].values())
    print("# D-442 · Paired internal observations\n")
    print("[Method](../research/P6_field_epochs.md) · [Review](../audits/P6_field_epochs_review.md)"
          " · [Complete visit losses and exposure roots](../../results/p6/s3_field_epochs_v1.json)\n")
    print(f"On the same {sum(r['roster'] for r in fields.values()):,} bright rows, "
          f"{total('0','any_band'):,} centres have internal same-filter overlap. "
          f"D-441 found {old} external repeat opportunities. The designs overlap and cannot be added. "
          f"The group requirement remains {d['required']}. No identities assigned.\n")
    print("Field | Margin (arcsec) | F125W | F160W | Either | Both in one block | Max lost | Worst visit(s)")
    print("---|---:|---:|---:|---:|---:|---:|---")
    for k,r in fields.items():
        for m,x in r["margins"].items():
            losses = x["loss_by_visit"]
            peak = max(losses.values())
            print(k,m,x["by_band"]["F125W"],x["by_band"]["F160W"],x["any_band"],x["both_bands"],
                  peak,", ".join(v.upper() for v,n in losses.items() if n==peak),sep=" | ")
    print("\nLoss counts previously covered centres after one visit is removed, using either band.\n")
    for m in next(iter(fields.values()))["margins"]:
        print(f"- {m} arcsec · {total(m,'any_band'):,} either, {total(m,'both_bands'):,} both.")
    print("\n## Within-block coverage\n")
    print("Block | Margin (arcsec) | Filter | Early | Late | Shared")
    print("---|---:|---|---:|---:|---:")
    for r in fields.values():
        for m,x in r["margins"].items():
            for block,bands in x["blocks"].items():
                for b,nums in bands.items():
                    print(block,m,b,*nums,sep=" | ")
    print("\n## Visit accounting\n")
    for k,r in fields.items():
        print(f"- {k} · {r['exposures']} retained exposures from {r['visits']} visits. "
              f"Excluded {len(r['excluded'])} failed exposures. Archived visits absent in the cone extract · "
              + (", ".join(r["absent"]).upper() or "none")+".")
        counts = Counter((x.get("F125W",0), x.get("F160W",0)) for x in r["per_visit"].values())
        for pair,n in counts.items():
            print(f"  - {n} visit(s) with F125W / F160W counts of {pair[0]} / {pair[1]}.")
    print("\nAbsence in the extract does not imply failure. Overlap only tests position on the sky.")


if __name__ == "__main__":
    report()
