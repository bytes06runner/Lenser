"""D-462. Check necessary conditions from public documentation, never admit a source."""
from pathlib import Path
import subprocess
import sys

import yaml
from astropy.coordinates import SkyCoord

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_report as parent
from lenser.provenance import DEFAULT_PACKAGES

F = parent.F
INPUT = ROOT / "data/manifests/d462_literature_v1.yaml"
OUT = ROOT / "results/p6/s3_public_sample_v2.json"


def check(inputs, design):
    s = inputs["sample"]
    pairs, repeats = s["galaxy_quasar_pairs"], s["galaxies_seen_twice"]
    counts = s["by_survey"]
    if not counts or any(type(n) is not int or n < 0
                         for n in (pairs, repeats, *counts.values())):
        raise ValueError("invalid counts")
    # Each double sightline adds one pair and no new galaxy.
    ceiling = pairs - repeats
    if ceiling <= 0 or repeats > ceiling or ceiling != sum(counts.values()):
        raise ValueError("inconsistent sightline counts")
    t = inputs["example_target"]
    point = SkyCoord(t["ra_hms"], t["dec_dms"], unit=("hourangle", "deg"),
                     frame="icrs")
    sep = F.minimum_separation([point.ra.deg, point.dec.deg], [design["cosmos_center_deg"]])
    required = F.design(design)
    return dict(ceiling=ceiling, geometry=required["geometry"],
                minimum_gap=max(0, required["geometry"] - ceiling),
                separation_deg=sep, veto_deg=design["cosmos_veto_deg"],
                target_inside_veto=sep <= design["cosmos_veto_deg"])


def inputs():
    cfg, archive = parent.verified(F.OUT, parent.PIN)
    if archive["design"] != F.design(cfg):
        raise ValueError("parent design mismatch")
    name = str(INPUT.relative_to(ROOT))
    if INPUT.read_bytes() != subprocess.check_output(["git", "show", "HEAD:" + name], cwd=ROOT):
        raise ValueError("uncommitted literature input")
    info = yaml.safe_load(INPUT.read_text())
    return cfg, dict(target_frame="ICRS", literature=info, literature_sha256=F.digest(INPUT),
                     design_pin=parent.PIN, design_sha256=F.digest(F.OUT))


def main():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    cfg, record = inputs()
    p = F.collect(seed=cfg["seed"], config=record, entry_point=__file__,
                  dataset_version="documentation/" + record["literature_sha256"],
                  packages=(*DEFAULT_PACKAGES, "astropy"), repo_root=ROOT)
    result = check(record["literature"], cfg)
    if p["git_dirty"] or before != F.code_fingerprint(ROOT) or inputs() != (cfg, record):
        raise ValueError("unclean run")
    F.write_results(OUT, results=result, provenance=p)
    print(result)


if __name__ == "__main__":
    main()
