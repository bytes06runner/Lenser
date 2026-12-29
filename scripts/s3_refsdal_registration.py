"""D-469. Offline Gaia feasibility screen. Never open pixels or fit astrometry."""
import csv
from datetime import datetime
from hashlib import sha256
from io import StringIO
from itertools import combinations, product
import json
from pathlib import Path
import sys
from urllib.parse import parse_qsl, urlsplit

import numpy as np
import yaml
from astropy import units as u
from astropy.coordinates import FK5, SkyCoord, get_body_barycentric
from astropy.time import Time
from astropy.utils import iers

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_refsdal_ob2_report as parent
from lenser.provenance import DEFAULT_PACKAGES

S = parent.S
F, require = S.F, S.require
CACHE = ROOT / "logs/private/d469"
OUT = ROOT / "results/p6/s3_refsdal_registration_v1.json"
MANIFEST = ROOT / "data/manifests/d469_reference_v1.yaml"
PROTOCOL = ROOT / "docs/research/P6_D469_protocol.md"
COLUMNS = "source_id,ref_epoch,ra,dec,parallax,pmra,pmdec,astrometric_params_solved"
EXTRA = ("NAXIS1", "NAXIS2", "RADECSYS", "EQUINOX", "DATE-OBS", "INS FILT1 ID",
         "INS FILT1 NO", "ADA GUID RA", "ADA GUID DEC", "TEL TARG ALPHA", "TEL TARG DELTA")
ENDPOINT = {"async9": "https://gea.esac.esa.int/tap-server/tap/async",
            "gavo": "https://dc.g-vo.org/tap/sync"}


def config():
    c = yaml.safe_load(MANIFEST.read_text())
    require(c["parent"] == parent.PIN and c["fit_stars"] == c["check_stars"] == 3,
            "wrong parent or triangle rule")
    return dict(**c, manifest_sha256=F.digest(MANIFEST), protocol_sha256=F.digest(PROTOCOL))


def headers():
    _, w, m, _ = parent.verify()
    keys = sorted(m["acquisition"])
    require(len(keys) == 2, "unexpected acquisitions")
    return {k: w["frames"][k]["header"] for k in keys}, w["receipts"]


def snapshot():
    heads, receipts = headers()
    extra, tables = {}, {}
    for k in heads:
        path = S.CACHE / ("hdr_" + k)
        require(F.digest(path) == receipts["hdr_" + k]["sha256"], "ESO receipt mismatch")
        cards = S.header(path.read_text(), k)
        extra[k] = S.selected(cards, "|".join(EXTRA))
    for source, part in product(ENDPOINT, ("count", "stars")):
        key = source + "_" + part
        path = CACHE / (key + ".csv")
        if source == "async9":
            meta = json.loads(path.with_suffix(".json").read_text())
        else:
            url, utc = path.with_suffix(".url").read_text().splitlines()
            meta = dict(utc=utc, spec=dict(endpoint=url.split("?")[0],
                                          params=dict(parse_qsl(urlsplit(url).query))))
        blob = path.read_bytes()
        tables[key] = dict(**meta, csv=blob.decode("ascii"), sha256=sha256(blob).hexdigest())
    return dict(extra=extra, tables=tables, credit="ESA/Gaia/DPAC")


def read_table(item, source, part, c, h):
    mirror = source == "gavo"
    cols = COLUMNS.replace("ref_epoch,", "") if mirror else COLUMNS
    select = cols if part == "stars" else "COUNT(*) AS nrows"
    table = "gaia.dr3lite" if mirror else c["release"]
    cone = f"{h['CRVAL1']},{h['CRVAL2']},{c['radius_deg']}"
    query = (f"SELECT {select} FROM {table} WHERE 1=CONTAINS(POINT('ICRS',ra,dec),"
             f"CIRCLE('ICRS',{cone}))")
    params = dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC=1000, QUERY=query)
    if mirror:
        params["MAXREC"] = str(params["MAXREC"])
    require(item["spec"] == dict(endpoint=ENDPOINT[source], params=params)
            and datetime.fromisoformat(item["utc"]).utcoffset().total_seconds() == 0,
            "unexpected Gaia request")
    body = item["csv"]
    require(body.endswith("\n") and sha256(body.encode("ascii")).hexdigest() == item["sha256"],
            "invalid Gaia receipt")
    reader = csv.DictReader(StringIO(body))
    rows = list(reader)
    require(len(rows) < int(params["MAXREC"]) and
            all(None not in r and None not in r.values() for r in rows), "truncated table")
    if part == "count":
        require(reader.fieldnames == ["nrows"] and len(rows) == 1, "missing count")
        return int(rows[0]["nrows"])
    require(reader.fieldnames == cols.split(","), "wrong Gaia columns")
    indexed = {int(r["source_id"]): r for r in rows}
    require(len(indexed) == len(rows), "repeated ID")
    return indexed


