"""D-468. Audit cached ESO metadata only. No network or FITS reader."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from html import unescape
from io import StringIO
import json
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_refsdal_ancestry_report as parent

D = parent.prior.D
F = D.F
CACHE = ROOT / "logs/private/d468"
OUT = ROOT / "results/p6/s3_refsdal_ob2_v1.json"
MANIFEST = ROOT / "data/manifests/d468_ob2_v1.yaml"
MODES = ("Raw2Raw", "Raw2Master")
ACQ = "ACQUISITION"
SCI = "SCIENCE"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(key, cfg, receipts):
    path = CACHE / (key + ".csv")
    meta = json.loads(path.with_suffix(".json").read_text())
    req = meta["request"]
    body = path.read_bytes()
    require(req["endpoint"] == cfg["tap"] and "dbo.raw" in req["params"]["QUERY"]
            and meta["sha256"] == F.digest(path) and meta["bytes"] == len(body)
            and body.endswith(b"\n"), "invalid TAP receipt")
    rows = list(csv.DictReader(StringIO(body.decode())))
    require(0 < len(rows) < req["params"]["MAXREC"] and
            all(None not in row and None not in row.values() for row in rows), "truncated TAP")
    receipts[path.name] = meta
    return rows


def text_payload(kind, key, cfg, receipts):
    require(re.fullmatch(r"(?:XSHOO|M\.XSHOOTER)\.[0-9T:.\-]+", key), "invalid file ID")
    path = CACHE / (kind + "_" + key)
    url = (cfg["header"] + key if kind == "hdr" else cfg["cal"] + key + "&mode=" + kind)
    receipts[path.name] = dict(request=url, sha256=F.digest(path), bytes=path.stat().st_size)
    return path.read_text()


def header(text, key):
    # ESO's HTML header display. Read only the primary header.
    cards = {}
    for line in unescape(text).splitlines():
        if line.strip() == "END":
            break
        if "=" in line:
            k, v = line.split("=", 1)
            name = k.strip().removeprefix("HIERARCH ESO ")
            cards[name] = v.split(" /", 1)[0].strip().strip("'").strip()
    else:
        raise ValueError("incomplete header")
    require(cards.get("ARCFILE") == key + ".fits", "wrong header")
    return cards


def association(text, key, mode):
    tree = ET.fromstring(text)
    require(tree.tag == "association" and tree.get("mode") == mode and
            tree.get("category") == "SCI_SLIT_NOD_VIS", "wrong pipeline or fallback")
    main = [x.attrib["name"] for x in tree.findall("mainFiles/file")]
    require(key in main and len(main) == len(set(main)), "wrong siblings")
    # Retain direct categories separately from the full dependency union.
    direct = defaultdict(list)
    for node in tree.findall("./associatedFiles/association"):
        direct[node.attrib["category"]].extend(
            x.attrib["name"] for x in node.findall("mainFiles/file"))
    flags = set()
    for node in tree.iter("association"):
        require(node.get("complete") == "true" and node.get("match") in (None, "calib_plan", "N/A")
                and node.get("certified") in ("true", "false")
                and (node.get("type") == "auxiliary" or node.get("certified") == "true"),
                "missing, uncertified or extended calibration")
        flags.add(tuple(node.attrib.get(k, "") for k in
                        ("category", "type", "complete", "certified", "match")))
    return dict(main=sorted(main), direct={k: sorted(v) for k, v in direct.items()},
                flags=[list(v) for v in sorted(flags)],
                messages=["".join(e.itertext()) for e in tree.iter("message")],
                dependencies=sorted({x.attrib["name"] for x in tree.iter("file")} - set(main)))


def selected(cards, fields):
    return {k: cards[k] for k in fields.split("|")}


def snapshot(cfg):
    receipts = {}
    tables = {k: table(k, cfg, receipts) for k in ("locator", "ob2", "nightcheck", "stdnight")}
    frames, trees, responses = {}, {}, set()
    for r in tables["ob2"]:
        key = r["dp_id"]
        require(key not in frames, "duplicate frame")
        fields = "date_obs ob_id ob_name prog_id instrument telescope target dp_cat dp_type release_date"
        if r["dp_cat"] in (ACQ, SCI):
            fields += " exposure tpl_expno tpl_nexp tpl_id tpl_start ra_pnt dec_pnt dp_tech filter_path"
            h = header(text_payload("hdr", key, cfg, receipts), key)
            names = "OBS ID|OBS START|OBS PROG ID|TPL ID|TPL EXPNO|TPL START|SEQ ARM|ADA POSANG|EXPTIME|RA|DEC"
            if r["dp_cat"] == ACQ:
                names += ("|INS FILT1 NAME|SEQ AG XCEN|SEQ AG YCEN|CRVAL1|CRVAL2|CRPIX1|CRPIX2"
                          "|CD1_1|CD1_2|CD2_1|CD2_2|CTYPE1|CTYPE2")
            else:
                names += ("|SEQ NOD THROW|SEQ CUMOFF Y|SEQ CUMOFF X|SEQ JITTER WIDTH"
                          "|INS OPTI4 NAME|TEL PARANG START|TEL PARANG END|SEQ CUMOFF RA|SEQ CUMOFF DEC")
                for index in range(1, 5):
                    names += f"|INS ADC{index} MODE|INS ADC{index} SWSIM"
            if h["SEQ ARM"] == "VIS":
                trees[key] = {m: association(text_payload(m, key, cfg, receipts), key, m)
                              for m in MODES}
                responses.update(trees[key]["Raw2Master"]["direct"]["RESPONSE_MERGE1D_SLIT_VIS"])
        frames[key] = {k: r[k] for k in fields.split()}
        if r["dp_cat"] in (ACQ, SCI):
            frames[key]["header"] = selected(h, names)
    require(len(responses) == 1, "response history changed")
    response = responses.pop()
    master = header(text_payload("hdr", response, cfg, receipts), response)
    raw = sorted(v.removesuffix(".fits") for k, v in master.items()
                 if re.fullmatch(r"PRO REC1 RAW\d+ NAME", k))
    std = {r["dp_id"]: selected(r, "ob_id|target|dp_cat|dp_type|date_obs|release_date|origfile")
           for r in tables["stdnight"] if r["dp_id"] in raw}
    loc = [r["dp_id"] for r in tables["locator"] if r["ob_id"] == cfg["ob_id"]]
    return dict(receipts=receipts, frames=frames, located=loc, night=tables["nightcheck"],
                trees=trees, response=response, response_raw=raw, standard=std,
                master=selected(master, "OBS ID|PRO CATG|INS OPTI4 NAME|OBS TARG NAME|SEQ ARM"))


def sky_offset(ra, dec, origin, pa):
    """Exact gnomonic projection. +along follows PA, +across follows PA+90."""
    a, b, a0, b0, p = map(math.radians, (ra, dec, *origin, pa))
    cosine = math.cos(a - a0)
    den = math.sin(b0)*math.sin(b) + math.cos(b0)*math.cos(b)*cosine
    require(den > 0, "outside tangent plane")
    east = math.cos(b)*math.sin(a - a0)
    north = math.cos(b0)*math.sin(b) - math.sin(b0)*math.cos(b)*cosine
    scale = 3600 * 180 / math.pi / den
    return [round(scale * (east*math.sin(p) + north*math.cos(p)), 5),
            round(scale * (east*math.cos(p) - north*math.sin(p)), 5)]


def acq_radec(h, index_shift=0):
    """Invert the nominal linear TAN WCS at the recorded slit pixel."""
    require((h["CTYPE1"], h["CTYPE2"]) == ("RA---TAN", "DEC--TAN"), "unknown WCS")
    x, y = (float(h["SEQ AG " + k + "CEN"]) + index_shift - float(h["CRPIX" + i])
            for k, i in zip("XY", "12"))
    u, v = (math.radians(float(h["CD" + i + "_1"])*x + float(h["CD" + i + "_2"])*y)
            for i in "12")
    ref = math.radians(float(h["CRVAL2"]))
    d = math.cos(ref) - v*math.sin(ref)
    return (float(h["CRVAL1"]) + math.degrees(math.atan2(u, d)),
            math.degrees(math.atan2(math.sin(ref) + v*math.cos(ref), math.hypot(d, u))))


def centre(p):
    def sex(s):
        h, m, sec = map(float, s.lstrip("+-").split(":"))
        return (-1 if s.startswith("-") else 1) * (h + m/60 + sec/3600)
    return (15*sex(p["ra_hms"]), sex(p["dec_dms"]))


def check_trees(w, pairs, acq):
    require(set(w["trees"]) == set().union(*map(set, pairs)), "incomplete VIS links")
    std = w["standard"]
    response = w["master"]
    require(response["PRO CATG"] == "RESPONSE_MERGE1D_SLIT_VIS" and
            response["SEQ ARM"] == "VIS" and std and sorted(std) == w["response_raw"]
            and all(r["ob_id"] == response["OBS ID"] and r["target"] == response["OBS TARG NAME"]
                    and "_VIS_" in r["origfile"] and r["dp_type"] == "STD,FLUX"
                    and r["dp_cat"] == "CALIB" for r in std.values()), "standard mismatch")
    shared = {}
    for mode in MODES:
        links = []
        for first, second in pairs:
            a = w["trees"][first][mode]
            require(a == w["trees"][second][mode] and a["main"] == sorted((first, second)),
                    "association crosses templates")
            require(not a["messages"] and a["flags"] and all(
                complete == "true" and (cert == "true" or kind == "auxiliary")
                for _, kind, complete, cert, _ in a["flags"]), "unresolved calibration")
            direct = a["direct"]
            require(direct["ACQ_IMAGE"] == sorted(acq) and direct["AFC_ATT_VIS"] and
                    all(k in w["frames"] and w["frames"][k]["dp_type"] == "LAMP,AFC"
                        for k in direct["AFC_ATT_VIS"]), "auxiliary mismatch")
            if mode == "Raw2Master":
                require(direct["RESPONSE_MERGE1D_SLIT_VIS"] == [w["response"]], "wrong master")
            else:
                require(direct["STD_FLUX_SLIT_NOD_VIS"] == sorted(std), "wrong standard")
            links.append(set(a["dependencies"]))
        shared[mode] = sorted(set.intersection(*links))
    return shared


def measure(cfg, w):
    p = cfg["published"]
    frames = w["frames"]
    counts = Counter((r["ob_id"], r["dp_cat"], r["dp_type"]) for r in frames.values())
    tally = {(r["ob_id"], r["dp_cat"], r["dp_type"]): int(r["nrows"]) for r in w["night"]}
    require(sorted(frames) == sorted(w["located"]) and len(tally) == len(w["night"])
            and dict(counts) == tally, "incomplete night inventory")
    release = datetime.fromisoformat(cfg["metadata_utc"]).replace(tzinfo=timezone.utc)
    require(all(datetime.fromisoformat(r["release_date"].replace("Z", "+00:00")) < release
                for r in [*frames.values(), *w["standard"].values()]), "unknown release")
    origin = centre(p)
    group = defaultdict(list)
    acq, starts = {}, set()
    for key in sorted(frames):
        r = frames[key]
        require(all(r[k] == cfg[k] for k in ("instrument", "telescope", "ob_id", "ob_name", "target"))
                and r["prog_id"].split("(")[0] == p["programme"], "wrong observation")
        if r["dp_cat"] == "CALIB":
            require(r["dp_type"] == "LAMP,AFC", "unknown calibration")
            continue
        h = r["header"]
        starts.add(h["OBS START"])
        require(float(r["ra_pnt"]) == float(h["RA"]) and
                float(r["dec_pnt"]) == float(h["DEC"]), "pointing mismatch")
        require(all(r[a] == h[b] for a, b in (
            ("ob_id", "OBS ID"), ("prog_id", "OBS PROG ID"), ("tpl_start", "TPL START"),
            ("tpl_id", "TPL ID"), ("tpl_expno", "TPL EXPNO"))) and
            -float(h["ADA POSANG"]) == p["pa_deg"] and
            float(r["exposure"]) == float(h["EXPTIME"]) > 0, "header mismatch")
        if r["dp_cat"] == ACQ:
            require(h["SEQ ARM"] == "AGC" and h["INS FILT1 NAME"] == r["filter_path"],
                    "acquisition filter")
            acq[key] = [sky_offset(*acq_radec(h, shift), origin, p["pa_deg"]) for shift in (0, 1)]
        else:
            require(r["dp_cat"] == SCI and r["dp_tech"] == "ECHELLE,SLIT,NODDING"
                    and r["dp_type"] == "OBJECT" and
                    float(h["SEQ NOD THROW"]) == p["nod_throw_arcsec"], "not a target nod")
            group[r["tpl_start"]].append(key)
    require(acq and len(starts) == 1 and next(iter(starts))[:10] == p["date_utc"],
            "missing acquisition or multiple executions")
    ref = frames[max(acq)]
    reference = (float(ref["ra_pnt"]), float(ref["dec_pnt"]))
    residuals, adc = {}, set()
    pairs, points, totals = [], {}, Counter()
    for keys in group.values():
        seq = [frames[k] for k in keys]
        hs = [r["header"] for r in seq]
        require([int(r["tpl_expno"]) for r in seq] == list(range(1, len(seq)+1))
                and all(int(r["tpl_nexp"]) == len(seq) for r in seq)
                and [h["SEQ ARM"] for h in hs] == ["UVB", "VIS", "NIR"] * 2,
                "incomplete science template")
        for r, h in zip(seq, hs):
            totals[h["SEQ ARM"]] += float(r["exposure"])
            adc.update((h[f"INS ADC{i} MODE"], h[f"INS ADC{i} SWSIM"]) for i in range(1, 5))
        pair = [k for k in keys if frames[k]["header"]["SEQ ARM"] == "VIS"]
        pairs.append(pair)
        for i, key in enumerate(pair):
            r = frames[key]
            h = r["header"]
            require(all(x["SEQ CUMOFF Y"] == h["SEQ CUMOFF Y"] for x in hs[3*i:3*i+3])
                    and float(h["SEQ CUMOFF X"]) == 0 and
                    float(h["SEQ CUMOFF Y"]) * (1 - 2*i) > 0, "inconsistent nod")
            width, length = map(float, h["INS OPTI4 NAME"].split("x"))
            require(width == p["vis_width_arcsec"] and length > 0, "unexpected VIS slit")
            point = (float(r["ra_pnt"]), float(r["dec_pnt"]))
            points[key] = sky_offset(*point, origin, p["pa_deg"])
            north, east = sky_offset(*point, reference, 0)
            residuals[key] = round(math.hypot(east - float(h["SEQ CUMOFF RA"]),
                                              north - float(h["SEQ CUMOFF DEC"])), 5)
    require(len(points) == p["n_nods"], "incomplete observation block")
    shared = check_trees(w, pairs, acq)
    # Intersection in commanded along-slit coordinates only. This says
    # nothing about absolute sky registration, illumination or usable area.
    radii, offsets = [], []
    for k in points:
        h = frames[k]["header"]
        radii.append(float(h["INS OPTI4 NAME"].split("x")[1])/2)
        offsets.append(float(h["SEQ CUMOFF Y"]))
    overlap = max(0, min(y+r for y, r in zip(offsets, radii))
                  - max(y-r for y, r in zip(offsets, radii)))
    all_inputs = set().union(*(v["dependencies"] for modes in w["trees"].values()
                               for v in modes.values()))
    between = [k for k, r in frames.items() if r["dp_type"] == "LAMP,AFC" and
               frames[pairs[0][1]]["date_obs"] < r["date_obs"] < frames[pairs[-1][0]]["date_obs"]]
    return dict(pairs=pairs, vis=points, acquisition=acq, shared=shared, seconds=dict(totals),
                between_afc=sorted(between), linked_between=sorted(all_inputs.intersection(between)),
                overlap_arcsec=round(overlap, 6), relative_residual_arcsec=residuals,
                adc_mode_swsim=[list(pair) for pair in sorted(adc)])


def frozen(cfg):
    m, _, _, _ = parent.prior.verify()
    _, frame = D.S.old.P.verified(D.S.OUT, D.L.G.RESULT)
    _, links = D.S.old.P.verified(D.L.OUT, D.R.PIN)
    _, ids = D.S.old.P.verified(D.OUT, parent.prior.PIN)
    _, cubes, _, _, eso, _ = parent.lineage(cfg["field"], m["matches"], frame["intersections"],
                                             links["links"], ids["programmes"])
    history = set().union(*links["links"].values())
    return dict(block=min(cubes), muse_ids=sorted(eso), same_ob_token=cfg["ob_id"] in eso,
                same_token_in_graph=cfg["ob_id"] in history)


def config():
    return dict(yaml.safe_load(MANIFEST.read_text()), manifest_sha256=F.digest(MANIFEST),
                frame=D.L.G.RESULT, links=D.R.PIN, identity=parent.prior.PIN)


def archive():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    cfg = config()
    w = snapshot(cfg)
    result = dict(metadata=w, measurements=measure(cfg, w), field=frozen(cfg))
    prov = F.collect(seed=0, config=cfg, entry_point=__file__, repo_root=ROOT,
                     dataset_version="ESO-XSHOOTER-OB2-metadata-" + cfg["metadata_utc"])
    require(not prov["git_dirty"] and before == F.code_fingerprint(ROOT) and cfg == config(),
            "dirty run")
    F.write_results(OUT, results=result, provenance=prov)
    print(OUT)


if __name__ == "__main__":
    archive()
