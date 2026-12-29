"""D-470. Trace ESO OB2 VIS calibration metadata without reading image or spectrum data."""

from collections import defaultdict
import csv
import hashlib
from io import StringIO
import json
from math import radians, sin
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_refsdal_registration_report as prior

parent = prior.S.parent
S, F, require = parent.S, parent.S.F, parent.S.require
CACHE = ROOT / "logs/private/d470"
OUT = ROOT / "results/p6/s3_refsdal_calibration_v1.json"
CATEGORIES = {"DISP_TAB_AFC_VIS", "ORDER_TAB_AFC_SLIT_VIS", "XSH_MOD_CFG_OPT_AFC_VIS"}
QC = {
    "flexure": "xshooter_flexure",
    "public": "xshooter_science_public",
    "sci": "xshooter_sci_slit",
    "mf": "xshooter_sci_mf",
}
PORTAL = "https://dataportal.eso.org/dataPortal/file/"
AG = ("INS FILT1 NAME", "INS FILT1 ID", "INS FILT1 NO")
NOD = (
    "TEL AIRM START",
    "TEL AIRM END",
    "TEL TRAK STATUS",
    "ADA GUID STATUS",
    "ADA GUID RA",
    "ADA GUID DEC",
    "INS TILT2 MODE",
    "INS TILT2 AFCX",
    "INS TILT2 AFCY",
    "INS TILT2 REFRACXST",
    "INS TILT2 REFRACYST",
    "INS TILT2 REFRACXEND",
    "INS TILT2 REFRACYEND",
)
LAMP = ("INS OPTI2 NAME", "INS OPTI4 NAME", "ADA GUID STATUS", "INS TILT2 AFCX", "INS TILT2 AFCY")


def config():
    c, _, _, _ = parent.verify()
    return dict(
        parent=parent.PIN,
        registration=prior.PIN,
        ob_id=c["ob_id"],
        programme=c["published"]["programme"],
        scope="OB2 VIS registration metadata",
    )


def keyed(rows, column):
    out = {r[column]: r for r in rows}
    require(len(out) == len(rows), "duplicate archive identifier")
    return out


def qc_rows(body):
    if body.strip() == "<b>INFO</b> <i>No Data Available</i>\n<br>":
        return []
    lines = body.splitlines()
    require(len(lines) >= 2 and lines[0].startswith("!") and lines[1].startswith("!--"), "QC response")
    cols = [c.strip() for c in lines[0].split("!")[1:]]
    require(len(set(cols)) == len(cols), "duplicate QC columns")
    rows = []
    for line in lines[2:]:
        if line.strip():
            row = dict(zip(cols, re.sub("<a .*?</a>", "link", line).split(), strict=True))
            require(row.get("arm", row.get("ins_arm")) == "VIS", "wrong QC arm")
            rows.append(row)
    return rows


def calrefs(h, step):
    # Follow category, original filename AND ESO data checksum. The numeric slots vary.
    found = {}
    for k, category in h.items():
        if re.fullmatch(step + r" CAL\d+ CATG", k) and category in CATEGORIES:
            require(category not in found, "duplicate calibration category")
            found[category] = [h[k[:-4] + "NAME"], h[k[:-4] + "DATAMD5"]]
    require(found.keys() == CATEGORIES, "incomplete master set")
    return found


def response_ref(h, step):
    matches = [
        (k[:-4], v)
        for k, v in h.items()
        if re.fullmatch(step + r" CAL\d+ CATG", k) and v.endswith("RESPONSE_MERGE1D_SLIT_VIS")
    ]
    require(len(matches) == 1, "response slot")
    key, category = matches[0]
    return [category, h[key + "NAME"], h.get(key + "DATAMD5")]


