# P3 focused re-check: fixes claimed in D-044 (and D-045)

- Date: 2026-11-16 (06:07 IST)
- Reviewer: independent reviewer (given only the repo path, the earlier audit and the list of claimed fixes)
- Re-checked commit: `20e7b2b` (fresh clone into a scratch directory outside the repo, `git checkout 20e7b2b`, tree
  clean). Also checked the two later commits `64af798` (D-045, colossus cache prewarm) and `ebd3350` (job pins) in a
  second fresh clone at `ebd3350`.
- Interpreter: the main checkout's `.venv/bin/python` with `PYTHONPATH=<clone>/src`; `import lenser` resolved to the
  clone. Note: that environment has pyHalo **1.4.3** installed, while `pyproject.toml` pins 1.4.6 (see N7).
- Gitignored data READ (not modified) from the main checkout: `data/raw/cosmos_real_galaxy/COSMOS_23.5_training_sample`.
- Nothing downloaded, no network. Nothing in the main checkout changed except this file. No commit, no push.

## 1. What I ran

| Check | Result |
|---|---|
| `make test` at `20e7b2b` | 314 passed, 1 skipped (network); exit 0 |
| `make test` at `ebd3350` | 317 passed, 1 skipped; exit 0 |
| `scripts/p3_report.py --check`, `scripts/p3b_report.py --check`, `scripts/p1_report.py --check` (both commits) | all up to date |
| H1: 12 pyHalo realizations (test-split seeds, `pyhalo_log_mlow` 7) with the new default vs the override `pyhalo_log_m_host=13.3, pyhalo_c_host=6.0`; pyHalo `CDM` wrapped to record its inputs | default passes `log_m_host=12.0`, `c_host=None` (pyHalo then derives it); mean subhaloes 291 vs 1527 (old host); per-image host follows the drawn lens mass when `main_halo_log10_mass_sigma > 0` |
| H1 physics: Einstein radius and implied host mass of the R0 lens | `main_halo_mass` (10^12) enters only through the point-mass Einstein-radius formula: theta_E = 1.28 arcsec, projected mass inside theta_E (angular-diameter distances) 5.9e11 Msun, singular-isothermal velocity dispersion 322 km/s, isothermal extrapolation to r200 gives log10 M200 = 13.4 (see N1) |
| H1 effect on the information limit: `batch_one` on 3 pyHalo CDM test images, both host masses | oracle S/N about 2 (host 10^12) vs 9.5-13.4 (host 10^13.3); refit S/N 0.03-0.65 in both |
| M1: `scripts/p4_power.py configs/p4_power_v2.yaml` (full n_sim) | bit-identical to `results/p4/power_v2.json`; analytic check (1.96 sqrt(p(1-p)/n)) matches both units |
| M2: 20 draws (10 galaxies x 2 rotations) from the test pool through `_real_source` in both modes, rendered unlensed with no PSF on a 6.4 arcsec grid, 0.02 arcsec pixels, 5x supersampled, off-centre; own moment code | see row M2 and N3 |
| M3: `batch_one` returns `refit_nfev` and `refit_shift_steps`; `p3_information.py` writes them | yes (values 4-5 evaluations, 1.8-9.3 steps on the images above) |
| COSMOS inventory v2: pools, overlaps, first five stamp sides recomputed; three catalogue/image files hashed | 13389/1643/1606, 0 overlaps, stamp sides equal to the file; hashes match `data/manifests/cosmos_23.5_v2.sha256`; manifest SHA-256 matches the results file |
| FIT_STATUS rule against the sample README | README: last of 5 numbers is SERSICFIT's status, 0 or 5 = failure; code matches; column present in the catalogue |
| `lenser.sim.resample`: Gaussian blob from 5 source scales; identity; orientation; edge coverage for both instrument presets | flux and centroid kept; identity exact; orientation kept; HST F160W preset leaves a 1-pixel zero frame (N2) |
| `scripts/p4_gpu_estimate.py`: recomputed from the two committed P3 results files | 6.509 + 6.112 + 10.129 = 22.75 GPU-hours, equal to `results/p4/gpu_estimate_v1.json` |
| D-045: `tests/test_parallel.py`; the same pyHalo parallel test with `prewarm_caches` replaced by a no-op (4 repeats) | with prewarm 3/3 pass; without it 2 of 4 fail with `FileExistsError`, so the test does reproduce the crash condition |
| Job pins | `p3b_information_pyhalo_v2` and `p4_design_severities_v3` pinned to `64af798`, which contains the H1 code and the prewarm |
| Tags, seals, shifted evaluation | no tags in the clones or the main checkout; `data/sealed/` empty; no FROZEN manifest; `frozen_model_path`/`open_sealed_set` used nowhere outside `lenser.seal`; the only weight load is the best-checkpoint restore in `lenser.train` |

## 2. Items

