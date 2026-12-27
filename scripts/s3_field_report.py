"""Generate the D-435 field review from the immutable archive."""
import hashlib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field as F

PIN = "51da31b4cb23216d34f37b8618c68cb65eba2edd"


def verified(path, pin):
    ref = subprocess.check_output(["git", "show", pin+":"+str(path.relative_to(ROOT))], cwd=ROOT)
    if F.digest(path) != hashlib.sha256(ref).hexdigest():
        raise ValueError("changed archive")
    doc = F.read_results(path)
    if doc["provenance"]["git_dirty"]:
        raise ValueError("unclean producer")
    return doc["provenance"]["config"], doc["results"]


def report():
    c, d = verified(F.OUT, PIN)
    print("# D-435 · GOODS-South field review\n")
    print("[Protocol](../research/P6_field.md) · [Audit](../audits/P6_field_review.md)\n")
    print(f"Inspected {d['packed']:,} packed train and development IDs. "
          f"{d['outside_k1']} were absent from the union of K1 training manifests.\n")
    print(f"Candidate cap radius {d['candidate_radius_deg']:.6f} degrees. "
          "Distances and margins below are in degrees. A nonpositive margin vetoes the field.\n")
    print("Prior footprint | Centres | Nearest | Veto radius | Margin")
    print("--- | ---: | ---: | ---: | ---:")
    for name, v in d["fields"].items():
        print(f"{name} | {v['positions']} | {v['min_deg']:.6f} | {v['veto_deg']:.6f} | {v['clearance_deg']:.6f}")
    print("\nWhole-field check", "passed." if d["clear"] else "failed.",
          len(d["qualified_ids"]), "galaxies admitted. No individual matches were attempted.\n")
    p = d["design"]
    print("## Fixed planning targets\n")
    print(f"Per primary contrast, {1-c['alpha']:.0%} confidence and a half-width of "
          f"{100*c['half_width']:g} percentage points under the stated group assumptions. "
          f"Geometry win requires at least {c['clean_mse_reduction']:.0%} lower clean MSE. "
          f"The later paired localization gain target is {100*c['paired_localization_gain']:g} percentage points.\n")
    print(f"Require {p['geometry']} independent groups for geometry and {p['evaluation']} disjoint "
          f"groups for evaluation. Total {p['required']}. Planning for {c['pre_assignment_attrition']:.0%} "
          f"pre-assignment exclusions gives {p['planning_pool']} candidates. "
          f"The current shortfall is {p['required']-len(d['qualified_ids'])} qualified groups. "
          "Membership remains empty. These are design targets, not observed detector performance.")


if __name__ == "__main__":
    report()
