"""Replay the D-469 archived reference-star screen without network access."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_refsdal_registration as S, s3_field_report as R

PIN = "f42b3e60fd0e0f07bad33b2e3b2bb279b2af4e06"
PRODUCER = "93808399df2d1f5ae67db3a67b5db1bf871dec8d"


def verify(cache=False):
    c, r = R.verified(S.OUT, PIN)
    S.require(S.F.read_results(S.OUT)["provenance"]["git_commit"] == PRODUCER
              and c == S.config(), "producer or plan mismatch")
    if cache:
        S.require(S.snapshot() == r["inputs"], "input cache mismatch")
    S.require(S.measure(c, r["inputs"]) == r["measurements"], "replay mismatch")
    return c, r["inputs"], r["measurements"]


def target_distance(h, pixels, ids):
    def packed(s):
        whole, frac = s.split(".")
        return whole[:-4]+":"+whole[-4:-2]+":"+whole[-2:]+"."+frac

    target = S.S.centre({"ra_hms": packed(h["TEL TARG ALPHA"]), "dec_dms": packed(h["TEL TARG DELTA"])})
    distances = []
    for i in ids:
        _, x, y, _ = pixels[i]
        pos = S.S.acq_radec({**h, "SEQ AG XCEN": x, "SEQ AG YCEN": y})
        distances.append((3600*S.F.minimum_separation(target, [pos]), i))
    return min(distances)


def report(cache=False):
    c, inputs, m = verify(cache)
    heads, _ = S.headers()
    keys = sorted(heads)
    print("# D-469 · Can Gaia check the Refsdal acquisition independently?\n")
    print("[Decision](../research/P6_D469.md) · [Locked protocol](../research/P6_D469_protocol.md) · "
          "[Review](../audits/P6_D469_review.md) · [Inputs and results](../../results/p6/"
          "s3_refsdal_registration_v1.json) · [OB2](P6_refsdal_ob2.md)\n")
    size = sum(len(x["csv"].encode("ascii")) for x in inputs["tables"].values())
    print(f"{inputs['credit']} · {c['release']} at J{c['epoch_tcb_jyear']} TCB. "
          f"Radius {3600*c['radius_deg']:g}″ around the last numeric CRVAL. "
          f"ESA and GAVO returned the same {m['catalogue']} source IDs, "
          f"{m['motion']} with measured motion. Counted once. "
          f"Retained CSV payloads total {size:,} bytes.\n")
    print("## Nominal projections\n")
    for i, k in enumerate(keys, 1):
        h = {**heads[k], **inputs["extra"][k]}
        print(f"- Frame {i} `{k}`, midpoint {m['midpoint_utc'][k]} UTC, "
              f"{h['NAXIS1']} × {h['NAXIS2']} pixels, {h['INS FILT1 NAME']} "
              f"({h['INS FILT1 ID']}). Padded footprint radius bound "
              f"{m['padded_radius_bound_arcsec'][k]:.2f}″ about query centre.")
    print("\n| Added per edge | All in frames 1 / 2 | All common | With motion 1 / 2 | "
          "Common with motion | Enclosing triples in both | Disjoint fit and check |")
    print("|---|---:|---:|---:|---:|---:|---|")
    for s in m["screens"]:
        a, b = s["all_counts"]
        x, y = s["motion_counts"]
        print(f"| {s['padding_arcsec']}″ | {a} / {b} | {s['common_all']} | {x} / {y} | "
              f"{len(s['common_motion'])} | {s['enclosing_triples']} | "
              f"{'available' if s['partition'] else 'none'} |")
    optimistic = m["screens"][-1]
    ids = optimistic["common_motion"]
    print(f"\nRequired {c['fit_stars']} fit stars and {c['check_stars']} different checks "
          "surrounding the slit in both frames. The all-source columns include catalogue-epoch positions "
          "without measured motion. We propagate only sources with motion. "
          "These are potential references before any quality or identity exclusions.\n")
    if not optimistic["partition"]:
        print("**BLOCKED before pixel access.** The padded geometry fails.\n")
    if optimistic["shift_count_only"]:
        print("There are enough distinct IDs for a shift and a separate check by count alone. "
              "That would leave rotation, scale and spatial variation untested.\n")
    print("## Where the common motion candidates lie\n")
    print("Offsets from the corrected nominal slit pixel in detector pixels, "
          "positive toward increasing detector indices. These are predictions.\n")
    print("| Gaia DR3 source | Δx₁ | Δy₁ | Δx₂ | Δy₂ |")
    print("|---|---:|---:|---:|---:|")
    for i in ids:
        offsets = [m["pixels"][k][i][j]-float(heads[k][f"SEQ AG {axis}CEN"])
                   for k in keys for j, axis in enumerate("XY", 1)]
        print(f"| `{i}` | " + " | ".join(f"{x:+.2f}" for x in offsets) + " |")
    if ids:
        k = keys[0]
        h = {**heads[k], **inputs["extra"][k]}
        d, star = target_distance(h, m["pixels"][k], ids)
        print(f"\nAdditional dependence check. At the initial midpoint the nearest common motion "
              f"candidate to the commanded TEL TARG coordinate is `{star}` at approximately {d:.2f}″ "
              f"nominal separation. Excluding it would leave {len(ids)-1}. "
              "Proximity cannot establish identity. The primary count retains it.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", action="store_true", help="also compare the local metadata receipts")
    report(parser.parse_args().cache)
