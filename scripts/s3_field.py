"""D-435. Check a candidate field against prior-use metadata, without reading pixels."""
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess

import numpy as np
import yaml

from lenser.provenance import collect, code_fingerprint
from lenser.results_io import read_results, write_results

ROOT = Path(__file__).resolve().parents[1]
PIN = "f194b9fe5d0748a20d5d4b774f9c8cf93ac4e33b"
CONFIG = ROOT / "configs/p6_s3_field_v1.yaml"
OUT = ROOT / "results/p6/s3_field_v1.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def minimum_separation(center, coords):
    """Numerically stable great-circle distance in degrees including RA wrap."""
    pts = np.asarray([center, *coords], dtype=float)
    if (len(pts) < 2 or pts.shape[1:] != (2,) or not np.isfinite(pts).all()
            or np.any((pts[:, 0] < 0) | (pts[:, 0] >= 360)) or np.any(abs(pts[:, 1]) > 90)):
        raise ValueError("invalid sky metadata")
    ra, dec = np.deg2rad(pts.T)
    v = np.column_stack((np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)))
    return float(np.rad2deg(np.arctan2(np.linalg.norm(np.cross(v[0], v[1:]), axis=1),
                                      v[1:] @ v[0])).min())


def precision(alpha, width, span):
    if not (0 < alpha < 1 and 0 < width < span):
        raise ValueError("invalid bound")
    return math.ceil(math.log(2/alpha)*span**2/(2*width**2))


def design(cfg):
    keep = 1 - cfg["pre_assignment_attrition"]
    if not 0 < keep <= 1:
        raise ValueError("invalid attrition")
    n = [precision(cfg["alpha"], cfg["half_width"], s) for s in (1, 2)]
    return dict(geometry=n[0], evaluation=n[1], required=sum(n),
                planning_pool=math.ceil(sum(n)/keep))


def ledger(cfg):
    hashes = {}

    def metadata(rel):
        path = ROOT / rel
        sha = digest(path)
        prior = subprocess.check_output(["git", "show", PIN+":"+rel], cwd=ROOT)
        doc = read_results(path)
        if sha != hashlib.sha256(prior).hexdigest() or doc["provenance"]["git_dirty"]:
            raise ValueError("unverified metadata "+rel)
        hashes[rel] = sha
        return doc["results"]

    packed = set()
    for key in ("train", "val"):
        d = metadata(f"results/p6/s3_sources_{key}_v1.json")
        ids = set(d["ident"])
        if len(ids) != d["n_packed"] or packed & ids:
            raise ValueError("unexpected source registry")
        packed |= ids
    k1 = metadata("results/p6/stage2_data_k1_real_v1.json")["sets"]
    seen = set(k1["k1_F4_train"]["galaxies"]) | set(k1["k1_R4a_train"]["galaxies"])
    h = metadata("results/u11/fetch_hst_slacs_v1.json")["targets"]
    e = metadata("results/u11/fetch_euclid_q1_v1.json")["files"]["q1_discovery_engine_lens_catalog.csv"]
    p = ROOT / e["path"]
    if (p.resolve() != ROOT / "data/raw/euclid_q1_sled/q1_discovery_engine_lens_catalog.csv"
            or digest(p) != e["sha256"]):
        raise ValueError("unverified Euclid catalogue")
    hashes[e["path"]] = e["sha256"]
    with p.open(newline="") as f:
        coords = [(x["right_ascension"], x["declination"]) for x in csv.DictReader(f)]
    cap = (cfg["side_arcmin"]/math.sqrt(2) + cfg["guard_arcmin"])/60
    point = cfg["target_veto_arcmin"]/60
    groups = {
        "COSMOS field": ([cfg["cosmos_center_deg"]], cfg["cosmos_veto_deg"]),
        "SLACS targets": ([(x["_RA"], x["_DE"]) for x in h.values()], point),
        "Euclid Q1 catalogue": (coords, point),
    }
    fields = {}
    for name, (xy, radius) in groups.items():
        sep = minimum_separation(cfg["center_deg"], xy)
        fields[name] = dict(positions=len(xy), min_deg=sep, veto_deg=radius,
                            clearance_deg=sep-cap-radius)
    return dict(metadata_sha256=hashes, parent=PIN, packed=len(packed),
                outside_k1=len(packed-seen), candidate_radius_deg=cap, fields=fields,
                clear=all(row["clearance_deg"] > 0 for row in fields.values()),
                design=design(cfg), qualified_ids=[], stage="field review only")


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    cfg = yaml.safe_load(CONFIG.read_text())
    before = code_fingerprint(ROOT)
    prov = collect(seed=cfg["seed"], config=cfg, dataset_version=cfg["field"]+"-footprint/"+PIN,
                   entry_point=__file__, repo_root=ROOT)
    data = ledger(cfg)
    if prov["git_dirty"] or before != code_fingerprint(ROOT):
        raise ValueError("dirty run")
    write_results(OUT, results=data, provenance=prov)
    print(json.dumps({k:v for k,v in data.items() if k!="metadata_sha256"}, indent=2))


if __name__ == "__main__":
    run()
