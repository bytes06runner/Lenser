"""D-439. Check whether the original detection tables add centroid information."""
from decimal import Decimal
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_ambiguity_report as A

T, F = A.A.T, A.A.F
PIN = "82139153b82e04c72d7dbeec14a881f0af3372e6"
MANIFEST = ROOT / "data/manifests/3dhst_detection_v4_0.json"
RAW = ROOT / "data/raw/3dhst_detection_v4_0"
OUT = ROOT / "results/p6/s3_field_positions_v1.json"


def parse(lines, names, columns):
    """Index only by within-field ID. Preserve literal decimal precision."""
    indices = [names.index(n) for n in columns]
    data = {}
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split()
        if len(parts) != len(names):
            raise ValueError("wrong row length")
        key = int(parts[indices[0]])
        if key in data or key <= 0:
            raise ValueError("invalid or duplicate ID")
        data[key] = [parts[i] for i in indices[1:]]
    return data


def detection_schema(lines):
    schema = {}
    for raw in lines:
        if not raw.startswith("#"):
            break
        parts = raw[1:].split()
        if len(parts) < 2 or not parts[0].isdigit():
            continue
        pos = int(parts[0])
        if pos <= 0 or pos in schema or parts[1] in schema.values():
            raise ValueError("ambiguous column definition")
        schema[pos] = parts[1]
    if not schema or schema[max(schema)] != "CLASS_STAR":
        raise ValueError("missing extractor header")
    # Aperture measurements occupy multiple physical columns.
    names = [schema.get(i, "") for i in range(1, max(schema)+1)]
    sky = ("ALPHA_J2000","DELTA_J2000") if "ALPHA_J2000" in names else ("X_WORLD","Y_WORLD")
    columns = ("NUMBER","X_IMAGE","Y_IMAGE",*sky,"FLAGS")
    if not set(columns) <= set(names):
        raise ValueError("missing coordinate columns")
    return names, columns


def values(rows, keys):
    raw = [rows[k] for k in keys]
    numeric = np.array(raw, dtype=float)
    if (not np.isfinite(numeric).all() or np.any(abs(numeric[:,3])>90)
            or np.any((numeric[:,2]<0) | (numeric[:,2]>=360))
            or not np.isin(numeric[:,4], np.arange(256)).all()):
        raise ValueError("invalid coordinates or flags")
    decimals = np.array([[Decimal(s).as_tuple().exponent for s in r[:4]] for r in raw])
    coords = numeric[:,:4]
    small = coords.astype(np.float32)
    spacing = np.maximum(np.abs(np.nextafter(small,np.float32(np.inf))-small),
                         np.abs(np.nextafter(small,np.float32(-np.inf))-small))
    half = .5*(np.power(10., decimals)+spacing)
    return coords, half, numeric[:,4]


def compare(det, phot):
    if not det or det.keys() != phot.keys():
        raise ValueError("different ID sets")
    keys = sorted(det)
    x, qx, fx = values(det, keys)
    y, qy, fy = values(phot, keys)
    delta = np.abs(x-y)
    delta[:,2] = np.minimum(delta[:,2], 360-delta[:,2])
    excess = delta > qx+qy
    u, v = (A.A.unit_vectors(a[:,2:]) for a in (x,y))
    sep = 3600*A.A.angle(np.linalg.norm(u-v, axis=1))
    return dict(rows=len(keys), flag_differences=int((fx!=fy).sum()),
                identical_xy=int((delta[:,:2]==0).all(axis=1).sum()),
                identical_sky=int((delta[:,2:]==0).all(axis=1).sum()),
                outside_xy=int(excess[:,:2].any(axis=1).sum()),
                outside_sky=int(excess[:,2:].any(axis=1).sum()),
                max_abs_pixels=delta[:,:2].max(axis=0).tolist(),
                sky_arcsec=np.quantile(sep, [.5, 1.]).tolist())


def formatting_mismatches(det, phot, binary32):
    """Post hoc check suggested by independent review. Use photometry's printed precision."""
    counts = [0, 0, 0, 0]
    for i, row in phot.items():
        for j, printed in enumerate(row[:4]):
            places = -Decimal(printed).as_tuple().exponent
            value = float(det[i][j])
            if binary32:
                value = float(np.float32(value))
            counts[j] += Decimal(f"{value:.{places}f}") != Decimal(printed)
    return counts


def field(name, det, phot, expected):
    if det["name"] != name.lower()+"_3dhst.v4.0.F125W_F140W_F160W_det.cat":
        raise ValueError("wrong release")
    raw = T.read_table(RAW/det["name"], det["sha256"], det["size"])
    names, columns = detection_schema(raw)
    rows = parse(raw, names, columns)
    other = T.read_table(T.RAW/phot["name"], phot["sha256"], phot["size"])
    header = other[0].lstrip("# ").lower().split()
    p = parse(other, header, ("id","x","y","ra","dec","flags"))
    if len(p)!=expected:
        raise ValueError("wrong catalogue size")
    errors = sorted(n for n in names if n.startswith("ERR"))
    return dict(**compare(rows,p), columns=len(names), sky_columns=columns[3:5],
                error_columns=errors, direct_mismatch=formatting_mismatches(rows,p,False),
                float32_mismatch=formatting_mismatches(rows,p,True), extractor_schema=[n for n in names if n])


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    _, old = T.P.S.R.verified(A.A.OUT, A.PIN)
    _, prev, photo = A.A.R.read()
    meta = json.loads(T.pinned(MANIFEST,PIN))
    if (set(meta["files"]) != set(photo["files"]) or old["qualified_ids"]
            or old["matching_radius_arcsec"] is not None):
        raise ValueError("changed scope")
    seed = F.read_results(A.A.OUT)["provenance"]["seed"]
    cfg = dict(parent=A.PIN, manifest=F.digest(MANIFEST), photometry=F.digest(A.A.R.STAMP),
               envelope="per-axis printed half increments plus half binary32 steps",
               origin="dual-image combined infrared detection")
    prov = F.collect(seed=seed,config=cfg,dataset_version="3D-HST detection v4.0/"+PIN,
                     entry_point=__file__,repo_root=ROOT)
    out = {k:field(k,r,photo["files"][k],prev["counts"][k]["total"])
           for k,r in meta["files"].items()}
    if before!=F.code_fingerprint(ROOT) or prov["git_dirty"]:
        raise ValueError("producer changed")
    sizes = [sum(x["size"] for x in m["files"].values()) for m in (meta,photo)]
    result = dict(fields=out, detection_bytes=sizes[0], combined_bytes=sum(sizes),
                  qualified_ids=[], matching_radius_arcsec=None)
    F.write_results(OUT,results=result,provenance=prov)
    for k,v in out.items():
        print(k,{key:value for key,value in v.items() if key!="extractor_schema"})
    print(sizes, sum(sizes))


if __name__=="__main__":
    run()
