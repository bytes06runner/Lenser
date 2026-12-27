"""D-449 supplementary nominal half-power intersections. No response files."""

from pathlib import Path
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_passbands_report as R

P = R.P
CONFIG = ROOT / "configs/p6_s3_field_overlap_v1.yaml"
OUT = ROOT / "results/p6/s3_field_overlap_v1.json"


def study(cfg, parent):
    hst = {}
    for name, values in cfg["hst_midpoint_fwhm"].items():
        mid, width = map(P.positive, values)
        if width >= 2 * mid:
            raise ValueError("invalid half-power range")
        hst[name] = ((mid - width / 2) / 10, (mid + width / 2) / 10)
    plans = {"base": []} | {k: v["add"] for k, v in cfg["scenarios"].items()}
    rows = []
    for scenario, added in plans.items():
        bands = parent["detector_average_half_power_um"].copy()
        for name in added:
            if name in bands:
                raise ValueError("duplicate filter")
            bands[name] = cfg["additional_half_power_um"][name]
        for gap in P.windows(dict(parent, detector_average_half_power_um=bands)):
            start, end = map(P.positive, gap["edges_nm"])
            overlap = {name: str(max(0, min(end, hi) - max(start, lo)))
                       for name, (lo, hi) in hst.items()}
            rows.append(dict(scenario=scenario, edges_nm=gap["edges_nm"],
                             between=gap["between"], overlap_nm=overlap))
    return dict(rows=rows, hst_edges_nm={k: list(map(str, edges)) for k, edges in hst.items()})


def parent_config(cfg):
    if cfg["parent"] != R.PIN:
        raise ValueError("unexpected parent")
    parent, results = R.verified(P.OUT, R.PIN)
    if results != dict(windows=P.windows(parent), qualified_ids=[]):
        raise ValueError("inconsistent parent")
    return parent


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = P.code_fingerprint(ROOT)
    cfg = yaml.safe_load(CONFIG.read_text())
    parent = parent_config(cfg)
    seed = yaml.safe_load((ROOT / "configs/p6_s3_field_v1.yaml").read_text())["seed"]
    prov = P.collect(seed=seed, config=cfg, dataset_version="D-449 summary overlap/" + R.PIN,
                     entry_point=__file__, repo_root=ROOT)
    result = study(cfg, parent)
    if prov["git_dirty"] or before != P.code_fingerprint(ROOT):
        raise ValueError("unclean calculation")
    P.write_results(OUT, results=result, provenance=prov)
    print(result)


if __name__ == "__main__":
    run()
