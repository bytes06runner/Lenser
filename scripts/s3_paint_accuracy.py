"""Accuracy of the stage-3 GPU painter against lenstronomy (D-160, D-161).

  python scripts/s3_paint_accuracy.py --n 4 --out results/p6/s3_paint_accuracy_v1.json
  python scripts/s3_paint_accuracy.py --n 3 --los --out results/p6/s3_paint_accuracy_los_v1.json
  python scripts/s3_paint_accuracy.py --n 3 --los --fg --out results/p6/s3_paint_accuracy_los_v2.json

For n lenses per class (Model I recipe, image seeds image_seed(4, 0, class, i)), one recipe-Sersic source is painted at
supersampling 4 on the 150 x 150 grid by lenser.s3_stream.paint, (a) with exact deflections of the main lens and
point masses plus the interpolated rest (D-161) and (b) with interpolation only (D-160 as first written). Both are
compared with lenstronomy's own renders at supersampling 4 and 8 (8 = the reference). Errors are reported as the
largest per-pixel difference in units of that pixel's noise standard deviation, sqrt((background x t)^2 + counts),
with t = 10^3.25 s (the middle of Model I's exposure range). `--los` uses pyHalo subhaloes with line-of-sight haloes
(normalisation 1), where the multi-plane part of the deflection is interpolated. `--pm-window` sets how point masses
are made exact (0: everywhere, as in results v1; > 0: only near each one, the painter's default since D-161's
amendment). `--fg` (with --los) also gives the painter the foreground map (lenser.sim.bank.foreground_map: where rays
cross the main-lens plane after the haloes in front of it), so the exact parts are evaluated there (D-161 amendment 2).

Rule 1: the numbers in the decision log come from the results file this writes.
"""
from __future__ import annotations

import argparse
import dataclasses
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

EXPOSURE = 10 ** 3.25
BACKGROUND = 0.01


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--los", action="store_true")
    ap.add_argument("--pm-window", type=float, default=None,
                    help="point-mass window half-width in arcsec (default: lenser.s3_stream.PM_WINDOW; 0 = exact "
                         "everywhere)")
    ap.add_argument("--fg", action="store_true", help="give the painter the foreground map (needs --los)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    if args.fg and not args.los:
        raise SystemExit("--fg needs --los")
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")

    import torch

    from lenser import provenance
    from lenser import s3_stream as S
    from lenser.results_io import write_results
    from lenser.sim import bank, raymap
    from lenser.sim import deeplense_like as dl

    base = dl.DeepLenseLikeSimulator(dataclasses.replace(dl.PRESETS["deeplensesim_model_I"], noise=False))
    if args.los:
        base = dl.with_world(base, substructure_model="pyhalo_cdm", pyhalo_los_normalization=1.0)
    rec = S.Recipe.from_settings(base.s)
    window = S.PM_WINDOW if args.pm_window is None else float(args.pm_window)
    ref_sims = {ss: dl.DeepLenseLikeSimulator(dataclasses.replace(base.s, supersampling=ss)) for ss in (4, 8)}
    rows = []
    for label in dl.CLASSES:
        for i in range(args.n):
            parts = base.draw(label, dl.image_seed(4, 0, dl.CLASSES.index(label), i))
            src = parts.src_kw[0]
            d = {"clean": np.zeros(1, bool), "family": np.array([2]), "flux": np.array([rec.flux]),
                 "R": np.array([rec.source_r_sersic]), "n": np.array([rec.source_n_sersic]),
                 "e1": np.array([rec.source_e1]), "e2": np.array([rec.source_e2]),
                 "offset": np.array([[src["center_x"], src["center_y"]]]), "galaxy": np.zeros(1, int),
                 "rotation": np.zeros(1), "clump_share": np.zeros(1), "clump_R": np.zeros((1, S.MAX_CLUMPS)),
                 "clump_pos": np.zeros((1, S.MAX_CLUMPS, 2)), "clump_w": np.zeros((1, S.MAX_CLUMPS)),
                 "psf_family": np.array([0]), "psf_fwhm": np.array([rec.psf_fwhm]), "moffat_beta": np.array([3.0]),
                 "pixel_scale": np.array([rec.pix_scale]), "background_rms": np.array([BACKGROUND]),
                 "exp_time": np.array([EXPOSURE]), "double_poisson": np.zeros(1, bool), "shift": np.zeros((1, 2)),
                 "d4": np.zeros(1, int)}
            beta = torch.tensor(raymap.ray_map(base, parts))[None]
            a = bank.analytic_from_parts(parts)
            an = {"macro": torch.tensor(a["macro"])[None], "pm": torch.tensor(a["pm"])[None], "pm_window": window}
            fg_max = None
            if args.fg:
                fg = bank.foreground_map(base, {}, dl.image_seed(4, 0, dl.CLASSES.index(label), i), 0.0)
                if fg is not None:
                    an["fg"] = torch.tensor(fg)[None]
                    fg_max = float(np.abs(fg).max())
            hybrid = S.paint(beta, d, None, rec, base.s.num_pix, noise=False, analytic=an)[0].numpy()
            interp = S.paint(beta, d, None, rec, base.s.num_pix, noise=False)[0].numpy()
            refs = {ss: EXPOSURE * sim.render_flux(parts.lens_list, parts.lens_kw, parts.src_list, parts.src_kw,
                                                   parts.lens_redshifts) for ss, sim in ref_sims.items()}
            sigma = np.sqrt((BACKGROUND * EXPOSURE) ** 2 + np.abs(refs[8]))

            def worst(img, ref):
                return float(np.max(np.abs(img - ref) / sigma))

            rows.append({"label": label, "index": i, "n_point_masses": int(a["pm"].shape[0]),
                         "n_line_of_sight": int(parts.n_line_of_sight), "fg_max_arcsec": fg_max,
                         "hybrid_vs_ss8": worst(hybrid, refs[8]), "interp_only_vs_ss8": worst(interp, refs[8]),
                         "lenstronomy_ss4_vs_ss8": worst(refs[4], refs[8]), "hybrid_vs_ss4": worst(hybrid, refs[4])})
            print(rows[-1], flush=True)
    summary = {k: {c: max(r[k] for r in rows if r["label"] == c) for c in dl.CLASSES}
               for k in ("hybrid_vs_ss8", "interp_only_vs_ss8", "lenstronomy_ss4_vs_ss8", "hybrid_vs_ss4")}
    res = {"rows": rows, "max_by_class": summary, "exposure_s": EXPOSURE, "background_rms": BACKGROUND,
           "pm_window_arcsec": window,
           "line_of_sight": bool(args.los), "foreground_map": bool(args.fg),
           "note": "max over pixels of |painter - lenstronomy| / per-pixel noise sigma; few lenses, so a check of the "
                   "method, not a population estimate"}
    prov = provenance.collect(seed=4, config={"n": args.n, "los": bool(args.los), "fg": bool(args.fg),
                                              "pm_window": window,
                                                      "preset": "deeplensesim_model_I"},
                              dataset_version="stage-3 painter accuracy", entry_point=__file__, repo_root=ROOT)
    write_results(out, results=res, provenance=prov)
    print(f"s3_paint_accuracy: wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