def catalogue(bundle, c, h):
    tables = {}
    for source in ENDPOINT:
        n, rows = (read_table(bundle["tables"][source+"_"+p], source, p, c, h)
                   for p in ("count", "stars"))
        require(n == len(rows), "total does not reconcile")
        tables[source] = rows
    main, copy = tables["async9"], tables["gavo"]
    require(main.keys() == copy.keys(), "mirror identity mismatch")
    centre = SkyCoord(float(h["CRVAL1"]), float(h["CRVAL2"]), unit="deg")
    for key, r in main.items():
        require(float(r["ref_epoch"]) == c["epoch_tcb_jyear"], "wrong epoch")
        pos = SkyCoord(float(r["ra"]), float(r["dec"]), unit="deg")
        require(centre.separation(pos).deg <= c["radius_deg"], "outside cone")
        for col, x in copy[key].items():
            if col in ("parallax", "pmra", "pmdec") and x:
                # The lite mirror stores these quantities in single precision.
                ok = bool(r[col]) and np.float32(x) == np.float32(r[col])
            else:
                ok = x == r[col]
            require(ok, "mirrored field mismatch")
    return main


def shift(ra, dec, pmra, pmdec, parallax, years, earth):
    """First-order unit vector. pmra is mu_alpha*, angles in mas except RA/Dec in degrees."""
    a, d = np.deg2rad([ra, dec])
    n = np.array([np.cos(d)*np.cos(a), np.cos(d)*np.sin(a), np.sin(d)])
    east = np.array([-np.sin(a), np.cos(a), 0.])
    north = np.cross(n, east)
    tangent = years*(pmra*east + pmdec*north) - parallax*(earth - n*(n @ earth))
    vec = n + np.deg2rad(tangent / 3_600_000)
    return vec / np.linalg.norm(vec)


def project(rows, c, h):
    require((h["RADECSYS"], float(h["EQUINOX"]), h["CTYPE1"], h["CTYPE2"])
            == ("FK5", 2000., "RA---TAN", "DEC--TAN"), "unknown frame")
    t = Time(h["DATE-OBS"], scale="utc") + float(h["EXPTIME"]) / 2 * u.s
    earth = get_body_barycentric("earth", t, ephemeris="builtin").xyz.to_value(u.au)
    x0, y0 = (float(h["CRPIX"+i]) for i in "12")
    origin = [float(h["CRVAL"+i]) for i in "12"]
    cd = 3600*np.array([[float(h[f"CD{i}_{j}"]) for j in "12"] for i in "12"])
    # Distance to each edge along its normal in the TAN plane, even for skew CD.
    inv = np.linalg.inv(cd)
    scale = 1/np.linalg.norm(inv, axis=1)
    width, height = (int(h["NAXIS"+i]) for i in "12")
    points = {}
    for key, r in sorted(rows.items()):
        ra, dec = float(r["ra"]), float(r["dec"])
        moving = int(r["astrometric_params_solved"]) in c["solution_types"]
        values = [r[k] for k in ("pmra", "pmdec", "parallax")]
        if moving:
            require(all(values) and np.isfinite(list(map(float, values))).all(), "missing motion")
            v = shift(ra, dec, *map(float, values), t.tcb.jyear - float(r["ref_epoch"]), earth)
            sky = SkyCoord(*v, representation_type="cartesian", frame="icrs")
        else:
            require(int(r["astrometric_params_solved"]) == 3 and not any(values),
                    "unrecognized motion record")
            sky = SkyCoord(ra, dec, unit="deg")
        pos = sky.transform_to(FK5(equinox="J2000")).spherical
        north, east = S.sky_offset(pos.lon.deg, pos.lat.deg, origin, 0)
        x, y = inv @ [east, north] + [x0, y0]
        margin = min(min(x-.5, width+.5-x)*scale[0], min(y-.5, height+.5-y)*scale[1])
        points[str(key)] = (moving, x, y, margin)
    return t.utc.isot, points


