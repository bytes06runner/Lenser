"""D-437. Offline necessary photometry checks. No downloads or eligibility assignments."""
import hashlib
import json
import math
import subprocess
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_fields_report as P

F = P.S.F
PIN = "f3ed70f3fa5c7d23924b8a605b03d7cd7dc58a6c"
RAW = ROOT / "data/raw/3dhst_v4_1"
CONFIG = ROOT / "configs/p6_s3_field_photometry_v1.yaml"
SELECTION = ROOT / "configs/p3b_cosmos_inventory_v2.yaml"
OUT = ROOT / "results/p6/s3_field_photometry_v1.json"
KEYS = ("id", "ra", "dec", "use_phot", "star_flag", "near_star", "f_f814w", "e_f814w", "w_f814w")


def rows(lines, table=None):
    """Require a named ASCII header and complete rows. Never substitute other bands."""
    header = None
    for raw in lines:
        if not raw.strip():
            continue
        if raw.lstrip().startswith("#"):
            names = raw.lstrip()[1:].lower().split()
            if names and names[0] == "id":
                if header is not None or len(set(names)) != len(names) or not set(KEYS) <= set(names):
                    raise ValueError("ambiguous or missing columns")
                if table is not None:
                    start = table["flux_index"] - 1
                    if (len(names) != table["columns"] or names[:5] != ["id","x","y","ra","dec"]
                            or tuple(names[start:start+3]) != KEYS[-3:]):
                        raise ValueError("wrong field layout")
                header = names
                indices = [header.index(k) for k in KEYS]
            continue
        fields = raw.split()
        if header is None or len(fields) != len(header):
            raise ValueError("missing header or incomplete record")
        yield tuple(float(fields[i]) for i in indices)


def count(lines, expected, center, radius, flux_min, flags, table=None):
    stages = dict.fromkeys(("total", "inside", "galaxy", "valid_band", "bright"), 0)
    seen = set()
    if table is not None and (len(lines)<2 or lines[1].lstrip("# ").strip().rstrip(":") != table["name"]):
        raise ValueError("wrong table version")
    distances = []
    missing = 0
    for ident, ra, dec, use, star, near, flux, err, weight in rows(lines, table):
        if not ident.is_integer() or ident <= 0 or ident in seen:
            raise ValueError("invalid or duplicate object ID")
        if (use not in flags["use_phot"] or star not in flags["star_flag"]
                or near not in flags["near_star"]):
            raise ValueError("unexpected classification flag")
        seen.add(ident)
        stages["total"] += 1
        distances.append(F.minimum_separation(center, [(ra, dec)]))
        if distances[-1] > radius:
            continue
        stages["inside"] += 1
        if (use, star, near) != (1, 0, 0):
            continue
        stages["galaxy"] += 1
        if any(v == -99 or not math.isfinite(v) for v in (flux, err, weight)):
            missing += 1
        if not all(math.isfinite(x) and x > 0 for x in (flux, err, weight)):
            continue
        stages["valid_band"] += 1
        if flux >= flux_min:
            stages["bright"] += 1
    if len(seen) != expected or not stages["inside"]:
        raise ValueError("incomplete table or wrong footprint")
    if table is not None:
        stages.update(missing_band=missing, max_separation_deg=max(distances),
                      median_separation_deg=float(np.median(distances)))
        if stages["median_separation_deg"] > radius:
            raise ValueError("wrong field centre")
    return stages


def read_table(path, sha, size):
    if path.resolve() != path or not path.is_file():
        raise ValueError("missing or redirected input")
    raw = path.read_bytes()
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError("unverified catalogue")
    return raw.decode("ascii").splitlines()


def pinned(path, revision):
    data = subprocess.check_output(["git", "show", revision+":"+str(path.relative_to(ROOT))], cwd=ROOT)
    if path.resolve() != path or path.read_bytes() != data:
        raise ValueError("changed configuration or input manifest")
    return data


def validate_scope(cfg, prev, data):
    if (not cfg["tables"] or cfg["release"] != prev["release"] or prev["parent_sha256"] != F.digest(F.OUT)
            or set(cfg["tables"]) & set(cfg["excluded"])
            or set(cfg["tables"]) | set(cfg["excluded"]) != set(data["passing_caps"])):
        raise ValueError("changed footprint scope")


def source_url(field, name):
    base = "https://archive.stsci.edu/missions/hlsp/3d-hst/RELEASE_V4.0/Photometry"
    return f"{base}/{field}/{name}s/Catalog/{name}"


def check_manifest(meta, cfg):
    if meta["release"] != cfg["release"] or set(meta["files"]) != set(cfg["tables"]):
        raise ValueError("wrong manifest scope")
    for field, table in cfg["tables"].items():
        rec = meta["files"][field]
        if (rec["name"] != table["name"] or rec["url"] != source_url(field, table["name"])
                or rec["size"] <= 0 or len(rec["sha256"]) != 64
                or rec["rows"] != table["rows"] or len(rec["header_sha256"]) != 64):
            raise ValueError("unverified release")


def summarize(limits, design):
    total = sum(v["bright"] for v in limits.values())
    return dict(counts=limits, upper_bound=total, qualified_ids=[],
                insufficient=total < design["required"], design=design)


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    prev, data = P.S.R.verified(P.S.OUT, P.PIN)
    _, base = P.S.R.verified(F.OUT, P.S.R.PIN)
    cfg = yaml.safe_load(pinned(CONFIG, PIN))
    validate_scope(cfg, prev, data)
    # Added only after approved ingest and verification of the original field tables.
    stamp = ROOT / "data/manifests/3dhst_v4_1_photometry.json"
    if not stamp.is_file():
        raise SystemExit("No verified input manifest. Stop before any catalogue access.")
    meta = json.loads(pinned(stamp, "HEAD"))
    check_manifest(meta, cfg)
    mag = yaml.safe_load(pinned(SELECTION, PIN))["selection"]["mag_max"]
    cfg.update(parent_sha256=F.digest(P.S.OUT), inputs_sha256=F.digest(stamp),
               selection_sha256=F.digest(SELECTION), magnitude_limit=mag)
    prov = F.collect(seed=prev["foundation"]["seed"], config=cfg, entry_point=__file__,
                     dataset_version=cfg["release"]+"/"+F.digest(stamp), repo_root=ROOT)
    limits = {}
    for field, table in cfg["tables"].items():
        rec = meta["files"][field]
        lines = read_table(RAW/table["name"], rec["sha256"], rec["size"])
        if not lines or hashlib.sha256(lines[0].encode()).hexdigest() != rec["header_sha256"]:
            raise ValueError("header changed")
        limits[field] = count(lines, table["rows"], data["field_checks"][field]["center_deg"],
                              base["candidate_radius_deg"], 10**(.4*(cfg["ab_zeropoint"]-mag)),
                              cfg["flags"], table)
    if before != F.code_fingerprint(ROOT) or prov["git_dirty"] or F.digest(stamp) != cfg["inputs_sha256"]:
        raise ValueError("changed inputs or code")
    result = summarize(limits, data["design"])
    F.write_results(OUT, results=result, provenance=prov)
    print(result)


if __name__ == "__main__":
    run()
