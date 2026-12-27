"""D-449. Locate line-centre stress cases using published specifications only."""

from fractions import Fraction
from pathlib import Path

import yaml

from lenser.provenance import code_fingerprint, collect
from lenser.results_io import write_results

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs/p6_s3_field_passbands_v1.yaml"
OUT = ROOT / "results/p6/s3_field_passbands_v1.json"


def positive(value):
    if not isinstance(value, str) or Fraction(value) <= 0:
        raise ValueError("require positive printed wavelength")
    return Fraction(value)


def windows(cfg):
    bands = []
    for name, edges in cfg["detector_average_half_power_um"].items():
        lo, hi = map(positive, edges)
        if hi <= lo:
            raise ValueError("unordered passband")
        bands.append((lo, hi, name))
    lines = {k: positive(v) for k, v in cfg["vacuum_angstrom"].items()}
    if len(bands) < 2 or not lines:
        raise ValueError("missing bands or lines")
    rows = []
    # A new band may overlap or sit entirely inside the previous one.
    ordered = sorted(bands)
    _, end, left = ordered[0]
    for lo, hi, name in ordered[1:]:
        if lo > end:
            rows.append(dict(
                between=[left, name],
                edges_nm=[str(x * 1000) for x in (end, lo)],
                width_nm=str((lo - end) * 1000),
                redshift={key: [str(x * 10000 / rest - 1) for x in (end, lo)]
                          for key, rest in lines.items()},
            ))
        if hi > end:
            end, left = hi, name
    return rows


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = code_fingerprint(ROOT)
    cfg = yaml.safe_load(CONFIG.read_text())
    seed = yaml.safe_load((ROOT / "configs/p6_s3_field_v1.yaml").read_text())["seed"]
    prov = collect(seed=seed, config=cfg, dataset_version="D-449 published filter and line tables v1",
                   entry_point=__file__, repo_root=ROOT)
    result = dict(windows=windows(cfg), qualified_ids=[])
    if prov["git_dirty"] or code_fingerprint(ROOT) != before:
        raise ValueError("unclean calculation")
    write_results(OUT, results=result, provenance=prov)
    for row in result["windows"]:
        print(row)


if __name__ == "__main__":
    run()
