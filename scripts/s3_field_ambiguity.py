"""D-438. Catalogue crowding diagnostics only. Never allocate galaxies."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from lenser.provenance import DEFAULT_PACKAGES
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_photometry_report as R

T = R.T
F = T.F
OUT = ROOT / "results/p6/s3_field_ambiguity_v1.json"
LEVELS = (0, .1, .5, .9, 1)
BITS = (1, 2, 4, 8, 16, 32, 64, 128)


def unit_vectors(coords):
    lon, lat = np.radians(np.asarray(coords)).T
    return np.column_stack([np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)])


def angle(chord):
    return np.degrees(2*np.arcsin(np.clip(chord/2, 0, 1)))


def distances(coords, center, radius):
    if len(coords) < 2:
        raise ValueError("need full field")
    vectors = unit_vectors(coords)
    nearest = cKDTree(vectors).query(vectors, k=2, workers=1)[0][:, 1]
    delta = np.linalg.norm(vectors-unit_vectors([center])[0], axis=1)
    return 3600*angle(nearest), 3600*(radius-angle(delta))


def audit_flags(values):
    if not np.isin(values, np.arange(256)).all():
        raise ValueError("invalid extraction flag")
    flags = np.asarray(values, dtype=int)
    return dict(histogram={str(k): v for k, v in sorted(Counter(map(int, flags)).items())},
                warnings={str(b): int(np.count_nonzero(flags & b)) for b in BITS},
                unflagged=int(np.sum(flags == 0)))


def field(name, table, rec, c, prev, cap, center):
    lines = T.read_table(T.RAW/table["name"], rec["sha256"], rec["size"])
    if hashlib.sha256(lines[0].encode()).hexdigest() != rec["header_sha256"]:
        raise ValueError("changed header")
    head = lines[0].lstrip("# ").lower().split()
    col = head.index("flags")
    flags = np.array([float(r.split()[col]) for r in lines if r.strip() and not r.lstrip().startswith("#")])
    x = np.asarray(list(T.rows(lines, table)))
    ident, ra, dec, use, star, near, flux, error, weight = x.T
    coords = np.column_stack([ra, dec])
    nearest, edge = distances(coords, center, cap)
    valid = (edge >= 0) & (use == 1) & (star == 0) & (near == 0)
    measured = np.isfinite(x[:, -3:]).all(axis=1) & (x[:, -3:] > 0).all(axis=1)
    mag = np.full(len(x), np.inf)
    mag[measured] = c["ab_zeropoint"] - 2.5*np.log10(flux[measured])
    selected = valid & (mag <= c["magnitude_limit"])
    counts = [len(x), (edge >= 0).sum(), valid.sum(), (valid & measured).sum(), selected.sum()]
    if (counts != [prev[k] for k in ("total","inside","galaxy","valid_band","bright")]
            or len(np.unique(ident)) != len(x) or not np.all(ident == np.floor(ident))
            or not selected.any()):
        raise ValueError("changed photometry cohort")
    ids = set(map(int, ident[selected]))
    version = table["name"].removesuffix(".cat")
    roster = sorted([c["release"], name, version, k] for k in ids)
    digest = hashlib.sha256(json.dumps(roster, separators=(",", ":")).encode()).hexdigest()
    return dict(**audit_flags(flags[selected]), bright=len(ids), roster_sha256=digest,
                exact_repeat_rows=int(np.sum((nearest == 0) & selected)),
                nearest_arcsec=np.quantile(nearest[selected], LEVELS).tolist(),
                edge_arcsec=np.quantile(edge[selected], LEVELS).tolist()), ids


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    c, d, meta = R.read()
    _, footprints = T.P.S.R.verified(T.P.S.OUT, T.P.PIN)
    _, foundation = T.P.S.R.verified(F.OUT, T.P.S.R.PIN)
    if d["insufficient"] or d["qualified_ids"]:
        raise ValueError("no authorized cohort")
    cfg = dict(parent=R.PIN, photometry_sha256=F.digest(T.OUT),
               quantiles=list(LEVELS), bits=list(BITS), method="all-row nearest neighbour")
    prov = F.collect(seed=F.read_results(T.OUT)["provenance"]["seed"], config=cfg,
                     dataset_version=c["release"]+"/"+c["inputs_sha256"], entry_point=__file__,
                     repo_root=ROOT, packages=tuple(dict.fromkeys((*DEFAULT_PACKAGES, "scipy"))))
    fields, seen = {}, set()
    for name, table in c["tables"].items():
        fields[name], ids = field(name, table, meta["files"][name], c, d["counts"][name],
                                  foundation["candidate_radius_deg"],
                                  footprints["field_checks"][name]["center_deg"])
        seen.update(ids)
    total = sum(x["bright"] for x in fields.values())
    plain = sum(x["unflagged"] for x in fields.values())
    result = dict(fields=fields, bright=total, numeric_id_collisions=total-len(seen), unflagged=plain,
                  required=d["design"]["required"], qualified_ids=[], matching_radius_arcsec=None)
    if total != d["upper_bound"] or prov["git_dirty"] or before != F.code_fingerprint(ROOT):
        raise ValueError("archive or source changed")
    F.write_results(OUT, results=result, provenance=prov)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    run()
