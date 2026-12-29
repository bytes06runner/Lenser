"""Check the private receipt against the registered job. Completion alone never passes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import math
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_d471_fixture as F, s3_d471_package as P, s3_d471_lineage as L
from lenser import provenance
from lenser.results_io import read_results


def require(condition, label):
    if not condition:
        raise ValueError(label)


def assess(doc, policy, spec):
    """Independently check stage completeness, tolerances, IDs and replay equivalence."""
    result = doc["results"]
    require(result["trained"] is False, "unexpected training")
    runtime = policy["runtime"]
    require(0 < result["seconds"] <= runtime["compute_seconds"], "run duration")
    require(0 <= result["setup_seconds"] <= runtime["launch_timeout_seconds"]-result["seconds"],
            "launch duration")
    a = result["spatial"]
    require(a["fixture_seed"] == policy["split"]["network_check_seed"], "network seed")
    if "execution_amendment" in policy:
        require(result["allocated_cards"] == result["peak_cuda_bytes"] == 0 and "gpu" not in result
                and result["processor"] == dict(system="Darwin", machine="arm64", threads=1, interop=1)
                and a["device"] == runtime["device"] == "cpu", "Mac fixture")
    else:
        require(result["allocated_cards"] in (1, 2) and result["gpu"]["cuda"]
                and a["device"] == "cuda" and result["peak_cuda_bytes"] > 0, "GPU fixture")
    required = {"paired_loss_fp64", "swapped_loss_fp64", "paired_gradient_fp64",
                "swapped_gradient_fp64", "distinct_gradients", "outside_masks", "nearest_tie",
                "fine_grid", "coverage_bound", "angular_wrap", "pixel_disks", "disk_cpu_fp64",
                "resampling_fp64", "resampling_fp32", "untrained_fp32", "repeat_single", "permuted",
                "positive_unique", "recipient_and_ties", "rival_gradient_fp64", "rival_loss_fp64"}
    require(a["passed"] is True and not a["violations"] and required <= a["checks"].keys()
            and all(v is True for v in a["checks"].values()), "spatial parity")
    rows = result["render"]
    keys = L.keys(spec)
    require([r["block"] for r in rows] == policy["split"]["blocks"], "incomplete roster")
    F.unique([v for r in rows for v in F.identities(r)])
    checks = {"pixel_area_4x", "pixel_area_8x", "centred_4x", "centred_8x", "zero_mass_4x", "zero_mass_8x", "unit_flux",
              "deflection", "noise_moments", "finite_images", "clean_4x", "change_4x", "resolved"}
    for row, streams in zip(rows, keys, strict=True):
        require(checks <= row["checks"].keys() and F.verify_pair(row, streams, policy["tests"])
                and abs(row["unit_flux"]-1) <= 1e-10 and len(row["clean_sha256"]) == 2
                and len(row["image_sha256"]) == 2, "physics")
    images = sorted(x for row in rows for x in row["image_sha256"])
    passes = result["guard"]
    require([r["image_sha256"] for r in passes] == images+images[::-1], "replay order")
    for i, r in enumerate(passes):
        c = r["checks"]
        require(r["passed"] is True and not r["violations"] and r["replay"] is (i >= len(images))
                and c["within_tolerance"] is True and c["identical_winners"] is True
                and math.isfinite(c["max_abs_error"]) and c["max_abs_error"] >= 0, "guarded parity")
        digest = [c[name+"_sha256"] for name in ("map", "fields", "output")]
        F.unique(digest)
        require(all(x == passes[-1-i]["checks"][k+"_sha256"]
                    for k, x in zip(("map", "fields", "output"), digest)), "replay mismatch")
    require(result["stage"] == "complete" and not result["violations"] and result["passed"] is True,
            "fixture veto")


def check_ledger(doc, private):
    """Local-only cross-check. Archived public replay needs no draw descriptors."""
    from lenser.hashing import file_sha256
    require(doc["results"]["private_ledger_sha256"] == file_sha256(private), "ledger digest")
    ledger = read_results(private)
    require(ledger["provenance"] == doc["provenance"], "ledger provenance")
    rows = doc["results"]["render"]
    entries = ledger["results"]["descriptors"]
    fields = {"source", "lens", "injection", "tnfw_arcsec", "unlensed_electrons"}
    require(len(entries) == len(rows) and all(set(e) == fields for e in entries)
            and all(fields.isdisjoint(r) for r in rows), "ledger separation")


def validate(path, *, mac=False):
    from scripts import s3_d471_mac as M
    tag = M.TAG if mac else P.TAG
    ref = P.git("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}").decode().strip()
    P.verify(ref)
    spec = yaml.safe_load(P.get(ref, P.SPEC))
    policy = M.settings(ref) if mac else yaml.safe_load(P.get(ref, P.POLICY))
    F.freeze(spec, policy)
    doc = read_results(path)
    p, result = doc["provenance"], doc["results"]
    c = p["config"]
    require(not p["git_dirty"] and p["entry_point"]["clean"] and p["seed"] == spec["sources"]["master"]
            and c["registration_commit"] == ref and c["proposal"] == spec and c["policy"] == policy
            and p["config_sha256"] == provenance.config_sha256(c), "provenance")
    with TemporaryDirectory() as tmp:
        commit, _ = P.project(ref, Path(tmp), extra=(M.UPDATE,) if mac else ())
        repo = Path(tmp)/"project"
        require(commit == p["git_commit"] and c["source_fingerprint"] == provenance.code_fingerprint(repo)
                and p["entry_point"] == provenance.entry_point_info(repo/"scripts/s3_d471_fixture.py", repo),
                "projection mismatch")
    require(all(p["packages"][k] == v for k, v in policy["runtime"]["pins"].items())
            and c["torch_build"] == p["packages"]["torch"] and p["python_version"].startswith("3.13."),
            "runtime pins")
    if mac:
        require(c["torch_build"] == policy["runtime"]["torch"], "Mac Torch build")
        F.unique([result["private_ledger_sha256"]])
        if path.resolve().parent == M.DEST.resolve():
            check_ledger(doc, M.DEST/"draws-private.json")
    ids = [v for r in result["render"] for v in F.identities(r)]
    lineage = L.audit(ids)
    require(all(lineage[k] == v for k, v in policy["lineage"].items()), "lineage")
    return doc, policy, spec, lineage


def report(doc, lineage):
    r = doc["results"]
    lines = ["# D-471 · Excluded fixture receipt", "",
             f"Recorded stage `{r['stage']}`. Recorded pass flag `{r['passed']}`. "
             "A pass requires separate validation of this receipt.", "",
             f"Checked {lineage['files']} permitted files, {lineage['development_records']} "
             f"development records and {lineage['fixture_keys']} stream keys. "
             f"Checked {lineage['extra_fingerprints']} fixture fingerprints against available records.",
             "", f"Setup {r['setup_seconds']:.1f} s. Runner {r['seconds']:.1f} s. "
             f"Process CPU {r['cpu_seconds']:.1f} s. Peak RSS {r['max_rss_kib']} KiB. "
             f"Assigned cards {r['allocated_cards']}.",
             "", f"Completed render records {len(r['render'])}. "
             f"Guarded pass records {len(r['guard'])}. No accuracy measurement.", ""]
    if "spatial" in r:
        a = r["spatial"]
        if "processor" in r:
            device = f"Mac {r['processor']['machine']} CPU. CUDA untested."
        else:
            device = f"Device {r['gpu']['name']}. Peak CUDA allocation {r['peak_cuda_bytes']} bytes."
        lines.append(f"Spatial controls passed {sum(a['checks'].values())} of {len(a['checks'])}. "
                     + device)
    if r["render"]:
        lines += ["", "Relative errors against finer sampling and independent bending.",
                  "", "| Block | Smooth | Injected | Paired change | Max bending error | Pass |",
                  "|---|---|---|---|---|---|"]
        for t in r["render"]:
            x, y = t["clean_relative"]
            lines.append(f"| {t['block']} | {x:.6g} | {y:.6g} | {t['change_relative']:.6g} | "
                         f"{max(t['deflection_relative']):.6g} | {t['passed']} |")
    for item in [r, r.get("spatial", {}), *r["render"], *r["guard"]]:
        for problem in item.get("violations", []):
            lines.append(f"\n- {problem}")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--mac", action="store_true")
    args = parser.parse_args()
    doc, policy, spec, lineage = validate(args.path, mac=args.mac)
    print(report(doc, lineage))
    assess(doc, policy, spec)
