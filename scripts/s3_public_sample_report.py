"""Reproduce the documentation-only D-462 screen from pinned inputs and results."""
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_public_sample as run

PREVIOUS = "b05f4418e2e3d262dea8ca1a71d82f4be8481dad"
RESULT = "35927822d29b8444aba258f1b972e99e5e471ec7"
PRODUCER = "3cfe548c0f9a10d6d457e5b8a1cf51ac6ca94c79"


def check_replay(saved, computed):
    # Only numerical roundoff on the separation may vary between environments.
    key = "separation_deg"
    if (saved.keys() != computed.keys()
            or any(saved[k] != computed[k] for k in saved if k != key)
            or not math.isclose(saved[key], computed[key], rel_tol=0, abs_tol=1e-12)):
        raise ValueError("calculation disagrees with archive")


def report():
    cfg, record = run.inputs()
    archived, data = run.parent.verified(run.OUT, RESULT)
    prov = run.F.read_results(run.OUT)["provenance"]
    if prov["git_commit"] != PRODUCER or archived != record:
        raise ValueError("producer or sources changed")
    lit = record["literature"]
    check_replay(data, run.check(lit, cfg))
    prior_cfg, first = run.parent.verified(run.OUT.with_name("s3_public_sample_v1.json"), PREVIOUS)
    if prior_cfg != {k: v for k, v in record.items() if k != "target_frame"}:
        raise ValueError("earlier inputs changed")
    check_replay(first, data)
    sample, t = lit["sample"], lit["example_target"]
    print("# D-462 · Can the published imaging sample fill the geometry study?\n")
    print("[Decision](../research/P6_D462.md) · [Inputs](../../data/manifests/d462_literature_v1.yaml) · "
          "[Archive](../../results/p6/s3_public_sample_v2.json) · "
          "[Planning targets](P6_field.md#fixed-planning-targets)\n")
    print(f"[Published imaging subset]({sample['source']}) across all filters. "
          "No catalogue rows or science arrays ingested.\n")
    print("Pairs | Galaxies with a second sightline | Maximum groups | Required for geometry | Minimum shortfall")
    print("---:|---:|---:|---:|---:")
    print(f"{sample['galaxy_quasar_pairs']} | {sample['galaxies_seen_twice']} | "
          f"{data['ceiling']} | {data['geometry']} | {data['minimum_gap']}\n")
    print("The same paper gives " +
          " + ".join(f"{k} ({v})" for k, v in sample["by_survey"].items()) + ". "
          "This ceiling assumes one eligible group per distinct published galaxy. "
          "It excludes other populations and gives no estimate of usable yield.\n")
    print(f"[{t['name']}]({t['table']}) · [ICRS target {t['target']}]({t['program']}). "
          f"Separation from COSMOS centre {data['separation_deg']:.6f}° "
          f"against the existing {data['veto_deg']:g}° exclusion radius. "
          f"The target is {'inside or on' if data['target_inside_veto'] else 'outside'} the veto boundary. "
          "This checks a named target only. No galaxy duplicate or field clearance follows.")


if __name__ == "__main__":
    report()
