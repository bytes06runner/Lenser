"""D-464. One fixed inventory of nominal polygon intersections, never a host list."""
from collections import Counter
import csv
from datetime import datetime, timezone
import math
from pathlib import Path
import re
import sys

import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix, bmat
from scipy.sparse.csgraph import maximum_bipartite_matching, connected_components
from astropy.coordinates import SkyCoord, FK5, ICRS, CartesianRepresentation
import astropy.units as u
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_muse_fields as old

F = old.F
CONFIG = ROOT / "configs/p6_s3_frame_v1.yaml"
RAW = ROOT / "data/raw/d464_frame"
OUT = ROOT / "results/p6/s3_frame_v1.json"
ARC = 3600*180/math.pi
FK5_TO_ICRS = FK5(CartesianRepresentation(np.eye(3)*u.one), equinox="J2000").transform_to(
    ICRS()).cartesian.xyz.value


def queries(cfg):
    for source in ("hst", "muse"):
        spec = cfg[source]
        for kind, columns in (("count", "COUNT(*) AS nrows"), ("rows", spec["columns"])):
            yield source, kind, "SELECT "+columns+" "+spec["where"].format(cut=cfg["released_before"])


def xyz(angles):
    x, y = np.deg2rad(np.asarray(angles)).T
    return np.column_stack([np.cos(x)*np.cos(y), np.sin(x)*np.cos(y), np.sin(y)])


def sky_masks(cfg):
    """Use the D-435 checksummed directions and the complete retired sky ledger."""
    base, prior = old.P.verified(F.OUT, old.P.PIN)
    _, past = old.P.verified(old.OUT, old.ARCHIVE)
    _, more = old.P.verified(old.extra.S.OUT, old.extra.PIN)
    if F.ledger(base)["metadata_sha256"] != prior["metadata_sha256"]:
        raise ValueError("prior-use records differ")
    h = F.read_results(ROOT/"results/u11/fetch_hst_slacs_v1.json")["results"]["targets"]
    path, = [p for p in prior["metadata_sha256"] if p.endswith(".csv")]
    with (ROOT/path).open(newline="") as f:
        e = [(float(x["right_ascension"]), float(x["declination"])) for x in csv.DictReader(f)]
    other = [base["center_deg"], yaml.safe_load(old.MACS.read_text())["center_deg"]]
    other.extend(v["center_deg"] for v in more["field_checks"].values())
    for _, ra, dec in cfg["other_fields"]:
        sky = SkyCoord(ra, dec, unit=("hourangle","deg"), frame="icrs")
        other.append([sky.ra.deg, sky.dec.deg])
    masks = [
        ("COSMOS", [base["cosmos_center_deg"]], base["cosmos_veto_deg"]),
        ("SLACS", [(float(r["_RA"]), float(r["_DE"])) for r in h.values()], base["target_veto_arcmin"]/60),
        ("Euclid", e, base["target_veto_arcmin"]/60),
        ("prior_centres", other, prior["candidate_radius_deg"]),
        ("D463", [v["center"] for v in past["fields"].values()],
         max(v["radius"] for v in past["fields"].values())),
    ]
    guard = base["guard_arcmin"]/60
    roots = {uid for hits in past["hits"].values() for uid in hits}
    return [(key, cKDTree(xyz(points)), math.radians(radius+guard))
            for key, points, radius in masks], roots, prior["design"]


def project(vertices, axis):
    east = np.cross(np.eye(3)[np.argmin(abs(axis))], axis)
    east /= np.linalg.norm(east)
    den = vertices @ axis
    if np.min(den) <= 0:
        raise ValueError("outside tangent hemisphere")
    return (vertices @ np.array([east, np.cross(axis, east)]).T)*ARC/den[:, None]


def polygon(region, max_deg):
    from shapely.geometry import Polygon
    words = region.lower().split()
    if not words or words[0] != "polygon":
        raise ValueError("nonpolygon")
    frame = words[1] if len(words)>1 and words[1] in ("icrs", "j2000") else ""
    a = np.array(words[2 if frame else 1:], float).reshape(-1,2)
    if (len(a)<3 or not np.isfinite(a).all() or np.any(abs(a[:,1])>90)
            or np.any((a[:,0]<0) | (a[:,0]>360))):
        raise ValueError("invalid coordinates")
    v = xyz(a)
    if frame == "j2000":
        v = v @ FK5_TO_ICRS.T
    axis = v.mean(axis=0)
    if np.linalg.norm(axis) < 0.9:
        raise ValueError("unresolved cap")
    axis /= np.linalg.norm(axis)
    radius = float(np.max(np.arctan2(np.linalg.norm(np.cross(v,axis),axis=1), v@axis)))
    if not 0 < radius <= math.radians(max_deg):
        raise ValueError("invalid cap")
    p = Polygon(project(v, axis))
    if not p.is_valid or p.area <= 0:
        raise ValueError("invalid polygon")
    return v, axis, radius


