"""Offline D-470 metadata replay. The opinion on sky alignment lives in the research note."""

import argparse
from copy import deepcopy
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_refsdal_calibration as S, s3_field_report as R

PRODUCER = "4f149ef9fbdc828f8809ac5be439d03300f488cb"
PIN = "5beeea510a960926be6a3b0ce3cf3835254be685"


def verify_lineage(a, d):
    """Cross-check historical recipe cards against the separate D-468 associations."""
    _, w, m, _ = S.parent.verify()
    lamp = d["common_lamp"]
    for k in m["vis"]:
        raw = w["trees"][k]["Raw2Raw"]["direct"]
        S.require(raw["FLEX_SLIT_VIS"] == [lamp], "unexpected flexure parent")
        S.require(raw["STD_FLUX_SLIT_NOD_VIS"] == w["response_raw"], "standard parents")
    # Raw2Raw offers additional flat fields. Membership in that pool cannot
    # establish which exact subset was recorded in the historical master.
    _, pinned = R.verified(S.OUT, PIN)
    recorded = pinned["inputs"]["masters"]
    S.require(a["masters"].keys() == recorded.keys(), "master inventory")
    for key, h in a["masters"].items():
        parents = h["parents"]
        S.require(
            parents == recorded[key]["parents"]
            and sorted(parents) == h["raw"]
            and len(parents) == h["combined"],
            "changed historical parent list",
        )
        flats = {k for k, cat in parents.items() if cat == "FLAT_SLIT_VIS"}
        S.require(
            bool(flats) == (h["PRO CATG"] == "ORDER_TAB_AFC_SLIT_VIS")
            and parents.get(lamp) == "AFC_ATT_VIS"
            and set(parents) == flats | {lamp},
            "incomplete flat or lamp ancestry",
        )
    s = a["response"][w["response"]]
    S.require(
        s["raw"] == w["response_raw"]
        and s["combined"] == len(w["response_raw"])
        and s["parents"] == {k: "OBJECT_SLIT_NOD_VIS" for k in w["response_raw"]}
        and s["target"] == w["master"]["OBS TARG NAME"]
        and s["OBS ID"] == w["master"]["OBS ID"],
        "response parent mismatch",
    )
    static = {
        tuple(r["response"])
        for h in a["products"].values()
        for r in h["recipes"].values()
        if r["response"][0].startswith("MRESPONSE_")
    }
    S.require(len(static) == 1, "inconsistent static response")


def check_replay(actual, saved):
    """Permit one adjacent float only for platform libm sine. The archive stays byte-pinned."""
    other = deepcopy(actual)
    for key, row in saved["nods"].items():
        projected = other["nods"][key]["cross"]
        for x, y in zip(projected, row["cross"], strict=True):
            S.require(
                math.isfinite(x) and math.isfinite(y) and (x == y or math.nextafter(x, y) == y),
                f"projection replay mismatch for {key}",
            )
        other["nods"][key]["cross"] = row["cross"]
    S.require(other == saved, "calibration replay mismatch")


def verify(cache=False):
    c, r = R.verified(S.OUT, PIN)
    S.require(
        S.F.read_results(S.OUT)["provenance"]["git_commit"] == PRODUCER and c == S.config(),
        "producer or plan mismatch",
    )
    # Verify the archived D-469 screen locally. No new catalogue queries or pixels.
    S.prior.verify()
    if cache:
        S.require(S.snapshot() == r["inputs"], "metadata cache mismatch")
    check_replay(S.measure(r["inputs"]), r["measurements"])
    verify_lineage(r["inputs"], r["measurements"])
    return c, r["inputs"], r["measurements"]


def header(k):
    return f"[`{k}`](https://archive.eso.org/hdr?DpId={k})"


