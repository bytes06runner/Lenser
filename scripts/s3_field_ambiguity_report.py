"""D-438. Catalogue flags and angular distances without inferring identities."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_ambiguity as A

PIN = "1e8156dab3c8b9500a40142297346715adc705b8"


def report():
    c, d = A.T.P.S.R.verified(A.OUT, PIN)
    _, old, _ = A.R.read()
    if (c["photometry_sha256"] != A.F.digest(A.T.OUT)
            or d["bright"] != old["upper_bound"] or d["required"] != old["design"]["required"]
            or d["qualified_ids"] or d["matching_radius_arcsec"] is not None):
        raise ValueError("changed scope")
    fields = d["fields"]
    for name, row in fields.items():
        if sum(row["histogram"].values()) != old["counts"][name]["bright"]:
            raise ValueError("changed sample")
        for bit, total in row["warnings"].items():
            if total != sum(n for k,n in row["histogram"].items() if int(bit) & int(k)):
                raise ValueError("wrong bit totals")
    print("# D-438 · Catalogue ambiguity and crowding\n")
    print("[Method](../research/P6_field_ambiguity.md) · [Independent review](../audits/P6_field_ambiguity_review.md)\n")
    print(f"{d['bright']} possible sources. Restricting to zero flags would leave {d['unflagged']}, "
          f"{d['required']-d['unflagged']} below the required {d['required']} even before shape checks. "
          "This is an illustrative restriction only. No identities assigned.\n")
    print("## Extraction diagnostics\n")
    for key, values, label in (
        ("histogram", sorted({int(k) for r in fields.values() for k in r["histogram"]}), "Value"),
        ("warnings", c["bits"], "Bit")):
        print(label, *fields, "Total", sep=" | ")
        print(*(["---"]+["---:"]*(len(fields)+1)), sep=" | ")
        for value in values:
            counts = [r[key].get(str(value),0) for r in fields.values()]
            print(value, *counts, sum(counts), sep=" | ")
        print()
    print("Values are disjoint. Bits overlap. Bit 1 warns about affected apertures, "
          "bit 2 marks deblending and bit 16 signals incomplete or corrupted aperture data. "
          "A deblended entry is not necessarily a duplicate.\n")
    print("## Distances in arcseconds\n")
    print("Field", "Distance", *(f"{x:.0%}" for x in c["quantiles"]), sep=" | ")
    print("---", "---", *(["---:"]*len(c["quantiles"])), sep=" | ")
    for name, row in fields.items():
        for key in ("nearest_arcsec", "edge_arcsec"):
            print(name, key.split("_")[0], *(f"{v:.6f}" for v in row[key]), sep=" | ")
    print("\nNearest uses all rows, including faint neighbors. Edge is the cap boundary, "
          "not an image mask. No radius has been chosen.\n")
    print(f"{d['numeric_id_collisions']} repeated numeric IDs across fields. "
          "Catalogue names and field names are required. The following hashes pin the "
          "ordered candidate lists before physical identity checks.\n")
    print("Field | Exact position repeats among candidate rows | SHA-256")
    print("--- | ---: | ---")
    for name, row in fields.items():
        print(name, row["exact_repeat_rows"], row["roster_sha256"], sep=" | ")


if __name__ == "__main__":
    report()
