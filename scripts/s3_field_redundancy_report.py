"""D-443. Report frame redundancy separately from exposure duration."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_redundancy as B

PIN = "5a696fe951c631ca858ee3a74f082d1dec8e0efb"


def read():
    c,d = B.D.verified(B.OUT, PIN)
    old,_ = B.R.read()
    if (c["parent"] != B.R.PIN or c["protocol"] != B.F.digest(B.D.CONFIG)
            or c["minimum_exposures"] != 2 or d["qualified_ids"] or d["required"] != old["required"]
            or d["fields"].keys() != old["fields"].keys()):
        raise ValueError("changed scope")
    for k,field in d["fields"].items():
        for m,x in field.items():
            prev = old["fields"][k]["margins"][m]
            if not (x["once"] == prev["any_band"] and x["once_joint"] == prev["both_bands"]
                    and 0 <= x["within_visit"] <= x["both_bands"] <= x["any_band"] <= x["once"]):
                raise ValueError("baseline mismatch")
    return d


def report():
    d = read()
    fields = d["fields"]
    print("# D-443 · Does overlap survive a missing frame?\n")
    print("[Method](../research/P6_field_redundancy.md) · [Review](../audits/P6_field_redundancy_review.md)"
          " · [Archive](../../results/p6/s3_field_redundancy_v1.json)\n")
    print("Backup requires at least two distinct frames in each period in the same band. "
          "Strict requires both filters with backups in one visit per period, in the same block. "
          "The margin is inward from each frame edge.\n")
    print("Field | Margin (arcsec) | D-442 either | F125W backup | F160W backup | Either | Both | Strict")
    print("---|---:|---:|---:|---:|---:|---:|---:")
    for k,r in fields.items():
        for m,x in r.items():
            print(k,m,x["once"],x["by_band"]["F125W"],x["by_band"]["F160W"],x["any_band"],
                  x["both_bands"],x["within_visit"],sep=" | ")
    print()
    for m in next(iter(fields.values())):
        total = lambda key: sum(r[m][key] for r in fields.values())
        print(f"- {m} arcsec · {total('any_band'):,} either, {total('both_bands'):,} both, "
              f"{total('within_visit'):,} strict.")
    print(f"\nThe study needs {d['required']} eligible groups. Counts here describe geometric "
          "opportunities only. No identities qualified.\n")
    print("## Exposure balance on joint support before the strict visit check\n")
    print("Shorter / longer period exposure time. Each filter gives minimum, median and maximum. "
          "An object can appear in overlapping blocks. Do not sum counts across blocks.\n")
    print("Block | Margin (arcsec) | Centres | F125W | F160W")
    print("---|---:|---:|---|---")
    for field in fields.values():
        for m,x in field.items():
            for b,r in x["balance"].items():
                def ratio(k):
                    return " / ".join(f"{t:.6f}" for t in r["ratios"][k]) if r["ratios"][k] else "N/A"
                print(b,m,r["count"],ratio("F125W"),ratio("F160W"),sep=" | ")


if __name__ == "__main__":
    report()
