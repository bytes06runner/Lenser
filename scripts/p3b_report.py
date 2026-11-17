#!/usr/bin/env python3
"""Build the P3b/P4-design evidence page from committed results (hard rule 1).

Inputs (each optional; a section appears when its committed file exists):
  results/p3b/source_licences_v1.json         scripts/p3b_source_licences.py
  results/p3b/cosmos_inventory_v{2,1}.json    scripts/p3b_cosmos_inventory.py (newest shown)
  results/p3b/p3b_information_pyhalo_v{3,2}.json  scripts/p3_information.py (pyHalo CDM population; newest shown)
  results/p4/p4_design_severities_v{3,4,5}.json scripts/p3_information.py (candidate ladder severities; all shown)
  results/p4/p4_design_los_v1.json, p4_design_r4_v1.json  scripts/p3_information.py (line of sight, R4; D-055)
  results/p3b/crosscheck_pyhalo_v3_mac_kaggle_v1.json  scripts/p3b_crosscheck.py (reproducibility)
Every candidate file must have an entry in STATUS (current, superseded, or partly superseded by variant).
  results/p4/power_v1.json, power_v2.json     scripts/p4_power.py (v2 replaces v1 on the page)
Output: docs/generated/P3b_evidence.md (do not edit by hand)

Usage: python scripts/p3b_report.py [--check]
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

from lenser.results_io import read_results

LICENCES = Path("results/p3b/source_licences_v1.json")
# Newest first; the first that exists under the report root is shown (QA F15: resolved against the root, not the cwd).
COSMOS_CANDIDATES = [Path("results/p3b/cosmos_inventory_v2.json"), Path("results/p3b/cosmos_inventory_v1.json")]
PYHALO_CANDIDATES = [Path("results/p3b/p3b_information_pyhalo_v3.json"), Path("results/p3b/p3b_information_pyhalo_v2.json")]
# Every existing design file is shown (v3 holds R0/F1/F2/F3, v4 the corrected F5), oldest first, with labels.
DESIGN_CANDIDATES = [Path("results/p4/p4_design_prior_v1.json"), Path("results/p4/p4_design_los_v2_full.json"), Path("results/p4/p4_design_los_v2_half.json"),
                     Path("results/p4/p4_design_r4_v1.json"), Path("results/p4/p4_design_los_v1.json"),
                     Path("results/p4/p4_design_severities_v5.json"), Path("results/p4/p4_design_severities_v4.json"), Path("results/p4/p4_design_severities_v3.json")]
# Status of EVERY candidate file (QA F16: fail closed). None = current. Otherwise (label, variants): variants is None
# when the whole file is superseded, or a tuple of variant-name prefixes whose sections are superseded (QA F14).
STATUS: dict[str, tuple[str, tuple[str, ...] | None] | None] = {
    "results/p3b/cosmos_inventory_v2.json": None,
    "results/p3b/cosmos_inventory_v1.json": None,
    "results/p3b/p3b_information_pyhalo_v3.json": None,
    "results/p3b/p3b_information_pyhalo_v2.json": (
        "SUPERSEDED (D-046): pyHalo host mass set to the lens's point-mass 'main halo mass' instead of its M200; do not use.",
        None),
    "results/p4/p4_design_prior_v1.json": None,
    "results/p4/p4_design_los_v2_full.json": None,
    "results/p4/p4_design_los_v2_half.json": None,
    "results/p4/p4_design_r4_v1.json": None,
    "results/p4/p4_design_los_v1.json": None,
    "results/p4/p4_design_severities_v5.json": None,
    "results/p4/p4_design_severities_v4.json": None,
    "results/p4/p4_design_severities_v3.json": (
        "PARTLY SUPERSEDED (D-046): the F5_* (pyHalo) variants used the wrong host mass; R0, F1, F2 and F3 are valid.",
        ("F5_",)),
}
CROSSCHECK = Path("results/p3b/crosscheck_pyhalo_v3_mac_kaggle_v1.json")
LADDER_COST = Path("results/p4/ladder_cost_v1.json")
FAMILY = Path("results/p4/family_v1.json")
POWER_GAP = Path("results/p4/power_gap_v1.json")
TRAIN_HASHES = Path("results/p4/final_data_hashes_v1.json")
POWER = Path("results/p4/power_v1.json")
POWER_V2 = Path("results/p4/power_v2.json")
GPU = Path("results/p4/gpu_estimate_v1.json")
OUT = Path("docs/generated/P3b_evidence.md")


class ReportError(ValueError):
    pass


def _p3_report():
    spec = importlib.util.spec_from_file_location("p3_report_for_p3b", Path(__file__).with_name("p3_report.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def render_licences(path: Path, doc: dict) -> list[str]:
    L = ["## Real-galaxy source datasets: licences (Zenodo metadata)", "",
         f"Source: `{path.as_posix()}` (checked {doc['results']['checked_utc']} UTC).", "",
         "| Name | Licence | DOI | Files (bytes) |", "|---|---|---|---|"]
    for name, r in doc["results"]["records"].items():
        files = "; ".join(f"{f['key']} ({f['size']})" for f in r["files"])
        L.append(f"| {name} | {r['license']} | {r['doi']} | {files} |")
    return L + [""]


def render_cosmos(path: Path, doc: dict) -> list[str]:
    r = doc["results"]
    L = ["## COSMOS F814W<23.5 sample: inventory and galaxy pools", "",
         f"Source: `{path.as_posix()}`. Archive `{r['archive']['name']}`: {r['archive']['bytes']} bytes, "
         f"SHA-256 `{r['archive']['sha256']}`. Manifest `{r['manifest']['path']}` ({r['manifest']['n_files']} files, "
         f"{r['manifest']['total_bytes']} bytes). Catalogue galaxies: **{r['catalogue_galaxies']}**. "
         f"Selection: `{r['selection']}`.", "",
         "| Pool | hash buckets | galaxies after selection |", "|---|---|---|"]
    for name, p in r["pools"].items():
        L.append(f"| {name} | {p['buckets']} | {p['n_galaxies']} |")
    return L + [""]


def render_power(path: Path, doc: dict) -> list[str]:
    r = doc["results"]
    if "units" in r:  # v2: one table per unit
        out = []
        for unit, sub in r["units"].items():
            part = render_power(path, {"results": sub})
            part[0] = part[0] + f" — unit: {unit} (" + ("n images" if unit == "per_class" else "n x 3 images") + ")"
            out += part
        return out
    L = ["## Sample sizes for the pre-registration (Monte Carlo)", "",
         f"Source: `{path.as_posix()}`. n = images per class per rung (3 classes). Holm first-step level "
         f"{r['alpha_holm_first_step']:.4f}.", "",
         "| n | accuracy 95% half-width at p = 0.6 / 0.8 / 0.95 | ECE noise floor of a calibrated model (median, 95th pct.) |",
         "|---|---|---|"]
    for n, acc in r["accuracy_halfwidth"].items():
        ece = "; ".join(f"{k}: {v['median']:.4f}, {v['q95']:.4f}" for k, v in r["ece_noise_floor"][n].items())
        L.append(f"| {n} | {' / '.join(format(v, '.4f') for v in acc.values())} | {ece} |")
    L += ["", "| n | McNemar power (alpha / Holm first step) per (discordance, true difference) |", "|---|---|"]
    for n, pw in r["mcnemar_power"].items():
        L.append(f"| {n} | " + "; ".join(f"{k}: {v['alpha']:.2f} / {v['alpha_holm']:.2f}" for k, v in pw.items()) + " |")
    return L + [""]


def render_gpu(path: Path, doc: dict) -> list[str]:
    r = doc["results"]
    L = ["## GPU-hour estimate for the proposed final training run (P4 draft 10.1)", "",
         f"Source: `{path.as_posix()}` (from the epoch times recorded in the committed P3 results).", "",
         "| Model | epochs | seeds | GPU-hours |", "|---|---|---|---|"]
    for name, m in r["models"].items():
        L.append(f"| {name} | {m['epochs']} | {m['seeds']} | {m['gpu_hours']:.1f} |")
    L += ["", f"Total: **{r['total_gpu_hours']:.1f} GPU-hours** (T4).", ""]
    return L


def render_crosscheck(path: Path, doc: dict) -> list[str]:
    r = doc["results"]
    L = ["## Reproducibility: the same pyHalo information run on two machines", "",
         f"Source: `{path.as_posix()}` (scripts/p3b_crosscheck.py). Same config and images, different machines and "
         "software versions. pyHalo results reproduce to a small relative tolerance, not bit for bit (D-056).", "",
         "| Run | file | commit | Python | numpy | scipy | astropy |", "|---|---|---|---|---|---|---|"]
    for tag in ("run_a", "run_b"):
        x = r[tag]
        L.append(f"| {tag[-1].upper()} | `{x['path']}` | `{x['git_commit'][:10]}` | {x['python']} | "
                 f"{x['packages'].get('numpy')} | {x['packages'].get('scipy')} | {x['packages'].get('astropy')} |")
    L += ["", "| Variant | class | measure | images | identical | max relative difference | median relative difference |",
          "|---|---|---|---|---|---|---|"]
    for vname, v in r["comparison"].items():
        for cls, c in v.items():
            for key in ("snr_oracle", "snr_linear", "snr_refit"):
                if key in c:
                    m = c[key]
                    L.append(f"| {vname} | {cls} | {key} | {m['n']} | {m['n_identical']} | {m['max_rel_diff']:.2e} | "
                             f"{m['median_rel_diff']:.2e} |")
    return L + [""]


def render_ladder_cost(path: Path, doc: dict) -> list[str]:
    r = doc["results"]
    L = ["## Projected cost of the sealed ladder (scripts/p4_ladder.py estimate)", "",
         f"Source: `{path.as_posix()}` (commit `{doc['provenance']['git_commit'][:10]}`; machine: "
         f"{r.get('machine', {}).get('platform', 'n/a')}). Timings on the ladder's TIMING split only, single process, "
         "after a warm-up image; CPU hours divide by the cores used. Verdict: **" + r["verdict"] + "**.", "",
         "| Rung | classes changed vs R0 | generation CPU-h | information CPU-h | disk GB |", "|---|---|---|---|---|"]
    for name, v in r["per_rung"].items():
        L.append(f"| {name} | {', '.join(v['classes_changed_vs_R0'])} | {v['generation_cpu_hours']:.2f} | "
                 f"{v['information_cpu_hours']:.2f} | {v['disk_gb']:.2f} |")
    t, b = r["total"], r["budget"]
    L += ["", f"Total: generation {t['generation_cpu_hours']:.1f} CPU-h (budget {b['generation_cpu_hours']}), "
              f"information {t['information_cpu_hours']:.1f} CPU-h (budget {b['information_cpu_hours']}), "
              f"disk = upload {t['disk_gb']:.1f} GB (budget {b['disk_gb']}).", ""]
    return L


def render_family(path: Path, doc: dict) -> list[str]:
    r = doc["results"]
    return ["## The confirmatory family (scripts/p4_family.py)", "",
            f"Source: `{path.as_posix()}`. {r['n_tests']} tests, Holm at {r['alpha']}: levels from "
            f"{min(r['holm_levels']):.6f} to {max(r['holm_levels']):.3f}; {r['bootstrap_resamples']} bootstrap resamples "
            f"(smallest possible p-value {r['smallest_bootstrap_p']:.6f}). Tests: "
            + ", ".join(f"`{t['test_id']}`" for t in r["tests"]) + ".", ""]


def render_power_gap(path: Path, doc: dict) -> list[str]:
    r = doc["results"]
    L = ["## Power of the gap tests (scripts/p4_power_gap.py; simulated predictions, no model)", "",
         f"Source: `{path.as_posix()}`. Smallest Holm level {r['smallest_holm_level']:.6f}. {r['method']}.", "",
         "| images per class | logit scale | flip rate | achieved gap increase (SE) | power, gap part | power, P-1 |",
         "|---|---|---|---|---|---|"]
    for v in r["table"].values():
        L.append(f"| {v['n_per_class']} | {v['logit_scale']} | {v['flip_rate']} | {v['achieved_gap_increase']:.4f} "
                 f"({v['bootstrap_se']:.4f}) | {v['power_gap_part']:.2f} | {v['power_P1_approx']:.2f} |")
    return L + [""]


def render_train_hashes(path: Path, doc: dict) -> list[str]:
    r = doc["results"]
    return ["## Final training data: content hashes recorded before the tag (scripts/p4_training_hashes.py)", "",
            f"Source: `{path.as_posix()}`. "
            + "; ".join(f"{k}: {v['n']} images ({v['n_distinct']} distinct), digest `{v['digest'][:16]}`"
                        for k, v in r["splits"].items()) + ". The training job must reproduce these digests.", ""]


def first_existing(root: Path, candidates: list[Path]) -> Path | None:
    for c in candidates:
        if (root / c).exists():
            return c
    return None


def check_status(root: Path) -> None:
    """Fail closed: an existing candidate file without an explicit STATUS entry stops the report (QA F16)."""
    for c in (*COSMOS_CANDIDATES, *PYHALO_CANDIDATES, *DESIGN_CANDIDATES):
        if (root / c).exists() and c.as_posix() not in STATUS:
            raise ReportError(f"{c}: no STATUS entry; mark it current (None) or superseded before rendering")


def labelled(fn, path: Path, doc: dict) -> list[str]:
    """Render a section; put the file name in its H2 heading (unique anchors) and label superseded content (F14)."""
    lines = list(fn(path, doc))
    if lines and lines[0].startswith("## "):
        lines[0] = f"{lines[0]} — `{path.name}`"
    status = STATUS.get(path.as_posix())
    if status:
        label, variants = status
        lines = lines[:1] + ["", f"> **{label}**"] + lines[1:]
        if variants is not None:
            for i, line in enumerate(lines):
                if line.startswith("### Variant `") and line[len("### Variant `"):].startswith(variants):
                    lines[i] = f"{line} — **SUPERSEDED (see label above); do not use**"
    return lines


def render(root: Path) -> str:
    p3 = _p3_report()
    out = ["# P3b and P4-design evidence (auto-generated)", "",
           "<!-- AUTO-GENERATED by scripts/p3b_report.py from committed results. DO NOT EDIT BY HAND. -->", "",
           "Descriptive only: no model is evaluated on any of these settings before the P4 pre-registration tags.", ""]
    check_status(root)
    sections = ((LICENCES, render_licences), (first_existing(root, COSMOS_CANDIDATES), render_cosmos),
                (first_existing(root, PYHALO_CANDIDATES), p3.render_information),
                *[(d, p3.render_information) for d in reversed(DESIGN_CANDIDATES) if (root / d).exists()],
                (CROSSCHECK, render_crosscheck), (LADDER_COST, render_ladder_cost), (FAMILY, render_family),
                (POWER_GAP, render_power_gap), (TRAIN_HASHES, render_train_hashes),
                (POWER_V2 if (root / POWER_V2).exists() else POWER, render_power), (GPU, render_gpu))
    for path, fn in sections:
        if path is not None and (root / path).exists():
            doc = read_results(root / path)
            if doc["provenance"]["git_dirty"]:
                raise ReportError(f"{path}: written from a dirty tree")
            out += labelled(fn, path, doc)
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    text = render(Path("."))
    if args.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("p3b_report: up to date" if ok else "p3b_report: docs/generated/P3b_evidence.md is stale; run scripts/p3b_report.py")
        return 0 if ok else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"p3b_report: wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
