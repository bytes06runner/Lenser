"""Render D-450 from the archived inputs after exact recomputation."""
from fractions import Fraction
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_spectroscopy as S

PIN = "c5a7438dc634e64726787cffb8fd073a0a564304"


def report():
    cfg, data = S.R.verified(S.OUT, PIN)
    if cfg != yaml.safe_load(S.CONFIG.read_text()) or data != S.study(cfg):
        raise ValueError("inconsistent D-450 inputs or calculation")
    print("# D-450 · Nominal spectral coverage\n")
    print("[Interpretation](../research/P6_field_spectroscopy.md) · "
          "[Settings](../../configs/p6_s3_field_spectroscopy_v1.yaml) · "
          "[Archive](../../results/p6/s3_field_spectroscopy_v1.json) · "
          "[Review](../audits/P6_field_spectroscopy_review.md)\n")
    interval = "–".join(data["interval_nm"])
    print(f"Reference interval {interval} nm between the nominal half-power edges "
          f"of {' and '.join(cfg['interval_filters'])}. A positive margin means "
          "the published range extends past that edge. Gaps, sensitivity, masks "
          "and spatial coverage require separate checks.\n")
    print("Setting | Blue margin (nm) | Red margin (nm)")
    print("---|---:|---:")
    for name, pair in data["margins_nm"].items():
        spec = cfg["settings"][name]
        label = name + (" (ESO common coverage)" if "KMOS YJ" in name else "")
        print(f"[{label}]({spec['source']})", *pair, sep=" | ")
    print(f"\n[{cfg['line']} examples]({cfg['examples_source']}) from MSA-3D. "
          "Low and high assume rounding by half a last printed digit. "
          "These limits describe rounding alone.\n")
    print("ID | Printed z | Low (nm) | Centre (nm) | High (nm) | Entire range inside?")
    print("---|---:|---:|---:|---:|---")
    for key, row in data["examples"].items():
        values = (f"{float(Fraction(x)):.1f}" for x in row["wavelengths_nm"])
        print(key, cfg["printed_z"][key], *values, "yes" if row["inside"] else "no", sep=" | ")
    print("\nNo galaxy matching or measurement of a position error enters these tables.")


if __name__ == "__main__":
    report()
