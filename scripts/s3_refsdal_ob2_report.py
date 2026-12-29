"""D-468. Replay archived ESO metadata. Optional local cache cross-check."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_refsdal_ob2 as S

PIN = "dc284bab93899e95d3a26e8868d70e85c8959524"
PRODUCER = "9f59596e397fe2374cf5a71be1eb64c67316404c"


def verify(cache=False):
    cfg, record = S.D.S.old.P.verified(S.OUT, PIN)
    S.require(S.F.read_results(S.OUT)["provenance"]["git_commit"] == PRODUCER
              and cfg == S.config(), "producer or manifest mismatch")
    w = record["metadata"]
    if cache:
        S.require(S.snapshot(cfg) == w, "metadata cache changed")
    S.require(record["measurements"] == S.measure(cfg, w)
              and record["field"] == S.frozen(cfg), "replay disagreement")
    return cfg, w, record["measurements"], record["field"]


def report(cache=False):
    c, w, m, field = verify(cache)
    f = w["frames"]
    p = c["published"]
    first = m["pairs"][0][0]
    h = f[first]["header"]
    print("# D-468 · Refsdal OB2 metadata inventory\n")
    print("[Decision](../research/P6_D468.md) · [Review](../audits/P6_D468_review.md) · "
          "[Archived projection and receipts](../../results/p6/s3_refsdal_ob2_v1.json) · "
          "[Field](P6_refsdal_ancestry.md)\n")
    print(f"{c['telescope']} / {c['instrument']} · programme `{f[first]['prog_id']}` · "
          f"OB `{c['ob_id']}` · `{c['ob_name']}` · start {h['OBS START']} UTC. "
          f"The programme-night tally and OB lookup agree on {len(f)} unique records. "
          f"The release fields predate {c['metadata_utc']} UTC. "
          f"The replay uses {len(w['receipts'])} metadata responses "
          f"({sum(v['bytes'] for v in w['receipts'].values()):,} bytes of payload).\n")
    print("## Science frames\n")
    print("Each row groups the arm files by template and offset. All are OBJECT frames. "
          "The UVB, VIS and NIR columns give the timestamp portions of ESO IDs "
          "starting with `XSHOO.`. Exposure times and calibration links can differ by arm.\n")
    print("Pair | Offset along slit (arcsec) | UVB | VIS | NIR")
    print("--- | ---: | --- | --- | ---")
    for i, pair in enumerate(m["pairs"], 1):
        for k in pair:
            row = f[k]
            y = row["header"]["SEQ CUMOFF Y"]
            arms = {r["header"]["SEQ ARM"]: name.removeprefix("XSHOO.")
                    for name, r in f.items() if r["dp_cat"] == S.SCI
                    and r["tpl_start"] == row["tpl_start"] and r["header"]["SEQ CUMOFF Y"] == y}
            print(f"{i} | {y} | {arms['UVB']} | {arms['VIS']} | {arms['NIR']}")
    print("\nTotal exposure time in seconds — " +
          ", ".join(f"{k} {m['seconds'][k]:g}" for k in ("UVB", "VIS", "NIR")) + ".\n")
    print("## Nominal slit geometry\n")
    print(f"[Kelly et al., Table 2]({c['paper']}) reference {p['ra_hms']} {p['dec_dms']} J2000. "
          f"Header ADA POSANG {float(h['ADA POSANG']):g}° gives PA {p['pa_deg']}° east of north. "
          f"VIS slit {h['INS OPTI4 NAME']} arcsec, half-width {p['vis_width_arcsec']/2:g} arcsec. "
          f"Commanded throw {p['nod_throw_arcsec']} arcsec, jitter width "
          f"{float(h['SEQ JITTER WIDTH']):g} arcsec. Common along-slit interval length "
          f"from header offsets alone {m['overlap_arcsec']:.3f} arcsec.\n")
    print("Positions below are nominal offsets from the paper coordinate in arcseconds. "
          "Positive across follows PA + 90°. Motion residual is the norm of the "
          "difference between the header sky offsets and the pointing change from "
          "the last acquisition. It checks relative motion only.\n")
    print("VIS ID | Along | Across | Motion residual")
    print("--- | ---: | ---: | ---:")
    for k in sorted(m["vis"]):
        u, v = m["vis"][k]
        print(f"{k} | {u:+.3f} | {v:+.3f} | {m['relative_residual_arcsec'][k]:.3f}")
    print("\nFor acquisitions we project the recorded slit pixel through the nominal "
          "CD/TAN coordinate system. The last column tests the alternate pixel origin.\n")
    print("Acquisition ID | Filter | Along | Across | Across if zero-based")
    print("--- | --- | ---: | ---: | ---:")
    for k in sorted(m["acquisition"]):
        (u, v), (_, alt) = m["acquisition"][k]
        print(f"{k} | `{f[k]['filter_path']}` | {u:+.3f} | {v:+.3f} | {alt:+.3f}")
    print("\nAtmospheric corrector MODE / SWSIM combinations across science headers — "
          + ", ".join("/".join(x) for x in m["adc_mode_swsim"]) + ". "
          "None of these offsets measures delivered throughput or a missed target.\n")
    print("## Shared visible-arm calibration ancestry\n")
    print("Acquisition and attached flexure IDs in the first Raw2Master reply — "
          + ", ".join(w["trees"][first]["Raw2Master"]["direct"]["ACQ_IMAGE"]
                      + w["trees"][first]["Raw2Master"]["direct"]["AFC_ATT_VIS"]) + ".\n")
    print(f"All {sum(len(z) for z in w['trees'].values())} CalSelector replies agree on "
          "the requested science pair within each template. Main branches are marked "
          "complete and certified. Auxiliary statuses are retained separately.\n")
    for mode in S.MODES:
        a = w["trees"][first][mode]
        counts = {len(row[mode]["dependencies"]) for row in w["trees"].values()}
        print(f"- {mode} — {len(m['shared'][mode])} shared non-science IDs across pairs. "
              "Non-science IDs per reply — " + ", ".join(map(str, sorted(counts))) + ". "
              "Uncertified auxiliary categories in the first reply — "
              + ", ".join(sorted({k for k, t, _, cert, _ in a["flags"]
                                  if t == "auxiliary" and cert == "false"})) + ".")
    print(f"- Intervening LAMP,AFC frames — {len(m['between_afc'])}. "
          f"Linked by the returned VIS trees — {len(m['linked_between'])}.")
    master = w["master"]
    print(f"- Response `{w['response']}` · slit {master['INS OPTI4 NAME']} arcsec · "
          f"standard {master['OBS TARG NAME']} · OB `{master['OBS ID']}`. "
          "Raw parents confirmed by the response header and standard table — "
          + ", ".join(w["response_raw"]) + ".")
    print("\nNo dated historical reduction receipt is inferred from these associations.\n")
    print(f"Retain field block `{field['block']}`. Exact X-shooter OB token among "
          f"field MUSE observation IDs — {field['same_ob_token']}. Anywhere in the "
          f"frozen MUSE links — {field['same_token_in_graph']}. "
          "Different identifiers cannot certify independent errors or create new hosts. "
          "No image or spectrum was read.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", action="store_true", help="also check local ESO metadata")
    report(parser.parse_args().cache)