def product(h):
    item = {k: h[k] for k in ("OBS ID", "PRO CATG", "SEQ ARM", "RA", "DEC", "TPL START")}
    item["recipes"] = {}
    for k in h:
        if re.fullmatch(r"PRO REC\d+ ID", k):
            step = k[:-3]
            item["recipes"][step] = dict(
                recipe=h[k],
                pipe=h[step + " PIPE ID"],
                raw=sorted(
                    v.removesuffix(".fits")
                    for name, v in h.items()
                    if re.fullmatch(step + r" RAW\d+ NAME", name)
                ),
                masters=calrefs(h, step),
                response=response_ref(h, step),
                parameters={
                    v: h[name[:-4] + "VALUE"]
                    for name, v in h.items()
                    if re.fullmatch(step + r" PARAM\d+ NAME", name)
                },
            )
    if item["PRO CATG"] == "SCI_SLIT_FLUX_IDP_VIS":
        item["provenance"] = sorted(
            v.removesuffix(".fits") for k, v in h.items() if re.fullmatch(r"PROV\d+", k)
        )
    else:
        item["axes"] = [h["CUNIT1"], h["CUNIT2"]]
    return item


def master(h):
    item = {
        k: h[k]
        for k in (
            "OBS ID",
            "PRO CATG",
            "SEQ ARM",
            "ORIGFILE",
            "DATAMD5",
            "PRO REC1 ID",
            "PRO REC1 PIPE ID",
        )
    }
    item["raw"] = sorted(
        v.removesuffix(".fits") for k, v in h.items() if re.fullmatch(r"PRO REC1 RAW\d+ NAME", k)
    )
    item["combined"] = int(h["PRO DATANCOM"])
    item["parents"] = {
        v.removesuffix(".fits"): h[k[:-4] + "CATG"]
        for k, v in h.items()
        if re.fullmatch(r"PRO REC1 RAW\d+ NAME", k)
    }
    if h["PRO CATG"] == "RESPONSE_MERGE1D_SLIT_VIS":
        item["target"] = h["OBS TARG NAME"]
    if h["PRO CATG"] == "XSH_MOD_CFG_OPT_AFC_VIS":
        item["pipefile"] = h["PIPEFILE"]
        item["shift"] = [h["QC AFC XSHIFT"], h["QC AFC YSHIFT"]]
    return item


