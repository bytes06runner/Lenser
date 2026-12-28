"""D-463. Metadata only. The survey's shared cube is the finest allowed block."""
from concurrent.futures import ThreadPoolExecutor
import csv
from io import StringIO
import hashlib
import re
import math
from pathlib import Path
import subprocess
import numpy as np
import sys
from urllib.parse import urlencode

from astropy.coordinates import SkyCoord
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_report as P, s3_fields_report as extra
from lenser.provenance import DEFAULT_PACKAGES

F = P.F
MACS = ROOT / "configs/p6_s3_counterimage_v1.yaml"
INPUT = ROOT / "data/manifests/d463_fields_v1.yaml"
OUT = ROOT / "results/p6/s3_muse_fields_v1.json"
RAW = ROOT / "data/raw/d463_tap"
TAP = "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync"
PARAMS = dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC=50000)
COLS = ("o.observationID,o.proposal_id,o.instrument_name,o.algorithm_name,p.productID,"
        "p.energy_bandpassName,p.position_bounds,p.time_exposure")


def roster(info):
    rows = info["fields"]
    if (not rows or len(rows) != info["published_fields"]
            or len({name for name, _, _ in rows}) != len(rows)):
        raise ValueError("incomplete or duplicate field registry")
    if not (0 < info["side_arcmin"] * 60 / math.sqrt(2) + info["max_shift_arcsec"]
            <= info["cone_arcsec"]):
        raise ValueError("insufficient query radius")
    out = {}
    for name, ra, dec in rows:
        sky = SkyCoord(ra, dec, unit=("hourangle", "deg"), frame="icrs")
        out[name] = [float(sky.ra.deg), float(sky.dec.deg)]
    if len(set(map(tuple, out.values()))) != len(out):
        raise ValueError("duplicate directions")
    return out


def setup():
    cfg, prior = P.verified(F.OUT, P.PIN)
    info = yaml.safe_load(INPUT.read_text())
    # Use the existing field vetoes and checksum checks. A failed veto removes
    # a whole field. No object list, pixels or reserved rows are needed here.
    _, older = P.verified(extra.S.OUT, extra.PIN)
    if older["metadata_sha256"] != prior["metadata_sha256"]:
        raise ValueError("changed field metadata")
    old_centres = [r["center_deg"] for r in older["field_checks"].values()]
    old_centres.extend([cfg["center_deg"], yaml.safe_load(MACS.read_text())["center_deg"]])
    fields = {}
    for name, xy in roster(info).items():
        screen = F.ledger(dict(cfg, center_deg=xy, side_arcmin=info["side_arcmin"]))
        for key in ("metadata_sha256", "parent", "design", "outside_k1"):
            if screen[key] != prior[key]:
                raise ValueError("changed prior inventory")
        # Also flag proximity to all D-435/436 pointings and the retired D-460
        # centre. The cap is a flag around MACS1206, not a validated footprint.
        extra_margin = (F.minimum_separation(xy, old_centres)
                        - prior["candidate_radius_deg"] - screen["candidate_radius_deg"])
        fields[name] = dict(center=xy, vetoes=screen["fields"], other_margin=extra_margin,
                            radius=screen["candidate_radius_deg"],
                            clear=screen["clear"] and extra_margin > 0)
    return cfg, prior, info, fields


def query(xy, radius, count=False):
    columns = "COUNT(*) AS nrows" if count else COLS
    return (f"SELECT {columns} FROM caom2.Observation AS o JOIN caom2.Plane AS p "
            "ON o.obsID=p.obsID WHERE o.collection='HST' AND o.algorithm_name='exposure' "
            f"AND 1=INTERSECTS(p.position_bounds,CIRCLE('ICRS',{xy[0]:.8f},{xy[1]:.8f},{radius/3600:.10f})) "
            "AND p.energy_bandpassName LIKE '%F814W%' AND o.instrument_name='ACS/WFC'")


def read_csv(blob, count):
    reader = csv.DictReader(StringIO(blob.decode("utf-8-sig")))
    names = ["nrows"] if count else [col.split(".")[-1] for col in COLS.split(",")]
    if reader.fieldnames != names or not blob.endswith(b"\n"):
        raise ValueError("unexpected TAP response")
    rows = list(reader)
    if any(None in r or None in r.values() for r in rows) or len(rows) >= PARAMS["MAXREC"]:
        raise ValueError("incomplete rows")
    if count:
        if len(rows) != 1 or not rows[0]["nrows"].isdigit():
            raise ValueError("missing count")
        return int(rows[0]["nrows"])
    return rows


