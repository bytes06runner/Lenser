"""D-450. Compare nominal spectroscopic settings to the pinned D-449 interval."""
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_passbands_report as R

P = R.P
CONFIG = ROOT / "configs/p6_s3_field_spectroscopy_v1.yaml"
OUT = ROOT / "results/p6/s3_field_spectroscopy_v1.json"


def margins(interval, coverage):
    start, end = interval
    blue, red = coverage
    if not (0 < start < end and 0 < blue < red):
        raise ValueError("invalid wavelength interval")
    return start - blue, red - end


def example(rest_nm, printed):
    z = Decimal(printed)
    if not z.is_finite() or z < 0 or z.as_tuple().exponent >= 0:
        raise ValueError("expected finite printed decimal redshift")
    half = Fraction(10) ** z.as_tuple().exponent / 2
    return tuple(rest_nm * (1 + Fraction(z) + dz) for dz in (-half, 0, half))


def study(cfg):
    if cfg["parent"] != R.PIN:
        raise ValueError("unknown passband archive")
    parent, archive = R.verified(P.OUT, R.PIN)
    row, = (r for r in archive["windows"] if r["between"] == cfg["interval_filters"])
    interval = tuple(map(P.positive, row["edges_nm"]))
    settings = {}
    for name, spec in cfg["settings"].items():
        coverage = tuple(P.positive(x) * 1000 for x in spec["range_um"])
        settings[name] = list(map(str, margins(interval, coverage)))
    rest = P.positive(parent["vacuum_angstrom"][cfg["line"]]) / 10
    examples = {}
    for key, z in cfg["printed_z"].items():
        low, mid, high = example(rest, z)
        examples[key] = dict(wavelengths_nm=list(map(str, (low, mid, high))),
                             inside=interval[0] < low and high < interval[1])
    return dict(interval_nm=row["edges_nm"], margins_nm=settings, examples=examples)


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = P.code_fingerprint(ROOT)
    cfg = yaml.safe_load(CONFIG.read_text())
    seed = yaml.safe_load((ROOT / "configs/p6_s3_field_v1.yaml").read_text())["seed"]
    prov = P.collect(seed=seed, config=cfg, dataset_version="D-450 published settings/" + R.PIN,
                     entry_point=__file__, repo_root=ROOT)
    result = study(cfg)
    if prov["git_dirty"] or before != P.code_fingerprint(ROOT):
        raise ValueError("unclean calculation")
    P.write_results(OUT, results=result, provenance=prov)
    print(result)


if __name__ == "__main__":
    run()
