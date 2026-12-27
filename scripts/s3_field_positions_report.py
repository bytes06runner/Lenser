"""D-439. Report full-field catalogue precision without assigning sky identities."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_positions as J

PIN = "cfeebde38fbde0bf78dfa8f4302ace0eace0d9c8"


def report():
    c, d = J.T.P.S.R.verified(J.OUT, PIN)
    _, phot, _ = J.A.A.R.read()
    fields = d["fields"]
    if (c["manifest"] != J.F.digest(J.MANIFEST)
            or c["photometry"] != J.F.digest(J.A.A.R.STAMP)
            or c["parent"] != J.A.PIN or d["qualified_ids"]
            or d["matching_radius_arcsec"] is not None
            or set(fields) != set(phot["counts"])):
        raise ValueError("changed D-439 scope")
    for name, row in fields.items():
        if (row["rows"] != phot["counts"][name]["total"]
                or row["error_columns"] or row["outside_xy"] or row["outside_sky"]
                or not any(v == [0]*4 for v in (row["direct_mismatch"], row["float32_mismatch"]))):
            raise ValueError("recheck position conclusion")

    print("# D-439 · Are these independent position measurements?\n")
    print("[Method](../research/P6_field_positions.md) · [Review](../audits/P6_field_positions_review.md)"
          " · [Record](../../results/p6/s3_field_positions_v1.json)\n")
    print(f"All {sum(f['rows'] for f in fields.values()):,} rows matched by within-field ID. "
          "No centroid error columns or evidence of independent positions. No matching radius, "
          "membership assignment or mask download.\n")
    print("Field | Rows | Exact x,y pairs | Exact sky pairs | Outside envelope x,y / sky | Different flags")
    print("---|---:|---:|---:|---:|---:")
    for k, r in fields.items():
        print(k, r["rows"], r["identical_xy"], r["identical_sky"],
              f"{r['outside_xy']} / {r['outside_sky']}", r["flag_differences"], sep=" | ")
    print(f"\n{sum(f['flag_differences'] for f in fields.values())} warning values differ. "
          "Keep the previously used photometric flags unchanged.\n")
    print("Field | Sky columns | Max absolute x / y (pixels) | Median / max separation (arcsec)")
    print("---|---|---:|---:")
    for k,r in fields.items():
        print(k, " / ".join(r["sky_columns"]), " / ".join(f"{x:.6g}" for x in r["max_abs_pixels"]),
              " / ".join(f"{x:.8g}" for x in r["sky_arcsec"]), sep=" | ")
    print("\n## Post hoc representation check\n")
    print("Component mismatches after printing detection values at photometry precision. "
          "Each cell lists x, y, right ascension and declination in that order.\n")
    print("Field | Direct | Via binary32")
    print("---|---|---")
    for k,r in fields.items():
        print(k, *(", ".join(map(str, r[key])) for key in ("direct_mismatch","float32_mismatch")), sep=" | ")
    print("\nFormatting alone can reproduce every coordinate with a single rule per field. "
          "The offsets cannot calibrate astrometric errors. Storage history remains unverified.\n")
    for key, label in (("detection_bytes","New detection tables"), ("combined_bytes","Including photometry")):
        size = d[key]
        print(f"- {label} · {size:,} bytes ({size/1e9:.6f} GB)")


if __name__ == "__main__":
    report()