def snapshot():
    c, w, m, _ = parent.verify()
    receipts = {}
    vis = set(m["vis"])
    ob = str(c["ob_id"])

    def read(name, url=None):
        path = CACHE / name
        meta = path.with_suffix(".json") if name.endswith(".csv") else CACHE / (name + ".meta")
        rec = json.loads(meta.read_text())
        require(
            F.digest(path) == rec["sha256"]
            and path.stat().st_size == rec.get("bytes", path.stat().st_size),
            "receipt changed",
        )
        if url:
            require(rec["url"] == url, "wrong ESO endpoint or record")
        receipts[name] = rec
        return None if name.endswith(".pdf") else path.read_text()

    bodies = {}

    def table(name):
        body = read(name + ".csv")
        spec = receipts[name + ".csv"]["request"]
        require(spec["endpoint"] == c["tap"] and body.endswith("\n"), "TAP endpoint or payload")
        bodies[name] = body
        rows = list(csv.DictReader(StringIO(body)))
        require(
            0 < len(rows) < spec["params"]["MAXREC"]
            and all(None not in r and None not in r.values() for r in rows),
            "bad TAP row count",
        )
        return rows

    def header(k):
        if "hdr_" + k in w["receipts"]:
            f = S.CACHE / ("hdr_" + k)
            require(F.digest(f) == w["receipts"]["hdr_" + k]["sha256"], "parent header")
            return S.header(f.read_text(), k)
        return S.header(read("hdr_" + k, c["header"] + k), k)

    for name in (
        "p95.pdf",
        "drift.pdf",
        "kelly.pdf",
        "release.pdf",
        "flexure.html",
        "flexrecipe.html",
    ):
        read(name)
    instrument = keyed(table("instrument"), "dp_id")
    filters = keyed(table("filters"), "dp_id")
    lamps = {k for k, r in instrument.items() if r["seq_arm"] == "VIS" and r["dp_type"] == "LAMP,AFC"}
    raw = {}
    for group, cols in ((vis, NOD), (lamps, LAMP), (filters, AG)):
        for key in sorted(group):
            h = header(key)
            raw[key] = {
                k: h[k] for k in (*cols, "OBS ID", "OBS PROG ID", "SEQ ARM", "TPL START", "DPR TYPE")
            }
    direct = w["trees"][min(vis)]["Raw2Master"]["direct"]
    masters = {k: master(header(k)) for cat in sorted(CATEGORIES) for k in direct[cat]}
    response = {k: master(header(k)) for k in direct["RESPONSE_MERGE1D_SLIT_VIS"]}
    relations = table("prov")
    pub = {r["archive_id"] for r in relations if r["source_file"] in vis}
    files = [r for r in table("attached") if r["product_id"] in pub]
    products = {
        k: product(header(k))
        for k in sorted(
            pub | {r["archive_id"] for r in files if r["eso_category"] == "ANCILLARY.2DSPECTRUM"}
        )
    }
    summaries = {}
    for row in files:
        if row["eso_category"] == "ANCILLARY.README":
            k = row["archive_id"]
            require(row["extension"] == "TXT" and k.startswith("ADP."), "expected text only")
            body = read("text_" + k, PORTAL + k)
            summaries[k] = dict(
                grade=re.search(r"OB_GRADE:\s+(\w+)", body)[1],
                no_telluric="no telluric std was taken" in body,
            )
    logs = {}
    for key in sorted(vis | set(m["acquisition"])):
        name = key + ".NL"
        body = read("text_" + name, PORTAL + name)
        require(re.search(r"OBS.ID:\s+(\d+)", body)[1] == ob, "wrong night log")
        ids = [line.split("\t") for line in body.splitlines() if "\tXSHOO." in line]
        require(len(ids) == len({row[1] for row in ids}), "duplicate log exposure")
        logs[key] = dict(
            ids=sorted(row[1] for row in ids),
            filters={row[1]: row[3] for row in ids if row[1] in m["acquisition"]},
            no_telluric="no telluric std was taken" in body,
        )
    qc = {}
    for name, table_name in QC.items():
        body = read(name + ".reply", "https://archive.eso.org/qc1/qc1_cgi")
        params = receipts[name + ".reply"]["params"]
        require(
            params["table"] == table_name
            and params.get("filter_arm", params.get("filter_ins_arm")) == "VIS",
            "wrong QC query",
        )
        rows = qc_rows(body)
        qc[name] = dict(
            scanned=len(rows),
            rows=[
                r
                for r in rows
                if r["arcfile"].removesuffix(".fits") in instrument or r.get("ob_id") == ob
            ],
        )
    return dict(
        tap_csv=bodies,
        response=response,
        instrument=instrument,
        filters=filters,
        raw=raw,
        masters=masters,
        relations=[r for r in relations if r["archive_id"] in pub],
        files=files,
        products=products,
        summaries=summaries,
        logs=logs,
        qc=qc,
        receipts=receipts,
    )


def projection(pa, q):
    """Dot a unit vector towards the zenith with the PA+90 direction, east of north."""
    return sin(radians(q - pa))


def verify_tables(a, c, w, m):
    """Bind derived subsets to complete, ordered TAP answers, including the other visits."""

    def original(name, tail):
        receipt = a["receipts"][name + ".csv"]
        body = a["tap_csv"][name]
        require(hashlib.sha256(body.encode()).hexdigest() == receipt["sha256"], "changed TAP answer")
        req = receipt["request"]
        sql = req["params"]["QUERY"]
        require(req["endpoint"] == c["tap"] and sql.partition(" FROM ")[2] == tail, "TAP scope")
        return list(csv.DictReader(StringIO(body)))

    def quoted(ids):
        return ",".join("'" + k + "'" for k in sorted(ids))

    programme = w["frames"][min(m["vis"])]["prog_id"]
    inst = original("instrument", f"ist.xshooter WHERE ob_id={c['ob_id']} ORDER BY dp_id")
    acq = original(
        "filters", f"ist.xshooter WHERE prog_id='{programme}' AND seq_arm='AGC' ORDER BY dp_id"
    )
    require(
        keyed(inst, "dp_id") == a["instrument"] and keyed(acq, "dp_id") == a["filters"],
        "TAP inventory",
    )
    rel = original(
        "prov",
        "phase3v2.provenance AS p JOIN phase3v2.files AS f ON p.product_file=f.file_id "
        f"WHERE p.source_file IN ({quoted(w['frames'])}) ORDER BY source_file,archive_id",
    )
    ids = {r["archive_id"] for r in rel}
    vis = {r["archive_id"] for r in rel if r["source_file"] in m["vis"]}
    files = original(
        "attached",
        f"phase3v2.product_files WHERE product_id IN ({quoted(ids)}) ORDER BY product_id,archive_id",
    )
    require(
        [r for r in rel if r["archive_id"] in vis] == a["relations"]
        and [r for r in files if r["product_id"] in vis] == a["files"],
        "TAP products",
    )