| Item | Result | Note |
|---|---|---|
| H1 code: host mass = this image's lens mass, override works, recorded in params, test added | PASS | implemented exactly as D-044 describes |
| H1 physics: the new default is the right host mass | UNCLEAR | the earlier audit's premise (that the 10^12 Msun "main halo mass" is a halo mass) does not hold in this code: it is the mass of a point lens with the same Einstein radius. An isothermal lens with this Einstein radius implies a host of about 10^13.4 Msun, close to pyHalo's old default 10^13.3. The fix may have swapped a 20x-too-heavy host for a 20x-too-light one; subhalo numbers drop 5x and oracle S/N about 5x. New defect N1 |
| H1 v2 configs (`p3b_information_pyhalo_v2`, `p4_design_severities_v2`) and registry entries | PASS | registry entries present; information v2 pairs with the P3 test split (same seeds); design v2 superseded by v3 (D-045, new split id 2, registered) |
| H1 v1 runs labelled superseded where mentioned | FAIL | docs pass: D-044, D-045, HANDOFF, HANDOFF_LOG label them; but `scripts/p3b_report.py` reads the v1 pyHalo and v1 design paths and would render them without any superseded label if committed (N4) |
| M1: per-class and pooled units in `p4_power.py` | PASS | reproduces bit for bit |
| M1: draft uses the right unit | UNCLEAR | P-1/P-2 per class is right; "per-class unit for class-wise ECE" is not: `lenser.uncertainty.classwise_ece` uses all images of all classes and equal-width bins, while the draft says 15 equal-mass bins and the floor script simulates top-label ECE only (N5) |
| M2: twin size and ellipticity measured on the prepared stamp | PASS | as claimed: elliptical half-light radius within 2% for 17/20 draws, position angle within 2 degrees, axis ratio equal for n < 2 |
| M2: real vs twin is one factor (learning note: isolates lumpiness) | UNCLEAR | for high Sersic index (n 4.8-6, 3/20 draws) half-light radii differ by 6-16% and the twin loses 3-8% of its flux outside 6.4 arcsec; second-moment radius real/twin median 0.84 (range 0.42-1.01) because the stamp is truncated at 2 sigma and the twin is not (N3) |
| M2 orientation conventions | PASS | INTERPOL rotation and twin angle agree within 2 degrees on real galaxies; tests check only the ellipticity magnitude |
| M3: diagnostics recorded; upper-bound reading in code and D-044 | PASS | docstring and D-044; the reading is not yet in the pre-registration metrics section or the glossary (N6) |
| M4: data cards | PASS | COSMOS downloaded with checksums and v2 superseding note; pyHalo/Colossus/`lenser.sim` cards current. The pyHalo card does not list the new `pyhalo_log_m_host`/`pyhalo_c_host` settings (minor) |
| L1: COSMOS inventory v2 | PASS | recomputed independently |
| L2: design-note defaults and mass sheet | PASS | |
| L3: Kaggle-copy loader checks disjointness by content hash | PASS | `assert_disjoint` in `prepare_kaggle` |
| L4: correction of the under-training reading | PASS | D-044; draft §2 still cites "P3 under-training evidence (D-032, D-040)" without the D-044 qualification (wording only) |
| L5: pre-registration wording (C1 half-established, design split, F7) | PASS | |
| L6: predictions doc, lowest-S/N CDM bins overconfident | PASS | |
| L8: claims C011-C014 | PASS | each matches its evidence as verified in the earlier audit; C012 labelled post hoc, C014 descriptive |
| L9: no non-verbatim double quotes | PASS | |
| L10: rule-4 exception recorded | PASS | recorded in D-044; not repeated in the `lenser.sim` data card |
| L11: FIT_STATUS check and pixel scale from the catalogue | PASS | matches the sample README; no galaxy currently excluded by it (counts unchanged) |
| L7: README, master plan, HANDOFF | PASS | |
| New: `lenser.sim.resample` flux, centring | PASS | flux and centroid kept to 4 decimals for smooth sources |
| New: `lenser.sim.resample` field of view | FAIL | `fov_num_pix` covers the target with pixel EDGES, but bilinear sampling needs pixel CENTRES: for the `hst_wfc3_f160w` preset (0.08 arcsec) the outer ring of the 150x150 output (596 pixels) is set to 0 (N2) |
| New: `p4_gpu_estimate.py` / `gpu_estimate_v1.json` | PASS | reproduced; excludes data generation, the 30-vs-50-epoch validation comparison and evaluation (say so where the total is quoted) |
| New: `p3b_report.py` and `P3b_evidence.md` | PASS | `--check` up to date (see N4 for future inputs) |
| D-045: prewarm in `lenser.parallel`, called before both process pools | PASS | the only two process pools in `src/` and `scripts/`; names discovered from the installed source (also creates two harmless folders, `myModule` and `unit_test`, from colossus docstrings/tests). Prewarm creates folders only; concurrent writes of colossus cache files are not addressed (not observed failing) |
| D-045 test reproduces the crash condition | PASS | fails without the prewarm, passes with it |
| No `prereg-v1` / `models-frozen-v1` tag, no sealed set, no shifted evaluation | PASS | remote tags not checked (no network) |