def reason(row, source, cfg, roots):
    if source == "hst":
        if (not re.fullmatch("j[a-z0-9]{8}", row["observationID"])
                or row["productID"] != row["observationID"]+"-CALIBRATED"):
            return "unexpected_identity"
        if row["observationID"] in roots:
            return "retired_id"
        if row["requirements_flag"] or row["quality_flag"]:
            return "quality_flag"
        time, release = row["time_exposure"], row["dataRelease"]
    else:
        scale = float(row["s_pixel_scale"] or "nan")
        if not math.isclose(scale, cfg["wfm_arcsec"], abs_tol=cfg["scale_tolerance"], rel_tol=0):
            return "unverified_sampling"
        time, release = row["t_exptime"], row["obs_release_date"]
    instant = datetime.fromisoformat(release)
    if instant.tzinfo:
        instant = instant.astimezone(timezone.utc).replace(tzinfo=None)
    if instant >= datetime.fromisoformat(cfg["released_before"]):
        raise ValueError("release cutoff")
    if not 0 < float(time or "nan") < math.inf:
        return "exposure_time"


def select(rows, source, cfg, masks, roots):
    key, shape = (("observationID","position_bounds") if source=="hst" else ("dp_id","s_region"))
    unique, losses, accepted = {}, Counter(), {}
    for row in rows:
        uid = row[key]
        if not uid or None in row or None in row.values():
            raise ValueError("incomplete archive row")
        if uid in unique:
            if row != unique[uid]:
                raise ValueError("conflicting product rows")
            losses["exact_duplicate"] += 1
            continue
        unique[uid] = row
        fail = reason(row, source, cfg, roots)
        if fail:
            losses[fail] += 1
            continue
        try:
            accepted[uid] = polygon(row[shape], cfg["max_cap_deg"])
        except ValueError:
            losses["unsupported_polygon"] += 1
    for name, tree, guard in masks:
        if not accepted:
            break
        ids = list(accepted)
        sep, _ = tree.query([accepted[i][1] for i in ids])
        for uid, chord in zip(ids, sep):
            if chord <= 2*math.sin((accepted[uid][2]+guard)/2)+1e-12:
                losses[name] += 1
                del accepted[uid]
    if len(accepted)+sum(losses.values()) != len(rows):
        raise ValueError("unaccounted rows")
    return accepted, dict(rows=len(rows), retained=len(accepted), rejected=dict(losses))


def intersect(hst, muse, floor):
    """Enclosing cap prefilter, then positive projected polygon area."""
    import shapely
    if not hst or not muse:
        return {}, 0
    keys = sorted(hst)
    tree = cKDTree([hst[k][1] for k in keys])
    largest = max(h[2] for h in hst.values())
    edges, tiny = {}, 0
    for m, (v, center, radius) in sorted(muse.items()):
        ids = tree.query_ball_point(center, radius+largest+1e-12)
        near = [keys[i] for i in sorted(ids)
                if np.linalg.norm(center-hst[keys[i]][1]) <= radius+hst[keys[i]][2]+1e-12]
        if not near:
            continue
        a = shapely.Polygon(project(v, center))
        b = [shapely.Polygon(project(hst[key][0], center)) for key in near]
        areas = shapely.area(shapely.intersection(a, b))
        if not np.isfinite(areas).all():
            raise ValueError("nonfinite overlap")
        tiny += int(np.count_nonzero((areas > 0) & (areas <= floor)))
        match = [key for key, value in zip(near, areas) if value > floor]
        if match:
            edges[m] = match
    return edges, tiny


def graph(edges):
    """Only nonisolated vertices. One product at either endpoint may be used once."""
    left = sorted(edges)
    right = sorted({k for names in edges.values() for k in names})
    col = {name:i for i, name in enumerate(right)}
    x, y = [], []
    for i, name in enumerate(left):
        keys = edges[name]
        if not keys or len(keys) != len(set(keys)):
            raise ValueError("invalid edge list")
        x.extend([i]*len(keys))
        y.extend(col[h] for h in keys)
    match = blocks = 0
    if left:
        adj = csr_matrix((np.ones(len(x), dtype=bool), (x,y)),shape=(len(left),len(right)))
        match = int(np.count_nonzero(maximum_bipartite_matching(adj,perm_type="column") >= 0))
        blocks = int(connected_components(bmat([[None,adj],[adj.T,None]],format="csr"),
                                          directed=False,return_labels=False))
    if not blocks <= match <= min(len(left),len(right)):
        raise ValueError("inconsistent capacities")
    return dict(cubes=len(left), exposures=len(right), edges=len(x), matching=match, blocks=blocks)
