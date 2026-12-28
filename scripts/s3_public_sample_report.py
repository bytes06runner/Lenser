"""Reproduce the documentation-only D-462 screen from pinned inputs and results."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_public_sample as run

RESULT = "b05f4418e2e3d262dea8ca1a71d82f4be8481dad"
PRODUCER = "132f56a92ec31bdc47d338b0edc0b5fb0acbc2a2"


def report():
    cfg, record = run.inputs()
    archived, data = run.parent.verified(run.OUT, RESULT)
    prov = run.F.read_results(run.OUT)["provenance"]
    if prov["git_commit"] != PRODUCER or archived != record:
        raise ValueError("producer or sources changed")
    lit = record["literature"]
    if data != run.check(lit, cfg):
        raise ValueError("calculation disagrees with archive")
    sample, t = lit["sample"], lit["example_target"]
    print("# D-462 · Can the published imaging sample fill the geometry study?\n")
    print("[Decision](../research/P6_D462.md) · [Inputs](../../data/manifests/d462_literature_v1.yaml) · "
          "[Archive](../../results/p6/s3_public_sample_v1.json) · "
          "[Planning targets](P6_field.md#fixed-planning-targets)\n")
    print(f"[Published imaging subset]({sample['source']}) across all filters. "
          "No object or pixel access.\n")
    print("Pairs | Galaxies with a second sightline | Maximum groups | Required for geometry | Minimum shortfall")
    print("---:|---:|---:|---:|---:")
    print(f"{sample['galaxy_quasar_pairs']} | {sample['galaxies_seen_twice']} | "
          f"{data['ceiling']} | {data['geometry']} | {data['minimum_gap']}\n")
    print("Cross-check from the same paper: " +
          " + ".join(f"{k} ({v})" for k, v in sample["by_survey"].items()) + ". "
          "This ceiling assumes one eligible group per distinct published galaxy. "
          "It excludes other populations and gives no estimate of usable yield.\n")
    print(f"[{t['name']}]({t['table']}) · [J2000 target {t['target']}]({t['program']}). "
          f"Separation from COSMOS centre {data['separation_deg']:.6f}° "
          f"against the existing {data['veto_deg']:g}° exclusion radius. "
          f"Inside or on the veto boundary: {data['target_inside_veto']}. "
          "This checks a named target only. No galaxy duplicate or field clearance follows.")


if __name__ == "__main__":
    report()
