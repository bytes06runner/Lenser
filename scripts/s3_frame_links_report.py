"""Verify D-464 observation token links offline against the original overlap graph."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_frame_links as L

PIN = "298835743f7274ea4b34cf1fb4dbedc71ddc6497"
PRODUCER = "faaab33ecc3697db5768d5ac451fd346a8fe8bcf"


def report():
    cfg, d, _, _ = L.G.check()
    ref, archive = L.S.old.P.verified(L.OUT,PIN)
    if (L.F.read_results(L.OUT)["provenance"]["git_commit"] != PRODUCER
            or ref["snapshot"] != L.G.RESULT or ref["sha256"] != L.F.digest(L.S.OUT)
            or ref["payload"] != cfg["receipts"]["muse_rows.csv"]["sha256"]):
        raise ValueError("changed product snapshot")
    edges = d["intersections"]
    c = L.sensitivity(edges, archive["links"])
    extended = {key: hs+["obs/"+v for v in archive["links"][key]] for key,hs in edges.items()}
    if (c != archive["counts"] or c["original"] != d["graph"]["blocks"]
            or c["linked"] != L.S.graph(extended)["blocks"]):
        raise ValueError("inconsistent closure")
    print("# D-464 · Cross-check of shared MUSE observations\n")
    print("[Initial screen](P6_frame.md) · [Archived links](../../results/p6/s3_frame_links_v1.json) · "
          "[Review](../audits/P6_D464_review.md)\n")
    print("**Post-screen audit.** The sky cuts and original exposure pairs are unchanged. "
          "Each shared ESO observation ID now links the corresponding cube products.\n")
    print(f"Among {len(edges):,} intersecting cubes, {c['multiple']:,} list multiple observation IDs. "
          f"Of {c['obs_ids']:,} distinct IDs, {c['crossing']:,} span more than one original component, "
          f"touching {c['touched']:,} components.\n")
    print("Intact grouping | Nominal blocks | Geometry minimum | Combined minimum | Combined shortfall")
    print("--- | ---: | ---: | ---: | ---:")
    minimum = d["design"]
    for label,n in [("Product overlap", c["original"]),("Plus shared observation IDs",c["linked"])]:
        print(f"{label} | {n:,} | {minimum['geometry']:,} | {minimum['required']:,} | "
              f"{max(0,minimum['required']-n):,}")
    print("\nThese rows describe the same observations. Never add them. "
          "Shared ID links provide a precaution against counting reused observations. "
          "The remaining blocks can still share raw data, calibrations or physical sources. "
          "No host has passed the independent identity and validation requirements.")


if __name__ == "__main__":
    report()
