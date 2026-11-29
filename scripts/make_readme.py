"""Write the generated results section of README.md and its figures from committed files only.

Rule 1: every number in the README comes from a committed results file through this script. It reads
  results/p5/confirmatory_v1.json   the pre-registered tests of prereg-v1 (audited in docs/audits/P5_audit.md)
  results/p5/descriptive_v1.json    per-rung accuracy, the lensing-blind floor, confident-answer accuracy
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


def section(repo: Path) -> str:
    conf = _load(repo, CONFIRMATORY)["results"]["confirmatory"]
    desc = _load(repo, DESCRIPTIVE)["results"]
    ok, other = pass_claims((repo / CLAIMS).read_text())
    out = [BEGIN, ""]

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
