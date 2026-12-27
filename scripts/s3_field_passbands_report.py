"""Render the D-449 published-specification calculation from its archive."""

from fractions import Fraction
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_passbands as P
from scripts.s3_field_report import verified

PIN = "c246dbc3bea1a4293d4e15f9fa33af8582df8c92"


def report():
    cfg, result = verified(P.OUT, PIN)
    if (cfg != yaml.safe_load(P.CONFIG.read_text())
            or result != dict(windows=P.windows(cfg), qualified_ids=[])):
        raise ValueError("inconsistent published inputs or calculation")
    print("# D-449 · Which line centres merit a transfer check?\n")
    print("[Method and interpretation](../research/P6_field_passbands.md) · "
          "[Inputs](../../configs/p6_s3_field_passbands_v1.yaml) · "
          "[Archive](../../results/p6/s3_field_passbands_v1.json) · "
          "[Audit](../audits/P6_field_passbands_review.md)\n")
    print("The same nominal filter sequence occurs in both programme descriptions. "
          "These are instrument stress cases. No galaxy redshift, missing light or "
          "position error was measured. The filter wings can transmit light.\n")
    print("Adjacent filters | Edges (nm) | Width (nm) | Line | Redshift at edges")
    print("---|---:|---:|---|---:")
    for row in result["windows"]:
        for line, interval in row["redshift"].items():
            print(" / ".join(row["between"]), "–".join(row["edges_nm"]), row["width_nm"],
                  line, "–".join(f"{float(Fraction(z)):.3f}" for z in interval), sep=" | ")
    print("\nRedshifts are rounded. The archive retains fractions from the printed "
          "wavelengths. These intervals describe the spacing of NIRCam half-power "
          "edges. They do not specify where Hubble has useful sensitivity.")


if __name__ == "__main__":
    report()
