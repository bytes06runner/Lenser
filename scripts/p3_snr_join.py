#!/usr/bin/env python3
"""Join per-image information measures to the trained models' test predictions (P3, descriptive; D-034/D-037).

Question: as the physically available substructure signal shrinks, do accuracy and stated confidence shrink
with it? For each substructure class (cdm, axion) and each information measure (oracle, linearised and refit
S/N from results/p3/information_v1.json), the test images are cut into equal-count bins of that measure,
and per bin we report accuracy, mean confidence (max probability), their gap, mean P(true class) and mean
P(no_sub). Also the rank (Spearman) correlation between the measure and P(true class), with a bootstrap
interval. Done for each seed and for the seed ensemble (mean of probabilities). No temperature scaling.

Inputs: the committed simulator baseline results (one results.json), the weights/logits folder written by that
job (gitignored; every logits file is checked against its SHA-256 in results.json before use), and the
committed information results. This is DESCRIPTIVE (P3): it fits nothing and claims nothing; the
confirmatory version of this analysis is fixed in the P4 pre-registration.

Usage: python scripts/p3_snr_join.py configs/p3_snr_join_v1.yaml results/p3/snr_join_v1.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import yaml

CLASS_IDS = {"no_sub": 0, "cdm": 1, "axion": 2}


def load_test_logits(results: dict, models_dir: Path) -> dict[str, dict[int, tuple[np.ndarray, np.ndarray]]]:
    """{model: {seed: (test_logits, test_labels)}}; refuses files whose SHA-256 differs from results.json."""
    from lenser.hashing import file_sha256

    out: dict[str, dict] = {}
    for c in results["chunks"]:
        rec = c["files"]["logits"]
        path = models_dir / rec["path"]
        if not path.exists():
            raise FileNotFoundError(f"{path} missing (pull the job's outputs first)")
        if file_sha256(path) != rec["sha256"]:
            raise ValueError(f"{path}: SHA-256 differs from the committed results file")
        with np.load(path, allow_pickle=False) as z:
            out.setdefault(c["model"], {})[int(c["seed"])] = (z["test_logits"], z["test_labels"])
    return out


def class_slices(labels: np.ndarray) -> dict[str, np.ndarray]:
    """Indices of each class in test order; the generator writes class blocks in index order."""
    sl = {}
    for name, k in CLASS_IDS.items():
        idx = np.flatnonzero(labels == k)
        if len(idx) and not np.array_equal(idx, np.arange(idx[0], idx[0] + len(idx))):
            raise ValueError(f"class {name} is not one contiguous block in the test labels")
        sl[name] = idx
    return sl


def equal_count_bins(values: np.ndarray, n_bins: int) -> np.ndarray:
    """Bin index 0..n_bins-1 by rank (ties broken by order, so bins have equal counts within 1)."""
    order = np.argsort(values, kind="mergesort")
    bins = np.empty(len(values), dtype=int)
    bins[order] = (np.arange(len(values)) * n_bins) // len(values)
    return bins


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    from scipy.stats import spearmanr

    return float(spearmanr(x, y).statistic)


def binned_table(measure: np.ndarray, probs: np.ndarray, true_class: int, n_bins: int) -> list[dict]:
    bins = equal_count_bins(measure, n_bins)
    pred = probs.argmax(1)
    conf = probs.max(1)
    rows = []
    for b in range(n_bins):
        m = bins == b
        acc = float(np.mean(pred[m] == true_class))
        rows.append({"bin": b, "n": int(m.sum()), "measure_min": float(measure[m].min()),
                     "measure_median": float(np.median(measure[m])), "measure_max": float(measure[m].max()),
                     "accuracy": acc, "mean_confidence": float(conf[m].mean()),
                     "confidence_minus_accuracy": float(conf[m].mean()) - acc,
                     "mean_p_true": float(probs[m, true_class].mean()), "mean_p_no_sub": float(probs[m, 0].mean())})
    return rows


def analyse(probs: np.ndarray, labels: np.ndarray, info: dict, measures: list[str], n_bins: int,
            n_boot: int, boot_seed: int) -> dict:
    from lenser.stats import bootstrap_ci

    sl = class_slices(labels)
    nos = sl["no_sub"]
    out = {"no_sub_reference": {"n": int(len(nos)), "accuracy": float(np.mean(probs[nos].argmax(1) == 0)),
                                "mean_confidence": float(probs[nos].max(1).mean())}}
    for cls in ("cdm", "axion"):
        idx = sl[cls]
        p = probs[idx]
        k = CLASS_IDS[cls]
        res = {}
        for meas in measures:
            x = np.asarray(info[cls]["per_image"][meas], dtype=np.float64)
            if len(x) != len(idx):
                raise ValueError(f"{cls}/{meas}: {len(x)} values for {len(idx)} test images")
            pt = p[:, k]
            ci = bootstrap_ci(lambda j: spearman(x[j], pt[j]), len(x), n_boot=n_boot, seed=boot_seed)
            res[meas] = {"spearman_measure_vs_p_true": ci, "bins": binned_table(x, p, k, n_bins)}
        out[cls] = res
    return out


def make_figure(table: dict, measures: list[str], title: str, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, len(measures), figsize=(4.2 * len(measures), 6.4), squeeze=False)
    for r, cls in enumerate(("cdm", "axion")):
        for c, meas in enumerate(measures):
            ax = axes[r][c]
            rows = table[cls][meas]["bins"]
            x = [row["measure_median"] for row in rows]
            ax.plot(x, [row["accuracy"] for row in rows], "o-", label="accuracy")
            ax.plot(x, [row["mean_confidence"] for row in rows], "s--", label="mean confidence")
            ax.set_xscale("log")
            ax.set_ylim(0, 1.02)
            ax.set_title(f"{cls}: {meas}", fontsize=9)
            ax.set_xlabel("median S/N in bin")
            if c == 0:
                ax.set_ylabel("fraction")
            if r == 0 and c == 0:
                ax.legend(fontsize=8)
    fig.suptitle(title + " (descriptive, P3)", fontsize=10)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.metrics import softmax
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    cfg = yaml.safe_load(Path(args.config).read_text())
    found = sorted(Path(cfg["sim_results_dir"]).glob("*/*/results.json"))
    if len(found) != 1:
        raise SystemExit(f"expected one simulator results.json under {cfg['sim_results_dir']}, found {found}")
    sim_doc = read_results(found[0])
    info_doc = read_results(Path(cfg["information"]))
    if info_doc["results"]["pairs_with"] != cfg["pairs_with"]:
        raise SystemExit("information results are not paired with the configured test split")
    info = info_doc["results"]["variants"][cfg["variant"]]["classes"]
    logits = load_test_logits(sim_doc["results"], Path(cfg["models_dir"]))
    measures, n_bins = list(cfg["measures"]), int(cfg["n_bins"])
    results = {"sim_results": found[0].as_posix(), "information": cfg["information"], "variant": cfg["variant"],
               "models": {}}
    fig_dir = Path(cfg["figure_dir"])
    for model, seeds in sorted(logits.items()):
        labels = next(iter(seeds.values()))[1]
        if any(not np.array_equal(l, labels) for _, l in seeds.values()):
            raise ValueError(f"{model}: test labels differ between seeds")
        per_seed = {str(s): analyse(softmax(lg), labels, info, measures, n_bins, int(cfg["n_boot"]), int(cfg["boot_seed"]))
                    for s, (lg, _) in sorted(seeds.items())}
        ens = np.mean([softmax(lg) for lg, _ in seeds.values()], axis=0)
        ens_table = analyse(ens, labels, info, measures, n_bins, int(cfg["n_boot"]), int(cfg["boot_seed"]))
        fig = fig_dir / f"p3_snr_join_{model}.png"
        make_figure(ens_table, measures, f"{model}, ensemble of {len(seeds)} seeds", fig)
        results["models"][model] = {"seeds": sorted(int(s) for s in seeds), "per_seed": per_seed,
                                    "ensemble": ens_table, "figure": fig.as_posix()}
    prov = provenance.collect(seed=int(cfg["boot_seed"]), config=cfg,
                              dataset_version=sim_doc["provenance"]["dataset_version"], entry_point=__file__,
                              packages=(*provenance.DEFAULT_PACKAGES, "scipy", "matplotlib"))
    write_results(args.out, results=results, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"p3_snr_join: wrote {args.out}; figures in {fig_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
