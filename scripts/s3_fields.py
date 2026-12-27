"""D-436. Apply the frozen sky veto to all remaining fields before considering IDs."""
from itertools import combinations
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field as F, s3_field_report as R

CONFIG = ROOT / "configs/p6_s3_fields_v1.yaml"
OUT = ROOT / "results/p6/s3_fields_v1.json"


def degrees(value, hours):
    major, minute, sec = map(int, value.lstrip("+-").split(":"))
    if (not 0 <= major < (24 if hours else 90) or not 0 <= minute < 60
            or not 0 <= sec < 60 or (hours and value.startswith("-"))):
        raise ValueError("bad sexagesimal position")
    return (-1 if value.startswith("-") else 1)*(major+minute/60+sec/3600)*(15 if hours else 1)


def separation(centres, radius):
    return {a+" / "+b: F.minimum_separation(centres[a], [centres[b]])-2*radius
            for a, b in combinations(centres, 2)}


def screen(settings, base, prior):
    centres = {k: [degrees(ra, True), degrees(dec, False)]
               for k, (ra, dec) in settings["centres"].items()}
    if set(centres) != {"AEGIS", "GOODS-N", "UDS"} or prior["clear"]:
        raise ValueError("wrong scope")
    pairwise = separation(centres, prior["candidate_radius_deg"])
    rows = {}
    for key, centre in centres.items():
        data = F.ledger(dict(base, center_deg=centre))
        for name in ("metadata_sha256", "parent", "design", "candidate_radius_deg",
                     "packed", "outside_k1"):
            if data[name] != prior[name]:
                raise ValueError("changed parent "+name)
        rows[key] = dict(center_deg=centre, fields=data["fields"], clear=data["clear"])
    passing = [k for k in sorted(rows) if rows[k]["clear"]] if min(pairwise.values()) > 0 else []
    return dict(field_checks=rows, pairwise_margin_deg=pairwise, passing_caps=passing,
                qualified_ids=[], stage="candidate footprints only", design=prior["design"],
                metadata_sha256=prior["metadata_sha256"])


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    base, prior = R.verified(F.OUT, R.PIN)
    settings = yaml.safe_load(CONFIG.read_text())
    cfg = dict(settings, foundation=base, parent_sha256=F.digest(F.OUT))
    prov = F.collect(seed=base["seed"], config=cfg, entry_point=__file__,
                     dataset_version=settings["release"]+"-footprints/"+R.PIN, repo_root=ROOT)
    data = screen(settings, base, prior)
    if prov["git_dirty"] or before != F.code_fingerprint(ROOT):
        raise ValueError("dirty run")
    F.write_results(OUT, results=data, provenance=prov)
    print(data["passing_caps"])
    for k, row in data["field_checks"].items():
        print(k, row["center_deg"], {n:x["clearance_deg"] for n,x in row["fields"].items()})
    print(data["pairwise_margin_deg"])


if __name__ == "__main__":
    run()
