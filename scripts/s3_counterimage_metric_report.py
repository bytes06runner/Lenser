"""Summarize both public catalogue experiments from their pinned results."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_counterimage_metric as run

R = run.report
PIN = ("results/p6/s3_counterimage_metric_v1.json", "eb74adc", "269ba86")
FIG = ROOT/"docs/generated/figures/P6_counterimage.png"


def totals(d, name):
    rows = [row for f in d["folds"] for group in f["arms"][name]["attempts"].values()
            for row in group]
    return [sum(row[k] for row in rows) for k in ("hits", "targets", "predictions")]


def figure(base, after):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, panels = plt.subplots(1, 3, figsize=(11, 3.6))
    rows = [base["summary"]["arms"]["round_shear"], base["summary"]["arms"]["oval_shear"],
            after["summary"]["arms"]["oval_shear"]]
    colors = ["#57667c", "#04776f", "#b54b23"]
    labels = ["Round + shear", "Oval + shear", "Oval + shear,\nreweighted"]
    for i, (key, name, hint) in enumerate([("loss", "Set error (arcsec)", "Lower is better"),
                                         ("fraction", "Close matches", "Higher is better"),
                                         ("unmatched", "Unmatched per anchor", "Lower is better")]):
        ax = panels[i]
        values = [row[key] for row in rows]
        ax.barh(range(3), values, color=colors, height=.52)
        ax.set_xlim(0, max(values)*1.42)
        ax.set_ylim(2.5, -.5)
        ax.set_yticks(range(3), labels if i == 0 else [""]*3)
        ax.tick_params(length=0)
        ax.set_xticks([])
        ax.spines[:].set_visible(False)
        ax.set_title(name, loc="left", fontsize=12, weight="bold")
        ax.set_xlabel(hint, loc="left", color="#43546c")
        for j, val in enumerate(values):
            label = f"{val:.2%}" if i == 1 else f"{val:.2f}"
            ax.text(val + .03*max(values), j, label, va="center", fontsize=10)
    fig.suptitle("MACS1206   /   Predicting other images of a known source",
                 x=.03, ha="left", weight="bold", fontsize=15)
    fig.text(.03,.04,"One cluster   •   Equal weight per redshift block   •   No small-halo detection measured",
             color="#43546c")
    fig.tight_layout(rect=(0,.1,1,.96))
    with FIG.open("xb") as stream:
        fig.savefig(stream, format="png", dpi=140)
    plt.close(fig)


def main():
    _, base = R.archive(*R.BASE)
    cfg, d = R.archive(*PIN)
    if d["ledger"] != base["ledger"] or run.compare(base, d["folds"], cfg) != d["comparison"]:
        raise ValueError("paired analysis changed")
    print("# D-461 · Did accounting for image distortion help?\n")
    print(f"[Protocol](../research/P6_counterimage_metric.md) · [D-460](P6_counterimage.md) · "
          f"[All attempts](../../{PIN[0]})\n")
    print("![Overview of position error and matching](figures/P6_counterimage.png)\n")
    print("## New fit objective\n")
    R.table(cfg, d)
    s = d["comparison"]
    print(f"\nFor oval plus shear the relative error reduction was {s['gain']:.2%} "
          f"across {s['wins']}/{len(d['blocks'])} block wins. Worst remaining mean gain "
          f"after omitting one block was {s['omission_min']:.3f} arcsec. "
          f"Screen passed: {s['passed']}. Failed checks: "
          + ", ".join(k for k, ok in s["gates"].items() if not ok) + ".")
    print("\n## Repeated directions, without weighting\n")
    print("Fit | Hits | Targets | Predicted | Fits on limits by parameter")
    print("---|---:|---:|---:|---")
    for label, record in [("D-460", base), ("D-461", d)]:
        for arm in cfg["arms"]:
            names = ["strength", "core", "shape E", "shape cross", "shear E", "shear cross"]
            bounds = R.Counter(names[i] for f in record["folds"] for i in f["arms"][arm]["bounds"])
            desc = ", ".join(f"{k} {v}" for k, v in sorted(bounds.items()))
            print(label+" "+arm, *totals(record, arm), desc, sep=" | ")
    print("\nRotating anchors reuses the same galaxies. Raw totals count the same position "
          "multiple times and do not define the decision. More unassigned predictions can "
          "include physical images omitted from the catalogue.")
    if "--figure" in sys.argv:
        figure(base, d)


if __name__ == "__main__":
    main()