def observing_record(a, w, m, ob):
    inst, fil = a["instrument"], a["filters"]
    frames = w["frames"]
    require(inst.keys() == frames.keys(), "incomplete OB")
    programme = frames[min(m["vis"])]["prog_id"]
    for k, row in inst.items():
        require(
            k == row["dp_id"]
            and row["ob_id"] == ob
            and row["dp_type"] == frames[k]["dp_type"]
            and frames[k]["prog_id"] == programme,
            "instrument join",
        )
    acq = {k: r["ins_filt1_name"] for k, r in fil.items() if r["ob_id"] == ob}
    require(acq.keys() == m["acquisition"].keys(), "acquisition scope")
    require(a["logs"].keys() == set(acq) | set(m["vis"]), "log scope")
    digests = set()
    for k, log in a["logs"].items():
        digests.add(a["receipts"]["text_" + k + ".NL"]["sha256"])
        require(log["ids"] == sorted(inst) and log["filters"] == acq, "night log mismatch")
    lamps = sorted(k for k, r in inst.items() if (r["seq_arm"], r["dp_type"]) == ("VIS", "LAMP,AFC"))
    require(a["raw"].keys() == set(lamps) | set(fil) | set(m["vis"]), "missing raw header")
    for k, h in a["raw"].items():
        for rows in (inst, fil):
            if k not in rows:
                continue
            row = rows[k]
            require(
                row["dp_id"] == k
                and h["OBS PROG ID"] == programme
                and all(
                    h[name] == row[key]
                    for name, key in (
                        ("OBS ID", "ob_id"),
                        ("SEQ ARM", "seq_arm"),
                        ("DPR TYPE", "dp_type"),
                        ("TPL START", "tpl_start"),
                    )
                ),
                "raw scope",
            )
            if k in fil:
                require(
                    h["SEQ ARM"] == "AGC"
                    and h["INS FILT1 ID"] == row["ins_filt1_id"]
                    and h["INS FILT1 NAME"] == row["ins_filt1_name"],
                    "filter mismatch",
                )
        if k in lamps:
            require(
                h["INS OPTI2 NAME"] == inst[k]["ins_opti2_name"]
                and h["INS OPTI4 NAME"] == inst[k]["ins_opti4_name"],
                "lamp path",
            )
    nods = {}
    for k in sorted(m["vis"]):
        h = frames[k]["header"]
        require(
            inst[k]["seq_arm"] == h["SEQ ARM"] == "VIS"
            and inst[k]["ins_opti4_name"] == h["INS OPTI4 NAME"],
            "VIS slit mismatch",
        )
        pa = -float(h["ADA POSANG"])
        angles = [float(h["TEL PARANG " + side]) for side in ("START", "END")]
        nods[k] = dict(
            pa_deg=pa,
            q_deg=angles,
            cross=[projection(pa, q) for q in angles],
            adc=[[h[f"INS ADC{i} MODE"], h[f"INS ADC{i} SWSIM"]] for i in (3, 4)],
        )
    return dict(nods=nods, lamps=lamps, programme=programme, unique_logs=len(digests))