ARCHIVE = "499a9b9c7bdaf2ac3c1ac51e98729cfead43c9e5"


def receipts():
    """D-463 is a closed snapshot. A new query requires a new study."""
    config, _ = P.verified(OUT, ARCHIVE)
    if config["endpoint"] != TAP or config["parameters"] != PARAMS:
        raise ValueError("changed TAP endpoint or parameters")
    return config["receipts"]


def verify_request(records, path, name, q, blob=None):
    record = records.get(path.name)
    if not record or record["field"] != name or record["query"] != q:
        raise ValueError("request differs from archived field or query")
    if blob is not None and (len(blob) != record["bytes"]
                             or hashlib.sha256(blob).hexdigest() != record["sha256"]):
        raise ValueError("response differs from archived payload")


def fetch():
    _, _, info, fields = setup()
    records = receipts()
    RAW.mkdir(exist_ok=True, parents=True)

    def request(item):
        index, name = item
        if not fields[name]["clear"]:
            print("Veto", name, flush=True)
            return
        for count in (False, True):
            path = RAW / f"{index:02d}_{'count' if count else 'rows'}.csv"
            q = query(fields[name]["center"], info["cone_arcsec"], count)
            verify_request(records, path, name, q)
            if path.exists():
                blob = path.read_bytes()
                verify_request(records, path, name, q, blob)
                read_csv(blob, count)
                continue
            url = TAP + "?" + urlencode(dict(QUERY=q, **PARAMS))
            result = subprocess.run(["curl", "-fsS", "--max-time", "80",
                                     "--max-filesize", "1500000", url], capture_output=True)
            if result.returncode:
                print(name, count, result.stderr[:100], flush=True)
                continue
            try:
                data = read_csv(result.stdout, count)
            except ValueError:
                print(name, count, "schema error", result.stdout[:120], flush=True)
                continue
            verify_request(records, path, name, q, result.stdout)
            with path.open("xb") as stream:
                stream.write(result.stdout)
            print(name, count, data if count else len(data), flush=True)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(request, enumerate(fields)))
    # Fail explicitly on a timeout or incomplete task. A later fetch resumes.
    snapshot(fields, info)


def exposures(rows, expected):
    """Only an exposure pair can enter the intersection inventory."""
    if expected != len(rows):
        raise ValueError("separate count disagrees")
    pairs = {}
    for r in rows:
        uid = r["observationID"]
        kind = r["productID"].removeprefix(uid + "-")
        if (not re.fullmatch("j[a-z0-9]{8}", uid)
                or kind not in {"CALIBRATED", "RAW_STANDARD"}
                or r["productID"] != uid + "-" + kind
                or r["algorithm_name"] != "exposure" or r["instrument_name"] != "ACS/WFC"
                or r["energy_bandpassName"] != "F814W" or not r["proposal_id"].isdigit()
                or not 0 < float(r["time_exposure"]) < math.inf
                or not r["position_bounds"].startswith("polygon ")):
            raise ValueError("unexpected exposure metadata")
        group = pairs.setdefault(uid, {})
        if kind in group:
            raise ValueError("repeated product")
        group[kind] = {k: v for k, v in r.items() if k != "productID"}
    for pair in pairs.values():
        if len(pair) != 2 or pair["RAW_STANDARD"] != pair["CALIBRATED"]:
            raise ValueError("inconsistent or missing pair")
    return {uid: pair["CALIBRATED"]["proposal_id"] for uid, pair in sorted(pairs.items())}


def pairwise(fields):
    from itertools import combinations
    return {a+" / "+b: F.minimum_separation(x["center"], [y["center"]])
            - x["radius"] - y["radius"]
            for (a, x), (b, y) in combinations(fields.items(), 2)}


