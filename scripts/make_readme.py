"""Write the generated results section of README.md and its figures from committed files only.

Rule 1: every number in the README comes from a committed results file through this script. It reads
  results/p5/confirmatory_v1.json   the pre-registered tests of prereg-v1 (audited in docs/audits/P5_audit.md)
  results/p5/descriptive_v1.json    per-rung accuracy, the lensing-blind floor, confident-answer accuracy
  results/kaggle/p3_baselines*      model comparisons to published reference scores
  results/p6 and docs/generated     exploratory scores, kept separate from audited claims
  docs/claims.md                    the claims register; only rows whose audit column starts with PASS are shown
and rewrites the text between the README markers below. Claims that are not PASS are listed by ID only.

Figures (written unless --check): docs/generated/figures/p5_accuracy_by_rung.png and
docs/generated/figures/p5_confident_answers.png.

Usage:
  python scripts/make_readme.py            # rewrite the README section and the figures
  python scripts/make_readme.py --check    # exit 1 if the README section differs from what the files give
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BEGIN = "<!-- BEGIN GENERATED: scripts/make_readme.py (do not edit by hand) -->"
END = "<!-- END GENERATED -->"
CONFIRMATORY = Path("results/p5/confirmatory_v1.json")
DESCRIPTIVE = Path("results/p5/descriptive_v1.json")
CLAIMS = Path("docs/claims.md")
FIG_DIR = Path("docs/generated/figures")
FIG_ACC = FIG_DIR / "p5_accuracy_by_rung.png"
FIG_SEL = FIG_DIR / "p5_confident_answers.png"

UNITS = ["resnet18_scratch", "resnet18_pt", "vit_tiny"]
UNIT_NAMES = {"resnet18_scratch": "ResNet-18 (from scratch)", "resnet18_pt": "ResNet-18 (pretrained)",
              "vit_tiny": "ViT-Tiny"}
# Reference palette, categorical slots 1-3 (validated all-pairs for three series), light surface.
COLORS = {"resnet18_scratch": "#2a78d6", "resnet18_pt": "#eb6834", "vit_tiny": "#1baf7a"}
INK, INK_2, MUTED, SURFACE = "#0b0b0b", "#52514e", "#8a8984", "#fcfcfb"

# What each pre-registered hypothesis says, in plain words (docs/preregistration.md §5). No numbers here.
HYPOTHESES = {
    "C2": "On realistic-CDM lenses, most cdm images carry too little signal once the lens is refitted.",
    "P-1": "From clean images to large lens-model changes, vortex accuracy falls and the confidence gap grows.",
    "P-2": "That confidence gap grows more for vortex predictions than for cdm predictions.",
    "P-3": "The refitted signal-to-noise predicts correctness better than the oracle signal-to-noise.",
    "P-4": "On realistic-CDM lenses, the confidence gap on cdm predictions is larger than on clean images "
           "(gap measured against the refitted signal; read with C018).",
    "P-5": "Temperature scaling fitted on clean validation data does not remove the vortex confidence gap.",
    "P-6": "Pooled over cdm and vortex images, the physical signal-to-noise ranks the ensemble's errors better "
           "than its own confidence (a between-class effect: see C016).",
}


def _load(repo: Path, rel: Path) -> dict:
    return json.loads((repo / rel).read_text())


def _rung_order(rungs: list[str]) -> list[str]:
    """R0 first, then the ladder families in name order (F1..F7, then R4a, R4b)."""
    return sorted(rungs, key=lambda r: (r != "R0", not r.startswith("F"), r))


def _p(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def pass_claims(text: str) -> tuple[list[tuple[str, str, str]], list[str]]:
    """(id, claim, audit) for PASS rows, and the IDs of every other row."""
    ok, other = [], []
    for line in text.splitlines():
        m = re.match(r"^\|\s*(C\d{3})\s*\|(.*)\|\s*([^|]*?)\s*\|\s*$", line)
        if not m:
            continue
        cid, rest, audit = m.group(1), m.group(2), m.group(3)
        if audit.startswith("PASS"):
            ok.append((cid, rest.rsplit("|", 1)[0].strip(), audit))
        else:
            other.append(cid)
    return ok, other


def comparison(repo: Path) -> list[str]:
    """Keep unpaired classification benchmarks separate from site diagnostics."""
    def benchmark(job, archive):
        path = Path("results/kaggle") / job / archive / "results.json"
        row, = _load(repo, path)["results"]["comparisons"]
        return row

    sim = benchmark("p3_baselines_sim", "20261116-0235_18ba9ca/p3_baselines_sim_v1")
    first = benchmark("p3_baselines_kaggle", "20261115-2133_18ba9ca/p3_baselines_kaggle_v1")
    revised = benchmark("p3_baselines_kaggle_v2", "20261116-0312_e98efc9/p3_baselines_kaggle_v2")
    acc = "ours_accuracy_percent_mean"
    gain = revised[acc] - first[acc]
    lines = [
        "### Image classification compared with ML4SCI DeepLense", "",
        "Accuracy measures how often the model labels a whole simulated image correctly. "
        "The last column subtracts the published reference from the Lenser mean in percentage points.", "",
        "| Experiment | Lenser | Published reference | Difference |",
        "|---|---:|---:|---:|",
        f"| ViT-Tiny on regenerated Model I images | {sim[acc]:.2f}% | "
        f"{sim['published_median_percent']:.3f}% transformer median | {sim['delta_accuracy_pp']:+.2f} |",
    ]
    for title, row in (("original recipe", first), ("revised recipe, post hoc", revised)):
        lines.append(f"| ResNet-18 on the Kaggle copy, {title} | {row[acc]:.2f}% | "
                     f"{row['published_accuracy_percent']:.2f}% ResNet-18 | {row['delta_accuracy_pp']:+.2f} |")
    lines += [
        "",
        f"Changing the training recipe and duration gained **{gain:.2f} points** on the same Lenser split "
        f"and seeds. The revised model still trails the reference. Its macro AUC was "
        f"{revised['ours_macro_auc_mean']:.4f} versus a reported AUROC of {revised['published_auroc']:.3f}. "
        "The averaging conventions may differ.", "",
        f"The [transformer median](https://github.com/ML4SCI/DeepLense/tree/0f17e80b4e8e5a720aeeea563573881ccd70adb0/Transformers_Classification_DeepLense_Kartik_Sachdev) "
        f"covers {sim['published_n_models_used']} published runs after excluding scores below "
        f"{sim['published_excluded_below_percent']:g}%. Exceeding that median does not establish a win over "
        "the best model. The external comparisons use unpaired test sets. "
        "See the [ResNet reference](https://github.com/ML4SCI/DeepLense/tree/0f17e80b4e8e5a720aeeea563573881ccd70adb0/Domain_Adaptation_for_DeepLense_Marcos_Tidball), "
        "[run records](docs/generated/P3_evidence.md) and [audit](docs/audits/P3_audit.md).", "",
    ]

    lines.extend(["#### ResNet follow-up on internal validation", "",
        "The checkpoint-selection images were reused. These are ensembles, so the scores do not "
        "replace the individual test results above. We averaged class probabilities across seeds "
        "and compared the original view with all square rotations and reflections.", "",
        "| Training recipe | Original view | All views | Corrected | Newly wrong |",
        "|---|---:|---:|---:|---:|"])
    for recipe in ("original", "revised"):
        record = _load(repo, Path(f"results/p6/p3_resnet_views_{recipe}_v1.json"))
        if record["provenance"]["git_dirty"]:
            raise ValueError("dirty validation run")
        ensemble = record["results"]["ensemble"]
        lines.append(f"| {recipe.title()} | {ensemble['original']['accuracy']:.2%} | "
                     f"{ensemble['averaged']['accuracy']:.2%} | {ensemble['corrected']} | {ensemble['spoiled']} |")
    lines += ["", "The revised recipe was already ahead at the same training epoch. The optimizer, "
              "decay and schedule changed together. Averaging views reduced log loss but increased "
              "binned calibration error in both ensembles. The revised accuracy gain was inconclusive. "
              "[Matched training epochs, class recalls and paired checks](docs/generated/P3_resnet_views.md).", ""]

    def report(name):
        return (repo / "docs/generated" / f"P6_arc_{name}.md").read_text()

    def counts(name, prefix, *, before=None):
        table = report(name)
        if before is not None:
            table, _ = table.split(before)
        line, = (line for line in table.splitlines() if line.startswith(prefix) and re.search(r"\d+/\d+", line))
        return re.findall(r"\d+/\d+", line)

    # Read the named row in the guarded table only. Use the lower injected mass.
    scale = report("scale")
    guarded = scale.split("## Guarded\n")[1].split("\n## ")[0]
    header, = (line for line in guarded.splitlines() if line.startswith("| Bank |"))
    columns = [field.strip() for field in header.strip("|").split("|")]
    bank = [dict(zip(columns, (field.strip() for field in line.strip("|").split("|")), strict=True))
            for line in guarded.splitlines() if line.startswith("| small_fine |")]
    small = min(bank, key=lambda cells: float(cells["Injected mass"]))
    total, = re.findall(r"(\d+) previously studied evaluation galaxies", scale)
    tol, = re.findall(r"Scoring tolerance ([\d.]+) arcsec", scale)
    rows = _load(repo, Path("results/p6/s3_arc_sector_trace_v1.json"))["results"]["rows"]
    folds = [f["matches"] for row in rows if row["scene"] == 1
             for r in row["records"] for f in r["sectors"]]
    old, new = (sum(m[key]["n"] > 0 for m in folds) for key in ("original", "all"))
    protected, = counts("protected", "- Higher injected small score")
    joint, = counts("joint_pixels", "- Injected above context")
    higher, paired = counts("fine_disk", "- Against center,")
    closer, _ = counts("fine_disk", "- Highest scoring local trial closer")
    oracle, _, nearest, _ = counts("fine_terms", "high | signal and cost |")
    average, *_ = counts("fine_repeat", "high | ")
    _, transfers, shared, _, moved_closer, increases = counts("repeat_transfer", "high | ")
    mse, peak, closer_bank, frozen, refit = counts("bank_error", "high | ")
    gain_share, = counts("bank_factors", "- gain largest")
    bank_share, = counts("gain_inputs", "- bank largest")
    soft_peak, soft_closer, soft_frozen, soft_refit = counts("local_gain", "soft_high | ")
    local_peak, local_closer, local_frozen, local_refit = counts("local_gain", "local_high | ")

    target = report("response").split("## Target with")[0]
    light_row, = (s for s in target.splitlines() if s.startswith("fit_grid → fit_true |"))
    light = light_row.split("|")[2].strip()
    cubic_row, = (line for line in report("spline").split("Method | Median")[0].splitlines()
                  if line.startswith("original | "))
    cubic_peak, cubic_error, cubic_closer, _, _ = re.findall(r"\d+/\d+", cubic_row)
    cubic_nearest, = counts("spline", "cubic | ")

    oracle_observed, exact_observed = counts("oracle_grid", "true_profile | All terms |")
    oracle_ideal, exact_ideal = counts("oracle_grid", "true_profile | Signal only |")
    space, fixed_center, reweighted = counts("projection_gap", "null | ")
    wide_control, wide_closer, wide_fixed, wide_paired = counts("eligible", "original | ", before="Method | Median")
    wide_nearest, wide_inside = counts("eligible", "wide_cubic | ")

    projected_control, projected_closer, projected_fixed, projected_pair = counts(
        "common_mode", "wide_cubic | ", before="Method | Median")
    projected_nearest, projected_inside = counts("common_mode", "profile | ")

    controls_grid, = counts("grid_error", "Both control errors lower | ", before="## Post hoc")
    grid_gap, = counts("grid_error", "Smooth above halo and paired random gap | ", before="## Post hoc")
    fixed_grid, = counts("grid_error", "Fixed halo term preserved | ", before="## Post hoc")

    def lost(term):
        _, positive, removed = counts("repeat_terms", f"high | Near injections | {term} |")
        if removed.split("/")[1] != positive.split("/")[0]:
            raise ValueError("inconsistent number of positive transfers")
        return removed

    return lines + [
        "### Can we locate a small halo in a complex galaxy?", "",
        f"**Blind development search.** In the [guarded fine search](docs/generated/P6_arc_scale.md) "
        f"with the smaller template, the detector located **{small['Located']}/{total}** injections "
        f"of {float(small['Injected mass']):,.0f} solar masses before truncation. A location had to exceed the alarm "
        f"threshold and fall within {tol} arcsec. It also flagged **{small['False']}/{total}** matched "
        "images without an injection. These galaxies had been studied before.", "",
        "**Local diagnostics.** We then examined selected regions in simulated lenses with COSMOS "
        "galaxy light. The nearby tests reuse locations and noise draws on a small subset. "
        "Counts below describe different checks and cannot be read as independent detections.", "",
        "| Check | What changed |",
        "|---|---|",
        f"| [Trace matching regions](docs/generated/P6_arc_sector_trace.md) | Searching beyond the opposite arc "
        f"increased sectors with a usable match from {old}/{len(folds)} to {new}/{len(folds)} across injected views. |",
        f"| [Protect the halo pattern](docs/generated/P6_arc_protected.md) and "
        f"[fit both views](docs/generated/P6_arc_joint_pixels.md) | Higher injected score in {protected} "
        f"versus no correction and {joint} versus context alone, respectively. |",
        f"| [Finer positions](docs/generated/P6_arc_fine_disk.md) | The combined score rose in {higher} "
        f"and the injection-minus-control difference rose in {paired}. The peak moved closer in {closer}. |",
        f"| [Simulation-only diagnostic](docs/generated/P6_arc_fine_terms.md) | Subtracting known noise and "
        f"smooth mismatch on fixed maps moved the peak closer in {oracle}. It picked the nearest trial in "
        f"{nearest}. A real search lacks these exact corrections. |",
        f"| [Average exposures](docs/generated/P6_arc_fine_repeat.md) | The peak moved closer in {average} "
        "nearby regions using high-overlap pixels. |",
        f"| [Check in both directions](docs/generated/P6_arc_repeat_transfer.md) | {transfers} proposals beat "
        f"the center on the other exposure. Of those, {shared} also did so without the halo. The final rule "
        f"moved closer in {moved_closer} and raised control scores in {increases}. |",
        f"| [Explain repeated peaks](docs/generated/P6_arc_repeat_terms.md) | Holding proposals fixed, "
        f"removing the simulated smooth mismatch erased {lost('Smooth mismatch')} positive preferences "
        f"near injections. Removing direct noise alone erased {lost('Direct noise')}. |",
        f"| [Predict errors from other arcs](docs/generated/P6_arc_bank_error.md) | The protected predictor "
        f"reduced smooth error in {mse} groups versus no correction. Control peaks did not increase in {peak}. "
        f"Positions improved in {closer_bank}. The signed response held up in {frozen} at fixed fit and {refit} after refitting. |",
        f"| [Trace the change after refitting](docs/generated/P6_arc_bank_factors.md) | The weights used to "
        f"borrow information from other arcs contributed most to the fitted correction change in {gain_share} near comparisons. |",
        f"| [Protect the average pattern](docs/generated/P6_arc_mean_gain.md) | Control peaks stayed flat "
        f"or fell in {soft_peak}. Positions improved in {soft_closer}. Signed response was preserved in "
        f"{soft_frozen} at fixed fit and {soft_refit} after refitting. |",
        f"| [Protect each trial and its local slopes](docs/generated/P6_arc_local_gain.md) | Control peaks "
        f"stayed flat or fell in {local_peak}. Positions improved in {local_closer}. Signed response was "
        f"preserved in {local_frozen} at fixed fit and {local_refit} after refitting. |",
        f"| [Supply the simulated source light](docs/generated/P6_arc_response.md) | At fixed fitted geometry, "
        f"the supplied light reduced target pattern error after exterior subtraction in {light}. This requires simulation truth. |",
        f"| [Fit smoother light from the image](docs/generated/P6_arc_spline.md) | Against the original target-only "
        f"maps, error fell in {cubic_error}. Peaks moved closer in {cubic_closer}. The nearest trial won in {cubic_nearest}. "
        f"Control peaks stayed flat or fell in {cubic_peak}. |",
        f"| [Supply the complete physical model](docs/generated/P6_arc_oracle_grid.md) | The nearest trial won "
        f"in {oracle_ideal} on the isolated signal and {oracle_observed} with both errors. The supplied "
        f"center beat the grid in {exact_ideal} and {exact_observed}, respectively. |",
        f"| [Separate subtraction and weighting](docs/generated/P6_arc_projection_gap.md) | For the simulated "
        f"halo versus no-halo contrast, subtraction cost more squared separation than weighting in {space}. "
        f"The center beat the no-halo alternative in {fixed_center} with fixed weights and {reweighted} "
        f"with weights optimized for noise alone. These are injected views. |",
        f"| [Use every eligible pixel](docs/generated/P6_arc_eligible.md) | Compared with original target-only "
        f"scores, control peaks stayed flat or fell in {wide_control}. The new peak was closer in {wide_closer} "
        f"and nearest in {wide_nearest}. Signed response was preserved in {wide_fixed} at fixed fit and "
        f"{wide_paired} after refitting. |",
        f"| [Remove the shared pattern for location](docs/generated/P6_arc_common_mode.md) | Compared with wide "
        f"cubic, ranking peaks stayed flat or fell in {projected_control} controls. Peaks moved closer in "
        f"{projected_closer}, were nearest in {projected_nearest} and inside tolerance in {projected_inside}. "
        f"Signed response was preserved in {projected_fixed} at fixed fit and {projected_pair} after "
        "refitting. Presence scores were unchanged. |",
        f"| [Predict errors by shifting the source grid](docs/generated/P6_arc_grid_error.md) | "
        f"Both error measures fell in {controls_grid} no-halo views. Grid changes favored smooth errors "
        f"over halo signals beyond the paired random reference in {grid_gap} nearby views. The predicted "
        f"correction preserved the fixed halo response in {fixed_grid}. No search decisions changed. |", "",
        "See the [ranking limits](docs/generated/P6_arc_margin.md), [pixel audit](docs/generated/P6_arc_footprint.md), "
        "[added pixel comparison](docs/generated/P6_arc_increment.md) and [independent review](docs/audits/P6_arc_response_review.md). "
        "The fine-position and repeat checks above use high-overlap pixels. **No new detector passed.** "
        "A [fixed pool of pixels](docs/generated/P6_arc_bank_split.md) also failed. "
        f"In the [follow-up](docs/generated/P6_arc_gain_inputs.md), changes in the protected patterns "
        f"contributed more than covariance changes in {bank_share} nearby comparisons. "
        "On these sites [no fixed blend](docs/generated/P6_arc_paired_bound.md) of the earlier "
        "corrections preserved every paired response. The [position bounds](docs/generated/P6_arc_blend_position.md) "
        "apply only to those archived maps. "
        "[Independent checks](docs/audits/P6_arc_bank_error_review.md). "
        "See the [method](docs/research/P6_arc_trace.md) and [checks](docs/audits/P6_arc_trace_review.md).", "",
    ]


def section(repo: Path) -> str:
    conf = _load(repo, CONFIRMATORY)["results"]["confirmatory"]
    desc = _load(repo, DESCRIPTIVE)["results"]
    ok, other = pass_claims((repo / CLAIMS).read_text())
    out = [BEGIN, "", *comparison(repo)]

    out += ["### Pre-registered tests (stage 1, `prereg-v1`)", "",
            f"Family `{conf['family']}`: {conf['n_tests']} one-sided tests, Holm correction at alpha = "
            f"{conf['alpha']}, {conf['bootstrap_resamples']:,} bootstrap resamples. The unit is the 5-seed ensemble "
            f"of each architecture. Source: `{CONFIRMATORY}`; audit: `docs/audits/P5_audit.md`.", "",
            "| Test | What it says | Ensemble | Estimate (C2: share; others: effect size) | Holm p | Supported |", "|---|---|---|---|---|---|"]
    for t in conf["tests"]:
        unit = UNIT_NAMES.get(t["model"], "none (data only)") if t["model"] else "none (data only)"
        out.append(f"| {t['hypothesis']} | {HYPOTHESES[t['hypothesis']]} | {unit} | {t['estimate']:.3f} | "
                   f"{_p(t['p_holm'])} | {'yes' if t['supported'] else 'no'} |")
    n_sup = sum(t["supported"] for t in conf["tests"])
    out += ["", f"{n_sup} of {conf['n_tests']} tests supported. How to read each test (the reading rules of D-115) "
            "is in `docs/claims.md` (C015).", ""]

    rungs = _rung_order(desc["rungs"])
    acc, floor = desc["model_accuracy"], desc["blind_floor"]["rungs"]
    out += ["### Accuracy on every test set (descriptive)", "",
            f"![Accuracy by rung]({FIG_ACC.as_posix()})", "",
            "Each row is one sealed test set (a rung of the shift ladder; R0 is the clean training distribution). "
            "Dots are the 5-seed ensembles; the grey bar is a lensing-blind model that sees only brightness "
            f"statistics (C017); the dotted line is a random guess. Source: `{DESCRIPTIVE}`.", "",
            "### When the models are confident, are they right? (descriptive)", "",
            f"![Confident answers]({FIG_SEL.as_posix()})", "",
            "Left: the share of images on which each ensemble is at least as confident as the threshold that answers "
            "80% of clean validation images (the registered abstention threshold). Right: accuracy on those "
            "confident answers. On a well-behaved model the share drops when images get harder and accuracy on what "
            f"remains stays high. Source: `{DESCRIPTIVE}` (`selective`).", "",
            "<details><summary>Table: accuracy per rung</summary>", "",
            "| Rung | " + " | ".join(UNIT_NAMES[u] for u in UNITS) + " | Lensing-blind |",
            "|---|" + "---|" * (len(UNITS) + 1)]
    for r in rungs:
        out.append(f"| {r} | " + " | ".join(f"{acc[u][r]:.3f}" for u in UNITS) + f" | {floor[r]['accuracy']:.3f} |")
    out += ["", "</details>", ""]

    out += ["### Audited claims", "",
            "Every claim below passed an independent audit (`docs/audits/`). It is copied from `docs/claims.md`; "
            "post hoc and descriptive claims are labelled as such.", ""]
    for cid, claim, audit in ok:
        out.append(f"- **{cid}** ({audit}): {claim}")
    if other:
        out += ["", "Not yet verified, so not reported here: " + ", ".join(other) + " (see `docs/claims.md`)."]
    out += ["", END]
    return "\n".join(out)


def figures(repo: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    desc = _load(repo, DESCRIPTIVE)["results"]
    rungs = _rung_order(desc["rungs"])
    acc, floor, sel = desc["model_accuracy"], desc["blind_floor"]["rungs"], desc["selective"]
    n_classes = len(next(iter(floor.values()))["recall"])
    y = list(range(len(rungs)))[::-1]
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK_2,
                         "xtick.color": INK_2, "ytick.color": INK_2, "figure.facecolor": SURFACE,
                         "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE})

    def style(ax, xlabel):
        ax.set_yticks(y, rungs)
        ax.set_xlim(0, 1.02)
        ax.set_xlabel(xlabel)
        ax.grid(axis="x", color="#e4e3df", linewidth=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)

    fig, ax = plt.subplots(figsize=(7.5, 7.2))
    ax.barh(y, [floor[r]["accuracy"] for r in rungs], height=0.6, color="#d9d8d3", label="Lensing-blind model")
    ax.axvline(1 / n_classes, color=MUTED, linestyle=":", linewidth=1.5, label="Random guess")
    offs = {"resnet18_scratch": 0.2, "resnet18_pt": 0.0, "vit_tiny": -0.2}
    for u in UNITS:
        ax.scatter([acc[u][r] for r in rungs], [v + offs[u] for v in y], s=34, color=COLORS[u],
                   edgecolor=SURFACE, linewidth=1.5, zorder=3, label=UNIT_NAMES[u])
    style(ax, "Accuracy (3 balanced classes)")
    ax.set_title("Accuracy of the frozen ensembles on each sealed test set", loc="left", color=INK, fontsize=11)
    fig.legend(*ax.get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, fontsize=9,
               bbox_to_anchor=(0.5, 0.995))
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(repo / FIG_ACC, dpi=150)
    plt.close(fig)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 7.2), sharey=True)
    for u in UNITS:
        e = sel[u]["ensemble"]
        cov = [e[r]["coverage"] for r in rungs]
        sacc = [e[r]["selective_accuracy"] if e[r]["selective_accuracy"] is not None else float("nan") for r in rungs]
        a1.scatter(cov, [v + offs[u] for v in y], s=34, color=COLORS[u], edgecolor=SURFACE, linewidth=1.5, zorder=3,
                   label=UNIT_NAMES[u])
        a2.scatter(sacc, [v + offs[u] for v in y], s=34, color=COLORS[u], edgecolor=SURFACE, linewidth=1.5, zorder=3)
    style(a1, "Share of images answered confidently")
    style(a2, "Accuracy on the confident answers")
    a2.axvline(1 / n_classes, color=MUTED, linestyle=":", linewidth=1.5)
    a1.set_title("How often the ensemble is confident", loc="left", color=INK, fontsize=11)
    a2.set_title("How often it is right when confident", loc="left", color=INK, fontsize=11)
    fig.legend(*a1.get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, fontsize=9,
               bbox_to_anchor=(0.5, 0.995))
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(repo / FIG_SEL, dpi=150)
    plt.close(fig)


def replace(readme: str, new: str) -> str:
    if BEGIN not in readme or END not in readme:
        raise SystemExit("README.md has no generated-section markers")
    head, rest = readme.split(BEGIN, 1)
    return head + new + rest.split(END, 1)[1]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(args.repo)
    readme = (repo / "README.md").read_text()
    new = replace(readme, section(repo))
    if args.check:
        if new != readme:
            print("README.md generated section is stale: run python scripts/make_readme.py")
            return 1
        print("README.md generated section is up to date")
        return 0
    (repo / FIG_DIR).mkdir(parents=True, exist_ok=True)
    figures(repo)
    (repo / "README.md").write_text(new)
    print(f"wrote README.md section, {FIG_ACC} and {FIG_SEL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