def reductions(a, w, m, ob, lamps):
    # The association service and the historical product headers are separate checks.
    masters = a["masters"]
    ids = {h["PRO CATG"]: k for k, h in masters.items()}
    require(len(ids) == len(masters) and ids.keys() == CATEGORIES, "master categories")
    for k in m["vis"]:
        direct = w["trees"][k]["Raw2Master"]["direct"]
        require(all(direct[cat] == [v] for cat, v in ids.items()), "association tree")
    for h in masters.values():
        require(sorted(h["parents"]) == h["raw"] and h["combined"] == len(h["raw"]), "parent count")
        for k, cat in h["parents"].items():
            if cat == "AFC_ATT_VIS":
                require(
                    k in lamps
                    and a["raw"][k]["INS OPTI2 NAME"] == "SLOT"
                    and a["raw"][k]["INS OPTI4 NAME"] == "Pin_0.5",
                    "pinhole path",
                )
            else:
                require(
                    cat == "FLAT_SLIT_VIS"
                    and h["PRO CATG"] == "ORDER_TAB_AFC_SLIT_VIS"
                    and all(k in w["trees"][nod]["Raw2Raw"]["direct"][cat] for nod in m["vis"]),
                    "flat ancestry",
                )
        require(
            h["OBS ID"] == ob and h["SEQ ARM"] == "VIS" and h["PRO REC1 ID"] == "xsh_flexcomp",
            "wrong master",
        )
    expected = {cat: [masters[k]["ORIGFILE"], masters[k]["DATAMD5"]] for cat, k in ids.items()}
    common = set.intersection(*(set(h["raw"]) for h in masters.values()))
    require(len(common) == 1 and common <= set(lamps), "ambiguous calibration ancestry")
    used = sorted(set(lamps) & {k for h in masters.values() for k in h["raw"]})
    by_file = defaultdict(list)
    for row in a["relations"]:
        require(row["category"] == "SCIENCE.SPECTRUM", "wrong relation")
        by_file[row["archive_id"]].append(row["source_file"])
    files = keyed(a["files"], "archive_id")
    require(all(r["product_id"] in by_file for r in files.values()), "orphan attachment")
    anc = {k: r["product_id"] for k, r in files.items() if r["eso_category"] == "ANCILLARY.2DSPECTRUM"}
    require(
        a["products"].keys() == by_file.keys() | anc.keys()
        and a["summaries"].keys()
        == {k for k, r in files.items() if r["eso_category"] == "ANCILLARY.README"},
        "product scope",
    )
    pairs = {pair[0]: pair for pair in m["pairs"]}
    linked, pipelines = {}, []
    (response_id,) = a["response"]
    response = a["response"][response_id]
    require(
        response["SEQ ARM"] == "VIS"
        and response["OBS ID"] != ob
        and response["PRO CATG"] == "RESPONSE_MERGE1D_SLIT_VIS"
        and all(
            w["trees"][nod]["Raw2Master"]["direct"][response["PRO CATG"]] == [response_id]
            and set(response["raw"]) <= set(w["trees"][nod]["Raw2Raw"]["dependencies"])
            for nod in m["vis"]
        ),
        "flux response ancestry",
    )
    common_params = None
    schemes = {}
    for k, h in a["products"].items():
        src = anc.get(k, k)
        raw = sorted(by_file[src])
        require(raw and raw == pairs.get(raw[0]), "different nod pair")
        first = w["frames"][raw[0]]["header"]
        require(
            h["OBS ID"] == ob
            and h["SEQ ARM"] == "VIS"
            and h["TPL START"] == first["TPL START"]
            and all(float(h[x]) == float(first[x]) for x in ("RA", "DEC")),
            "product pointing",
        )
        if k in anc:
            require(
                h["PRO CATG"] == "SCI_SLIT_MERGE2D_VIS" and h["axes"] == ["nm", "arcsec"], "2D axes"
            )
        else:
            require(
                h["PRO CATG"] == "SCI_SLIT_FLUX_IDP_VIS" and h["provenance"] == raw, "PROV mismatch"
            )
        versions = {r["pipe"] for r in h["recipes"].values()}
        require(len(versions) == 1, "ambiguous pipeline")
        for recipe in h["recipes"].values():
            if common_params is None:
                common_params = recipe["parameters"]
            require(recipe["parameters"] == common_params, "changed extraction parameters")
            cal = recipe["response"]
            if cal[0] == response["PRO CATG"]:
                require(cal[1:] == [response["ORIGFILE"], response["DATAMD5"]], "response lineage")
                scheme = "XSHOOT_R2"
            else:
                require(
                    cal[0] == "MRESPONSE_MERGE1D_SLIT_VIS" and cal[1] and cal[2] is None,
                    "static response",
                )
                scheme = "XSHOOT_R"
            require(schemes.setdefault(recipe["pipe"], scheme) == scheme, "inconsistent responses")
            require(
                recipe["recipe"] == "xsh_scired_slit_nod"
                and recipe["raw"] == raw
                and recipe["masters"] == expected,
                "recipe parents",
            )
        pipe = versions.pop()
        linked[k] = dict(first=raw[0], pipeline=pipe, parent=src)
        if k == src:
            pipelines.append((raw[0], pipe))
    require(
        {k for k, _ in pipelines} == pairs.keys()
        and all(linked[k] == linked[src] for k, src in anc.items()),
        "pair coverage",
    )
    for product_id in by_file:
        attached = sorted(r["eso_category"] for r in files.values() if r["product_id"] == product_id)
        if schemes[linked[product_id]["pipeline"]] == "XSHOOT_R2":
            require(
                "ANCILLARY.README" in attached
                and "ANCILLARY.2DSPECTRUM" in attached
                and files[product_id]["eso_category"] == "SCIENCE.SPECTRUM",
                "missing current files",
            )
    public = a["qc"]["public"]["rows"]
    require(
        sorted(pipelines) == sorted((r["arcfile"].removesuffix(".fits"), r["pipe_id"]) for r in public)
        and all(
            r["ob_id"] == ob
            and r["proc_scheme"] == schemes[r["pipe_id"]]
            and r["tpl_complete"] == "0"
            and int(r["datancom"]) == len(pairs[r["arcfile"].removesuffix(".fits")])
            for r in public
        ),
        "public QC mismatch",
    )
    opt = masters[ids["XSH_MOD_CFG_OPT_AFC_VIS"]]
    rows = a["qc"]["flexure"]["rows"]
    require(len(rows) == 1, "ambiguous flexure QC")
    qc = rows[0]
    lamp = next(iter(common))
    require(
        qc["arcfile"] == lamp + ".fits"
        and qc["cdbfile"] == opt["ORIGFILE"]
        and qc["pipefile"] == opt["pipefile"]
        and qc["tpl_start"] == a["raw"][lamp]["TPL START"],
        "QC lineage",
    )
    return dict(
        products=linked,
        common_lamp=lamp,
        used_lamps=used,
        shift_equal=[float(qc["shift_" + x]) for x in "xy"] == list(map(float, opt["shift"])),
        voltage_equal=all(
            float(qc["flex_corr_" + x + "2"]) == float(a["raw"][lamp]["INS TILT2 AFC" + x.upper()])
            for x in "xy"
        ),
    )


