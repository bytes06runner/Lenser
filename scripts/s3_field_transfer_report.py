"""D-444. Show which centres can be checked through a matching filter."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_transfer as X

PIN = "0862b66f136216b6508bf098343fbcc481b3372f"


def read():
    c,d = X.D.verified(X.OUT,PIN)
    prev = X.R.read()
    if (c != dict(internal=X.R.PIN, visits=X.VISIT_PIN, ledger=X.V.PARENT)
            or d["qualified_ids"] or set(d["fields"]) != set(prev["fields"])):
        raise ValueError("changed scope")
    for k,r in d["fields"].items():
        for m,x in r.items():
            u = x["compatible"]
            if (x["strict"] != prev["fields"][k][m]["within_visit"]
                    or not 0 <= u["backup"] <= u["single"] <= x["strict"]
                    or not 0 <= u["paired"] <= min(x["paired_before_internal"], u["single"])):
                raise ValueError("coverage mismatch")
    return d


def report():
    fields = read()["fields"]
    print("# D-444 · Filter compatibility of later checks\n")
    print("[Method](../research/P6_field_transfer.md) · [Review](../audits/P6_field_transfer_review.md)"
          " · [Record](../../results/p6/s3_field_transfer_v1.json)\n")
    print("Each triple counts centres with a later frame / backup in a later set / a verified later visit pair. "
          "All require strict internal support at the same margin. Backup and a pair are separate tests. "
          "A centre is counted once in the union.\n")
    print("Field | Margin (arcsec) | Strict | F125W | F160W | Compatible union | F140W pair excluded")
    print("---|---:|---:|---:|---:|---:|---:")
    def triple(t):
        return " / ".join(str(t[j]) for j in ("single","backup","paired"))
    for k,r in fields.items():
        for m,x in r.items():
            print(k,m,x["strict"],triple(x["bands"]["F125W"]),triple(x["bands"]["F160W"]),
                  triple(x["compatible"]),x["other_band_pairs"],sep=" | ")
    print("\n## Sensitivity to individual later programmes\n")
    print("Remaining compatible single-frame centres after omitting each programme with a matching filter.\n")
    for k,r in fields.items():
        for m,x in r.items():
            print(f"- {k} at {m} arcsec · "+", ".join(
                f"without GO-{p} → {n}" for p,n in x["without_program"].items())+".")
    print("\nThese are footprint opportunities. No precision, position-error or identity claim.")


if __name__ == "__main__":
    report()