def report(cache=False):
    c, a, d = verify(cache)
    raw = a["raw"]
    _, _, m, _ = S.parent.verify()
    print("# D-470 · Refsdal VIS calibration trace\n")
    print(
        "[Decision](../research/P6_D470.md) · [Audit](../audits/P6_D470_review.md) · "
        "[Archived records](../../results/p6/s3_refsdal_calibration_v1.json) · "
        "[Nod geometry](P6_refsdal_ob2.md)\n"
    )
    print(
        f"ESO programme `{d['programme']}` · OB `{c['ob_id']}`. "
        f"The archive contains {len(a['receipts'])} additional receipts including documentation. "
        f"The {len(a['logs'])} night-log requests yield {d['unique_logs']} unique payload "
        f"covering {len(a['instrument'])} exposures. Each acquisition filter in this OB agrees across "
        "the instrument table, header and night log. These descriptions share an origin.\n"
    )
    print("### Programme acquisition frames\n")
    print("ESO header | OB | Target visit | Wheel name, ID and slot | OB log")
    print("--- | --- | --- | --- | ---")
    for k, r in sorted(a["filters"].items()):
        log = next(iter(a["logs"].values()))["filters"].get(k, "outside OB")
        print(
            f"{header(k)} | {r['ob_id']} | {r['ob_name']} | "
            f"{', '.join(raw[k][i] for i in S.AG)} | {log}"
        )

    def volt(k, kind, suffix=""):
        return ", ".join(f"{float(raw[k]['INS TILT2 ' + kind + x + suffix]):+.4f}" for x in "XY")

    print("\n### Internal lamp path and visible science nods\n")
    print(
        "Acquisition and guiding slide / VIS slit settings and flexure voltages come from the "
        "headers. A lamp row records a configuration. It cannot identify the shift applied later.\n"
    )
    print("ESO header | Type | Slide / slit | Flexure X, Y (V) | Guide")
    print("--- | --- | --- | --- | ---")
    for k in sorted(d["lamps"] + list(d["nods"])):
        r = a["instrument"][k]
        print(
            f"{header(k)} | {r['dp_type']} | {r['ins_opti2_name']} / {r['ins_opti4_name']} | "
            f"{volt(k, 'AFC')} | {raw[k]['ADA GUID STATUS']}"
        )
    guides = {(raw[k]["ADA GUID RA"], raw[k]["ADA GUID DEC"]) for k in d["nods"]}
    print(
        "\nDistinct guide coordinate pairs in science headers "
        f"= {len(guides)}. These are guide settings. The signed projection is sin(q − P), "
        "the cross-slit component of a unit vector toward zenith. P points along the nominal "
        "slit and q is the parallactic angle, both east of north. Positive cross direction is "
        "P + 90°. Start and end values describe geometry and actuator settings only.\n"
    )
    print(
        "VIS exposure (UTC) | P (°) | q (°) | Unit projection | Atmospheric X, Y (V) | "
        "Tracking | ADC3, ADC4 mode/simulation | Independent sky error"
    )
    print("--- | --- | --- | --- | --- | --- | --- | ---")
    for k, r in sorted(d["nods"].items()):
        angles = " → ".join(f"{x:.3f}" for x in r["q_deg"])
        proj = " → ".join(f"{x:+.4f}" for x in r["cross"])
        flags = ", ".join("/".join(x) for x in r["adc"])
        print(
            f"{k.removeprefix('XSHOO.')} | {r['pa_deg']:+g} | {angles} | {proj} | "
            f"{volt(k, 'REFRAC', 'ST')} → {volt(k, 'REFRAC', 'END')} | {raw[k]['TEL TRAK STATUS']} "
            f"| {flags} | unknown"
        )

    print("\n### Historical product ancestry\n")
    print(
        "The spectrum headers and attached spatial products below agree with the original VIS pairs. "
        "Coordinates repeat the initial nod of each pair. Each recipe step references the same "
        "flexure masters by category, filename and recorded data checksum. Checksums are header "
        "values. No science array was retrieved.\n"
    )
    print("ESO product | Raw nods (UTC) | Pipeline | Product axes or type | Response file")
    print("--- | --- | --- | --- | ---")
    for k, row in sorted(d["products"].items()):
        h = a["products"][k]
        pair = next(p for p in m["pairs"] if p[0] == row["first"])
        times = " / ".join(i.split("T")[-1] for i in pair)
        typ = ", ".join(h["axes"]) if "axes" in h else "spectrum"
        recipe = next(iter(h["recipes"].values()))
        print(f"{header(k)} | {times} | {row['pipeline']} | {typ} | `{recipe['response'][1]}`")
    params = recipe["parameters"]
    rid, response = next(iter(a["response"].items()))
    print(
        f"\nAll {len(params)} recorded extraction parameter values agree across the listed steps. "
        f"Localization uses {params['localize-method']} with slit position "
        f"{params['localize-slit-position']}, extraction uses {params['extract-method']}. "
        f"The nightly response links to {header(rid)}, target {response['target']}, "
        f"OB {response['OBS ID']}. The older master response lacks a checksum in these cards.\n"
    )
    print("Flexure master | Category | File | Recorded raw parents")
    print("--- | --- | --- | ---")
    for k, h in sorted(a["masters"].items()):
        parents = "<br>".join(f"{i} ({cat})" for i, cat in sorted(h["parents"].items()))
        print(f"{header(k)} | {h['PRO CATG']} | `{h['ORIGFILE']}` | {parents}")
    print(
        f"\nOf {len(d['lamps'])} VIS lamp records, {len(d['used_lamps'])} appears in "
        f"these master parent lists. The common lamp is `{d['common_lamp']}`. "
        "The order table also includes flat fields.\n"
    )
    print("### ESO quality control\n")
    print("VIS query | Civil date range | Rows returned | Matching OB or exposure")
    print("--- | --- | ---: | ---:")
    for name, table in S.QC.items():
        q = a["qc"][name]
        req = a["receipts"][name + ".reply"]["params"]
        print(
            f"[`{table}`](https://archive.eso.org/qc1/qc1_cgi?action=qc1_browse_table&table={table}) "
            f"| {req['from']} to {req['to']} | {q['scanned']} | {len(q['rows'])}"
        )
    f = a["qc"]["flexure"]["rows"][0]
    master = next(h for h in a["masters"].values() if "shift" in h)
    print(
        "\nThe optical model and QC row agree on the raw lamp, CDB filename and pipeline filename. "
        "The following columns preserve the native field conventions. No angular conversion is justified.\n"
    )
    print("Reported fields | X | Y")
    print("--- | ---: | ---:")
    print(f"QC1 shift_x, shift_y | {f['shift_x']} | {f['shift_y']}")
    print(f"Master QC AFC XSHIFT, YSHIFT | {master['shift'][0]} | {master['shift'][1]}")
    print(f"QC1 flex_corr_x2, flex_corr_y2 (V) | {f['flex_corr_x2']} | {f['flex_corr_y2']}")
    print(
        f"\nEqual reported shift pairs = {d['shift_equal']}. QC actuator values equal "
        f"lamp AFC voltages = {d['voltage_equal']}. Empty queries apply only to this selection. "
        "Neither the shift discrepancy nor a missing row measures a sky displacement."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", action="store_true")
    report(parser.parse_args().cache)