def measure(a):
    c, w, m, _ = parent.verify()
    ob = str(c["ob_id"])
    dates = sorted({w["frames"][k]["date_obs"][:10] for k in m["vis"]})
    for name, table in QC.items():
        params = a["receipts"][name + ".reply"]["params"]
        require(
            params["table"] == table
            and [params["from"], params["to"]] == dates
            and params.get("filter_arm", params.get("filter_ins_arm")) == "VIS",
            "QC scope",
        )
    require(
        all(a["qc"][name] == dict(scanned=0, rows=[]) for name in ("sci", "mf")),
        "new QC records require review",
    )
    verify_tables(a, c, w, m)
    obs = observing_record(a, w, m, ob)
    return dict(**obs, **reductions(a, w, m, ob, obs["lamps"]))


def archive():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    cfg = config()
    prior.verify()
    a = snapshot()
    result = dict(inputs=a, measurements=measure(a))
    prov = F.collect(
        seed=0,
        config=cfg,
        entry_point=__file__,
        repo_root=ROOT,
        dataset_version="ESO-XSHOOTER-VIS-" + a["receipts"]["instrument.csv"]["utc"][:10],
    )
    require(
        not prov["git_dirty"] and before == F.code_fingerprint(ROOT) and cfg == config(), "dirty run"
    )
    F.write_results(OUT, results=result, provenance=prov)
    print(OUT)


if __name__ == "__main__":
    archive()
