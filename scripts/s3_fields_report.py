"""D-436. Show margins for every planned field and keep unverified objects out."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_fields as S

PIN = "b8941e7e89fdbad8d695f7b63751e7e2a55a27ad"


def report():
    c, d = S.R.verified(S.OUT, PIN)
    if c["parent_sha256"] != S.F.digest(S.F.OUT) or d["qualified_ids"]:
        raise ValueError("parent or eligibility changed")
    print("# D-436 · Alternative field margins\n")
    print("[Protocol](../research/P6_fields.md) · [Audit](../audits/P6_fields_review.md)\n")
    print("All angles are degrees. Margins subtract the candidate radius and the prior veto. "
          "Passing requires positive margins, including between candidate caps.\n")
    print("Field | RA | Dec | COSMOS | SLACS | Euclid | Pass")
    print("--- | ---: | ---: | ---: | ---: | ---: | ---")
    for name, row in d["field_checks"].items():
        limits = [row["fields"][k]["clearance_deg"]
                  for k in ("COSMOS field", "SLACS targets", "Euclid Q1 catalogue")]
        nums = " | ".join(f"{x:.6f}" for x in [*row["center_deg"], *limits])
        print(f"{name} | {nums} | {name in d['passing_caps']}")
    print("\nBetween-field margins\n")
    for pair, value in d["pairwise_margin_deg"].items():
        print(f"- {pair} {value:.6f}°")
    print(f"\n{len(d['passing_caps'])} fields clear the spatial exclusion test. "
          f"{len(d['qualified_ids'])} individual galaxies qualified. "
          f"The unmet requirement is {d['design']['required']} eligible independent groups. "
          "These margins cover only the specified areas and known prior sources.")


if __name__ == "__main__":
    report()