Counts (29 rows): 24 PASS, 2 FAIL (report code for superseded v1 files; resample field of view), 3 UNCLEAR
(H1 physics, M1 class-wise ECE unit, M2 single factor).

## 3. New defects

### High

- **N1. Host mass for pyHalo may now be too light by about 20x.** `main_halo_mass` is used only in
  `theta_e()`, the Einstein radius of a point mass; it is the mass inside the Einstein radius in DeepLenseSim's
  luminosity-distance convention, not a virial halo mass. pyHalo's `log_m_host` is a virial host mass (it sets the
  host concentration and the subhalo density through `host_scaling_factor`). For the R0 lens (theta_E 1.28 arcsec,
  z 0.5/1.0) an isothermal profile gives sigma about 322 km/s and log10 M200 about 13.4, close to pyHalo's old
  default. With the new default, subhaloes drop about 5x and the oracle S/N about 5x on the images checked; the
  refit S/N stayed below 1 either way on 3 images, so C2's direction may survive, but F5 severities and P-4 depend
  on it. The running `p3b_information_pyhalo_v2` and `p4_design_severities_v3` jobs use host 10^12.
  **Fix:** choose the host mass from a stated relation (for example the isothermal or a published
  velocity-dispersion/halo-mass relation, entered through the scripted search) and record it as a decision;
  pass it through `pyhalo_log_m_host` in new configs (or change the default in code with a test); treat the
  current v2/v3 pyHalo outputs as a sensitivity variant, not the primary F5. Reword D-044's "the image's own lens"
  justification. Must be settled before the F5 severities are fixed in the pre-registration.

### Medium

- **N2. Resampling leaves a zero frame for the HST preset.** `fov_num_pix(150, 0.05, 0.08)` = 94 input pixels: the
  outermost output pixel centres (+-3.725 arcsec) lie beyond the last input pixel centre (+-3.72), so
  `map_coordinates(mode="constant")` returns NaN there and `fill=0` writes a 1-pixel black border (596 pixels).
  Euclid VIS (0.101) is unaffected by luck. A classifier can react to such a border, which would contaminate F7.
  **Fix:** add a margin of at least one input pixel in `fov_num_pix` (or interpolate the half-pixel margin with
  `mode="nearest"`) and add a test that no output pixel inside the input field of view is filled, for both presets.
- **N3. Twin vs real galaxy still differs in concentration.** Half-light size and orientation now match, but the
  real stamp is truncated at 2 sigma and the twin is an untruncated Sersic, so second moments differ (median 0.84,
  down to 0.42) and high-n twins (n near 6) miss by 6-16% in half-light radius on a finite field. F4 would then
  mix lumpiness with profile wings for high-n galaxies. **Fix:** cap n for the F4 pool or truncate the twin at the
  same isophote, add a test on real galaxies with a stated tolerance (the current twin test is true by
  construction), and soften the learning note's "isolates lumpiness as one factor" until then.
- **N4. Superseded v1 results would appear unlabelled on the generated page.** `scripts/p3b_report.py` reads
  `p3b_information_pyhalo_v1.json` and `p4_design_severities_v1.json` (not v2/v3); D-044 and D-045 say v1 files, if
  committed, are labelled superseded, but the generator adds no label. Fix the paths and add the label before any
  v1 file is committed.

### Low

- **N5.** Pre-registration §4: class-wise ECE is specified with 15 equal-mass bins and a per-class noise floor, but
  `classwise_ece` uses equal-width bins over all images and no script simulates its floor. Align estimator, binning
  and floor before the tag.
- **N6.** The refit S/N upper-bound reading (M3) is in code and D-044 only; add it to the pre-registration §4 and
  the glossary entry *Refit S/N*. `lenser/sim/sources.py`'s module docstring still says the twin comes from
  SERSICFIT.
- **N7.** The main checkout's environment has pyHalo 1.4.3 while `pyproject.toml`, the data card and the HANDOFF say
  1.4.6; local tests and these checks ran on 1.4.3 (re-run `make setup`). Whether 1.4.6 handles `c_host=None`
  identically was not checked (no downloads).
- **N8.** The GPU-hour total (22.75) covers final training only; the draft should say it excludes data
  generation, the validation epoch comparison and evaluation.

## 4. Verdict

All D-044 fixes are present, and every result that could be rerun reproduced (power v2 bit for bit, COSMOS
inventory v2, GPU estimate). The D-045 prewarm works and its test really reproduces the crash condition. The
pyHalo code does what D-044 says, but the physics behind the H1 fix is doubtful (N1): the simulator's 10^12 Msun is
an Einstein-radius mass, and the host it implies is close to pyHalo's old default. The resampler that F7 depends on
has an edge defect for the HST preset (N2).

**Readiness for the P4 tag: not yet.** Before `prereg-v1`, besides closing the draft's §10 items: settle the
host-mass choice with a written justification and decide which pyHalo runs count as primary (N1); fix the
resampling margin (N2); decide how F4 handles high-n galaxies (N3); fix the report generator before committing v1
files (N4); align the class-wise ECE specification (N5). None of these touches a committed P3 result, and nothing
has been evaluated on a shifted test set.