def extent(h, centre, pad):
    """Tangent-plane diagonal bound plus distance between header and query centres."""
    origin = SkyCoord(float(h["CRVAL1"]), float(h["CRVAL2"]), unit="deg",
                      frame=FK5(equinox="J2000"))
    cd = 3600*np.array([[float(h[f"CD{i}_{j}"]) for j in "12"] for i in "12"])
    edges = []
    for i, units in zip("12", np.linalg.norm(np.linalg.inv(cd), axis=1)):
        p = float(h["CRPIX"+i])
        extra = pad*units
        edges.append((.5-p-extra, int(h["NAXIS"+i])+.5-p+extra))
    radius = max(np.linalg.norm(cd @ corner) for corner in product(*edges))
    return float(origin.icrs.separation(centre).arcsec + radius)



def enclosing(points, ids):
    """points is relative to the corrected slit centre. Edges do not count."""
    def cross(a, b):
        return a[0]*b[1] - a[1]*b[0]
    a, b, c = [points[i] for i in ids]
    signs = [cross(a, b), cross(b, c), cross(c, a)]
    return min(signs) > 0 or max(signs) < 0


def geometry(frames, slit, pad):
    keys = sorted(frames)
    visible = {k: {i for i, p in frames[k].items() if p[3] >= -pad} for k in keys}
    stars = {k: {i for i in visible[k] if frames[k][i][0]} for k in keys}
    common = sorted(set.intersection(*stars.values()), key=int)
    rel = {k: {i: np.array(frames[k][i][1:3]) - slit[k] for i in common} for k in keys}
    triples = [s for s in combinations(common, 3) if all(enclosing(rel[k], s) for k in keys)]
    pair = next(([list(a), list(b)] for a, b in combinations(triples, 2) if set(a).isdisjoint(b)), None)
    return dict(padding_arcsec=pad, all_counts=[len(visible[k]) for k in keys],
                common_all=len(set.intersection(*visible.values())),
                motion_counts=[len(stars[k]) for k in keys], common_motion=common,
                enclosing_triples=len(triples), partition=pair, shift_count_only=len(common) >= 2)


def measure(c, bundle):
    heads, _ = headers()
    require(heads.keys() == bundle["extra"].keys(), "unexpected frame")
    rows = catalogue(bundle, c, heads[max(heads)])
    frames, times, slit, bounds = {}, {}, {}, {}
    last = heads[max(heads)]
    centre = SkyCoord(float(last["CRVAL1"]), float(last["CRVAL2"]), unit="deg")
    for k, base in heads.items():
        require(set(bundle["extra"][k]) == set(EXTRA), "bad header projection")
        h = {**base, **bundle["extra"][k]}
        require(h["DATE-OBS"] == k.split(".", 1)[1], "date mismatch")
        with iers.conf.set_temp("auto_download", False):
            times[k], frames[k] = project(rows, c, h)
        bounds[k] = round(extent(h, centre, c["padding_arcsec"]), 5)
        require(bounds[k] < 3600*c["radius_deg"], "cone truncates padded field")
        slit[k] = [float(h["SEQ AG "+i+"CEN"]) for i in "XY"]
    screens = [geometry(frames, slit, p) for p in (0, c["padding_arcsec"])]
    return dict(midpoint_utc=times, padded_radius_bound_arcsec=bounds, catalogue=len(rows), screens=screens,
                motion=sum(x[0] for x in frames[max(heads)].values()),
                pixels={k: {i: [bool(m), round(float(x), 4), round(float(y), 4),
                                round(float(d), 5)] for i, (m,x,y,d) in points.items()}
                        for k, points in frames.items()})


def archive():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    c = config()
    bundle = snapshot()
    result = dict(inputs=bundle, measurements=measure(c, bundle))
    prov = F.collect(seed=0, config=c, entry_point=__file__, repo_root=ROOT,
                     packages=(*DEFAULT_PACKAGES, "astropy", "pyerfa", "astropy-iers-data"),
                     dataset_version="ESA-Gaia-DR3-GAVO-dr3lite-ESO-OB2")
    require(not prov["git_dirty"] and before == F.code_fingerprint(ROOT) and c == config(),
            "dirty producer")
    F.write_results(OUT, results=result, provenance=prov)
    print(OUT)


if __name__ == "__main__":
    archive()
