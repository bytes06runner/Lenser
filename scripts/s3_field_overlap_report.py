"""Print the committed D-449 nominal band intersections."""
from fractions import Fraction
from pathlib import Path
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_overlap as O

PIN = "6ffba06734708b8a416b443dab71ec87f6be81e9"


def report():
    cfg, result = O.R.verified(O.OUT, PIN)
    if O.parent_config(cfg) != yaml.safe_load(O.P.CONFIG.read_text()):
        raise ValueError("changed parent input table")
    if cfg != yaml.safe_load(O.CONFIG.read_text()) or result != O.study(cfg, O.parent_config(cfg)):
        raise ValueError("changed overlap calculation")
    print("# D-449 · Where additional Webb bands could help\n")
    print("[Method](../research/P6_field_passbands.md) · [Inputs](../../configs/p6_s3_field_overlap_v1.yaml)"
          " · [Archive](../../results/p6/s3_field_overlap_v1.json) · [Review](../audits/P6_field_passbands_review.md)\n")
    print("Follow-up using published filter summaries. Each row is between nominal half-power "
          "bands of Webb. Each Hubble column gives the length inside that Hubble band, in nm. "
          "Columns can cover the same wavelengths. Do not add them.\n")
    names = list(cfg["hst_midpoint_fwhm"])
    print("Scenario", "Adjacent Webb bands", "Interval (nm)", *names, sep=" | ")
    print("---", "---", "---", *(["---:"] * len(names)), sep="|")
    for row in result["rows"]:
        print(row["scenario"], " / ".join(row["between"]), "–".join(row["edges_nm"]),
              *(f"{float(Fraction(row['overlap_nm'][k])):.1f}" for k in names), sep=" | ")
    print("\nBase uses the [common wide bands](P6_field_passbands.md). Additional filters are "
          "conditional on spatial coverage. Values describe wavelength lengths only. "
          "Zero overlap here does not imply zero transmission or accurate positions.")


if __name__ == "__main__":
    report()
