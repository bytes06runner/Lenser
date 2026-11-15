#!/usr/bin/env python3
"""Build the P2 evidence page from committed results (hard rule 1).

Inputs: results/p2/source_check.json  (scripts/p2_source_check.py, configs/p2_source_check.yaml)
        results/p2/generate_timing_v1.json  (scripts/p2_generate.py; optional section E6)
        results/p2/inventory_kaggle_lumijek_deeplense.json  (scripts/p2_inventory.py; optional section E7)
Output: docs/generated/P2_evidence.md  every number quoted by docs/research/P2_findings.md and
                                       docs/data_cards.md lives here (do not edit by hand)

Usage: python scripts/p2_report.py [--check]
  --check  only verify that docs/generated/P2_evidence.md is up to date (exit 1 if not)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from lenser.results_io import read_results

SOURCE = Path("results/p2/source_check.json")
TIMING = Path("results/p2/generate_timing_v1.json")
INVENTORY = Path("results/p2/inventory_kaggle_lumijek_deeplense.json")
OUT = Path("docs/generated/P2_evidence.md")

# Plain-word meaning of each code pattern (the regexes are in the config).
PATTERN_MEANING = {
    "noise_not_added_in_simple_sim_2": "Models II/III image = model + model (computed noise never added)",
    "hst_branch_missing_in_set_instrument": "set_instrument only handles 'euclid' (other names fall through to `pass`)",
    "model_III_requests_hst": "Model III script asks for instrument 'hst'",
    "poisson_draw_unused_fixed_n_sub": "subhalo count: Poisson draw computed, fixed n_sub used",
    "mass_function_slope_in_code": "subhalo mass-function slope argument in code",
    "mass_function_slope_in_docstring": "slope written in the make_old_cdm docstring",
    "einstein_radius_uses_luminosity_distance": "Einstein radius computed from luminosity distances",
    "fixed_macro_ellipticity_and_shear": "main-lens ellipticity hard-coded (same in every image)",
    "model_I_double_poisson": "Model I: Poisson noise added, then the image is Poisson-sampled again",
    "no_random_seed_set": "a random seed is set somewhere (found = yes)",
    "model_IV_sigma_v_drawn": "Model IV: velocity dispersion drawn at random",
    "model_IV_theta_E_fixed": "Model IV: Einstein radius hard-coded (the drawn sigma_v is not used)",
    "model_IV_hand_picked_galaxy_list": "Model IV: hand-picked list of source galaxies",
    "model_IV_train_val_split_by_index": "Model IV: train/val split by loop index (same galaxies in both)",
    "model_IV_three_channels": "Model IV: images saved with 3 channels",
    "model_IV_readme_single_channel": "Model IV README says 'Single channel'",
    "model_IV_axion_uses_uldm": "Model IV axion class uses pyHalo ULDM realisations",
}


class ReportError(ValueError):
    pass


def _fmt(x, spec=".3g"):
    return "n/a" if x is None else format(x, spec)


def render_timing(doc: dict) -> list[str]:
    prov, r = doc["provenance"], doc["results"]
    L = ["## 6. Simulator timing and sanity run (`lenser.sim`)", "",
         f"Source: `{TIMING.as_posix()}` | commit `{prov['git_commit'][:10]}` | dirty: {prov['git_dirty']} | "
         f"preset `{prov['config']['preset']}` | base seed {prov['seed']}", "",
         f"- Images: **{r['n_images']}**, shape {r['image_shape']}, {r['dtype']}; "
         f"splits disjoint by content hash: **{r['splits_disjoint_by_content_hash']}**.",
         f"- Time: **{r['seconds_per_image'] * 1000:.1f} ms per image** on the machine that ran it "
         f"(single process).", ]
    if "estimate" in r:
        e = r["estimate"]
        L.append(f"- Extrapolated: {e['n_images']} images ~ **{e['cpu_hours_single_core']:.2f} CPU-hours** (single core).")
    L += ["", "| Split/class | n | min | mean | max |", "|---|---|---|---|---|"]
    for k, v in r["pixel_stats"].items():
        L.append(f"| {k} | {v['n']} | {_fmt(v['min'])} | {_fmt(v['mean'])} | {_fmt(v['max'])} |")
    L.append("")
    return L


def render_inventory(doc: dict) -> list[str]:
    prov, r = doc["provenance"], doc["results"]
    src = r.get("source", {})
    L = ["## 7. Inventory of the Kaggle mirror (third-party copy, provenance unverified)", "",
         f"Source: `{INVENTORY.as_posix()}` | commit `{prov['git_commit'][:10]}` | dirty: {prov['git_dirty']} | "
         f"Kaggle `{src.get('kaggle_ref', '?')}` (licence field: {src.get('kaggle_licence_field', '?')})", ""]
    if "archive" in r:
        a = r["archive"]
        L.append(f"- Archive `{a['path']}`: {a['bytes']} bytes, SHA-256 `{a['sha256']}`.")
    m = r["manifest"]
    L += [f"- Files: **{r['n_files']}** `.npy` ({r['total_bytes']} bytes); refused because they need pickle: "
          f"**{r['n_refused_pickle']}**.",
          f"- Per-file SHA-256 list: `{m['path']}` ({m['n_lines']} lines, SHA-256 `{m['sha256']}`).",
          f"- Shapes: {', '.join(f'{k} x{v}' for k, v in r['shapes'].items())}; dtypes: "
          f"{', '.join(f'{k} x{v}' for k, v in r['dtypes'].items())}.",
          f"- Duplicate images within a split: {r['duplicates_within_split']}; across splits: "
          f"{r['duplicates_across_splits'] or 'none'}.", "",
          "| Split/class | Images | Min value | Max value | Corner std: median | Corner std: fraction exactly 0 |",
          "|---|---|---|---|---|---|"]
    for k, n in r["counts"].items():
        vr, cs = r["value_range"].get(k, {}), r["corner_std"].get(k, {})
        L.append(f"| {k} | {n} | {_fmt(vr.get('min'))} | {_fmt(vr.get('max'))} | {_fmt(cs.get('median'))} | "
                 f"{_fmt(cs.get('fraction_exactly_zero'))} |")
    L.append("")
    return L


def render(doc: dict, timing: dict | None = None, inventory: dict | None = None) -> str:
    prov, r = doc["provenance"], doc["results"]
    unknown = set(r["deeplensesim"]["patterns"]) - set(PATTERN_MEANING)
    if unknown:
        raise ReportError(f"patterns without a plain-word meaning: {sorted(unknown)}")
    dls = r["deeplensesim"]
    L = [
        "# P2 evidence (auto-generated)",
        "",
        "<!-- AUTO-GENERATED by scripts/p2_report.py from committed results. DO NOT EDIT BY HAND. -->",
        "",
        f"Source: `{SOURCE.as_posix()}` | commit `{prov['git_commit'][:10]}` | dirty: {prov['git_dirty']} | "
        f"checked {r['checked_utc']} UTC | config `configs/p2_source_check.yaml`",
        "",
        "## 1. Documented dataset links",
        "",
        "| Name | HTTP status | Documented in |",
        "|---|---|---|",
    ]
    for x in r["links"]:
        status = x["status"] if x["status"] is not None else f"network error: {x['error']}"
        L.append(f"| `{x['name']}` | {status} | {x['documented_in']} |")
    alive = sum(1 for x in r["links"] if x["status"] == 200)
    L += ["", f"Links returning 200: **{alive} of {len(r['links'])}**.", ""]

    L += [f"## 2. DeepLenseSim code checks (`{dls['repo']}` @ `{dls['commit'][:10]}`)", "",
          "| Check | Meaning | Found | Line(s) |", "|---|---|---|---|"]
    for name, p in dls["patterns"].items():
        lines = ", ".join(f"{p['file']}:{n}" for n in p["lines"]) or "-"
        L.append(f"| `{name}` | {PATTERN_MEANING[name]} | {'yes' if p['found'] else 'no'} | {lines} |")
    L += ["", f"Hand-picked Model IV source galaxies (`arr` list in Model_IV/sim_cdm.py): "
          f"**{dls['hand_picked_galaxy_count']}**.", "",
          "| File | Bytes | SHA-256 |", "|---|---|---|"]
    for rel, f in dls["files"].items():
        L.append(f"| `{rel}` | {f['bytes']} | `{f['sha256']}` |")

    L += ["", "## 3. Licences of code repositories (GitHub API)", "", "| Repository | SPDX licence |", "|---|---|"]
    for repo, lic in r["licenses"].items():
        L.append(f"| {repo} | {lic.get('spdx_id') or 'none detected'} |")

    er = r["einstein_radius"]
    L += ["", "## 4. Main-halo Einstein radius (DeepLenseSim settings)", "",
          "| Method | Einstein radius (arcsec) |", "|---|---|",
          f"| DeepLenseSim formula (luminosity distances, D_LS = D_S - D_L) | {_fmt(er['theta_E_deeplensesim_arcsec'], '.3f')} |",
          f"| Textbook (angular-diameter distances) | {_fmt(er['theta_E_angular_diameter_arcsec'], '.3f')} |",
          f"| Ratio DeepLenseSim / textbook | {_fmt(er['ratio_deeplensesim_over_textbook'], '.3f')} |", ""]

    mf = r["subhalo_mass_function"]
    thresholds = list(mf["slope_code"]["fraction_above"])
    L += ["## 5. Subhalo masses drawn by DeepLenseSim's sampler (seeded)", "",
          "| Slope used | Median mass (M_sun) | Mean mass (M_sun) | "
          + " | ".join(f"Fraction above {t} M_sun" for t in thresholds) + " |",
          "|---|---|---|" + "---|" * len(thresholds)]
    for label in ("slope_code", "slope_docstring"):
        s = mf[label]
        L.append(f"| {s['beta']} ({label.replace('slope_', '')}) | {_fmt(s['median_msun'])} | {_fmt(s['mean_msun'])} | "
                 + " | ".join(_fmt(s['fraction_above'][t]) for t in thresholds) + " |")
    L.append("")
    if timing is not None:
        L += render_timing(timing)
    if inventory is not None:
        L += render_inventory(inventory)
    return "\n".join(L)


def _optional(path: Path) -> dict | None:
    return read_results(path) if path.exists() else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    text = render(read_results(SOURCE), _optional(TIMING), _optional(INVENTORY))
    if args.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("p2_report: up to date" if ok else "p2_report: docs/generated/P2_evidence.md is stale; run scripts/p2_report.py")
        return 0 if ok else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"p2_report: wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