def components(hits):
    """Conditional partition if all overlapping exposure lists are kept intact."""
    linked, programs = {}, {}
    for name, roots in hits.items():
        for uid, program in roots.items():
            if programs.setdefault(uid, program) != program:
                raise ValueError("inconsistent exposure identity")
            linked.setdefault(uid, set()).add(name)
    left = {name for name, roots in hits.items() if roots}
    groups = []
    while left:
        todo, group = {min(left)}, set()
        while todo:
            name = todo.pop()
            group.add(name)
            for uid in hits[name]:
                todo.update(linked[uid] - group)
        groups.append(sorted(group))
        left -= group
    return groups


def bound(info, fields, hits, n):
    if (len(fields) != info["published_fields"] or
            set(hits) != {k for k, v in fields.items() if v["clear"]}):
        raise ValueError("incomplete survey or unauthorized field")
    groups = components(hits)
    # Even allow unverified coverage and all exposures to be independently usable.
    limit = min(info["parent_galaxies"], len(hits))
    return dict(robust_cap=limit, minimum_gap=max(0, n-limit), geometry=n,
                distinct_exposures=len({r for roots in hits.values() for r in roots}),
                intersections=sum(map(len, hits.values())), fields_with_hits=sum(map(bool, hits.values())),
                stack_cap=min(limit, len(groups)), stacks=groups)


def check_pointing(xy, radius, row):
    """Reject impossible cached pointings. This bounding cap is not a pixel mask."""
    vertices = np.array(row["position_bounds"].split()[1:], dtype=float).reshape(-1, 2)
    if len(vertices) < 3:
        raise ValueError("short footprint")
    F.minimum_separation(xy, vertices)
    # A small spherical cap around the first vertex contains all minor
    # arcs of this camera footprint, including nonconvex chip outlines.
    corner = vertices[0]
    diameter = max(F.minimum_separation(corner, [v]) for v in vertices[1:])
    if not 0 < diameter < 90 or F.minimum_separation(xy, [corner]) > diameter + radius/3600:
        raise ValueError("incompatible pointing")


def snapshot(fields, info):
    hits, records = {}, receipts()
    for index, (name, field) in enumerate(fields.items()):
        if not field["clear"]:
            continue
        items = []
        for count in (False, True):
            path = RAW / f"{index:02d}_{'count' if count else 'rows'}.csv"
            blob = path.read_bytes()
            q = query(field["center"], info["cone_arcsec"], count)
            verify_request(records, path, name, q, blob)
            items.append(read_csv(blob, count))
        hits[name] = exposures(*items)
        for row in items[0]:
            check_pointing(field["center"], info["cone_arcsec"], row)
    if set(records) != {p.name for p in RAW.glob("*.csv")} or set(hits) != {r["field"] for r in records.values()}:
        raise ValueError("unexpected cached response")
    return hits, records


def intake():
    cfg, prior, info, fields = setup()
    hits, receipts = snapshot(fields, info)
    design = dict(extra_pin=extra.PIN, extra_sha256=F.digest(extra.S.OUT),
                  cluster_config_sha256=F.digest(MACS), literature=info, literature_sha256=F.digest(INPUT), parent=P.PIN,
                  parent_sha256=F.digest(F.OUT), previous=prior["metadata_sha256"],
                  endpoint=TAP, parameters=PARAMS, receipts=receipts)
    return cfg, design, dict(fields=fields, hits=hits,
        pairwise=pairwise(fields),
        summary=bound(info, fields, hits, prior["design"]["geometry"]))


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    cfg, design, results = intake()
    prov = F.collect(seed=cfg["seed"], config=design, entry_point=__file__,
                     dataset_version="MUSEQuBES-CADC/" + F.digest(INPUT),
                     packages=(*DEFAULT_PACKAGES, "astropy"), repo_root=ROOT)
    if prov["git_dirty"] or before != F.code_fingerprint(ROOT):
        raise ValueError("unclean run")
    F.write_results(OUT, results=results, provenance=prov)
    print(results["summary"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--verify-cache"]:
        _, config, data = intake()
        if (config, data) != P.verified(OUT, ARCHIVE):
            raise ValueError("local reconstruction differs from archive")
        print("Verified cached responses, field screens and capacity.")
    elif sys.argv[1:] == ["--fetch"]:
        fetch()
    elif sys.argv[1:] == ["--archive"]:
        run()
    else:
        raise SystemExit("Use --verify-cache for the local replay or --fetch to recover missing pinned metadata")
