# P2 re-check: fixes after the P2 audit

- Date: 2026-11-15 16:13 IST
- Reviewer: independent reviewer sub-agent (given only the repo path, `docs/audits/P2_audit.md` and decision D-026)
- Checked commit: `03b63544f8a34d3cc0718d49b58efecc6412daea` (HEAD of `main`, working tree clean before this file was written)
- Scope: only the items D-026 lists as fixed, plus `make test` and the evidence-page staleness check.
  All scratch outputs were written to a temporary directory outside the repo. No file in the repo was changed
  except this one. Nothing was downloaded.

## What I ran

| Check | Result |
|---|---|
| `notebooks/P2_lenstronomy_tour.ipynb` executed headless with `nbclient`, twice, into temporary copies | 0 errors, 11 figures each run; all printed (stdout) outputs of run 1 = run 2 = the committed outputs (cells 2, 14, 18, 20) |
| Same notebook executed twice more with an extra first cell setting numpy's **global** seed to 1 and to 999, and a last cell printing SHA-256 of `img6`, `img7`, `img9`, `img11`, `noise` | All five array hashes identical across the two global seeds: the notebook no longer depends on numpy's global random state |
| Search of the notebook source for `np.random.` (other than `default_rng`), `add_poisson`, `add_background`, `image_util` | Only `np.random.default_rng(SEED)` and a comment naming the lenstronomy helpers. The noise formulas in `simulate` equal installed lenstronomy 1.14.3 `add_poisson` (σ = √(|image|/t)) and `add_background` (σ_bkg) but draw from the passed Generator; `simulate` refuses noise without `rng` |
| One-way ANOVA and Kruskal-Wallis on per-image mean pixel values of the timing run (`data/generated/timing_v1`, all 12 file SHA-256s first verified equal to `results/p2/generate_timing_v1.json`) | No class difference: train p = 0.26 (ANOVA) / 0.38 (KW), val p = 0.69 / 0.43, pooled p = 0.21 / 0.24. Class order in E6 is cdm > axion > no_sub (train) and cdm > no_sub > axion (val). Reviewer check only, not a committed result |
| 20 adversarial cases against `check_registry` / `check_config_against_registry` (scratch script importing `scripts/p2_generate.py`) | 16 behave as intended; 4 pass that arguably should not (see D1-D3 below). No case lets a train or val `(base_seed, split_id)` be reused by any other entry |
| `p2_source_check.py`, `p2_generate.py`, `p2_inventory.py` (`python -I`) each pointed at an existing temporary results file | All three exit 1 with "results files are never overwritten" before any network access, generation or archive reading; the temporary file was unchanged |
| Golden tripwire `test_golden_values_tripwire`: baseline, then 8 single-setting perturbations | Baseline relative error 0. Perturbations change the checked values by 9.2e-5 (PSF FWHM 0.087 → 0.088) up to 0.95 (Einstein-radius convention), all far above the 1e-5 tolerance, except `double_poisson` (0: noise is switched off in this test, as its docstring says) |
| `make test` | 190 passed, 1 skipped (network test, skipped by design) |
| `.venv/bin/python scripts/p2_report.py --check` | up to date |

## Results

| Item | Result | Note |
|---|---|---|
| 1a. FAIL row 40 / F3: notebook fully seeded | PASS | Re-execution reproduces every printed value, and the arrays do not change when numpy's global seed changes. Cell 1's sentence "every random draw below comes from this one seed" is now true. |
| 1b. FAIL row 27 / F4: H5 wording (findings §9) | PASS | Now "not supported by the evidence so far"; both supporting statements hold: no significant class difference (my test above) and the order of axion vs no_sub flips between train and val in E6. The significance statement rests on reviewer checks, not on a committed script, but it gives no number and only weakens a hypothesis. |
| 1c. FAIL row 30 / F5: timing sentence (findings §5) | PASS | Stale "tens of milliseconds" removed; the sentence now points to E6 and states no number. |
| 2. F2: split registry guard | PASS (with low defects) | The core rule holds in every case I tried: a test split cannot reuse a train, val or sanity `(base_seed, split_id)`, with or without `pairs_with`; a `pairs_with` entry whose own role is train or val is refused; a pairing must point at the single test anchor; unregistered configs, or a registered key under another dataset name, are refused; string/float spellings of the same seed are grouped together. Gaps are listed as D1-D4. |
| 3. F10: no overwrite of results files | PASS | All three scripts refuse an existing output path before doing any work. No unit test covers the refusal (D5). The Makefile targets still name the committed paths, so `make p2-source-check` etc. now always refuse; a re-run needs a new dated config and path, which is the intended behaviour. |
| 4a. F11: golden tripwire | PASS | Tests what it claims for the noiseless path: lens model, cosmology, PSF, exposure-time draw, subhalo and vortex draws (all moved the checked values well past 1e-5). It does not cover the noise draws (noise is off), so a change in numpy's `Generator.normal` / `poisson` streams would not trip it; D-026 says "noiseless", the test docstring's "Fails if a package update changes the images" is slightly broader than that (D6). Like every sim test it is skipped in CI, which installs only `[dev]` (D-020). |
| 4b. F13: defaults test | PASS | The new test plus the existing one together cover every `SimSettings` field except `noise` and the four `source_knot*` fields, which are not DeepLenseSim constants. The expected values match the code; their match with DeepLenseSim rests on the P2 audit's line-by-line reading (row 34). I could not re-read the upstream code without a download. |
| 5a. F6: double-Poisson wording | PASS | "by how much was not measured" replaces "Small". |
| 5b. F7: Kaggle data card | PASS (one low note) | Every listed difference is in E7: 10,000 / 2,500 images per class, float64, shape (1, 150, 150), [0, 1] per image, 0 files needing pickle (so no axion-mass entry). The class mapping is now labelled inferred. The parenthetical "the founding paper's classes (none, spherical subhalos, vortices)" is not supported by any committed record: the `alexander2019` abstract in `results/p1/lit_search_v2.json` mentions vortex substructure but not spherical subhalos (D7). |
| 5c. F14: H1 softened | PASS | "some upstream results tables", "at most a weak hint". |
| 5d. F14: ring size "expected, not measured" (explainer, findings H2) | PASS | Both say expected from the physics, not measured. |
| 5e. F14: primer §3.3 vortex paragraph | PASS | Separates the physical picture (density drop) from DeepLenseSim's positive point-mass stand-in. |
| 5f. C007 (all documented Drive links 404 on 2026-11-15) | PASS | `results/p2/source_check.json` `links`: 7 entries, 6 DeepLenseSim Model I-III README links and 1 ML4SCI folder, all status 404; `checked_utc` 2026-11-15T09:53:53Z. "Every" is bounded by the 7 links the config lists; the P2 audit (row 1) found no other. |
| 5g. C008 (`simple_sim_2` model + model; no HST branch; Model III requests HST) | PASS | E2 pattern rows at `lens.py:313` and `Model_III/sim_cdm.py:15`; the "no HST branch" half rests on the audit's manual reading (the pattern is presence-only, F9), which C008 cites. |
| 5h. C009 (no seed; fixed subhalo count; slope −0.9 vs −1.9; Model IV split by loop index over one hand-picked list) | PASS | E2 rows and audit rows 17, 18, 22, 23. "No seed in the simulation code" covers the scripts only through the audit's manual reading (the pattern scans `lens.py` only), which C009 cites. |
| 5i. C010 (ML4SCI/DeepLense no detectable licence, GitHub API) | PASS | `licenses["ML4SCI/DeepLense"].spdx_id` is null; audit row 5 agrees. Evidence cell reads "`results/p2/source_check.json` E3" (the E3 page path is implied). |
| 5j. Rule 1: hand-typed numbers in the new wording | PASS | New text quotes only code constants (−0.9, −1.9) and HTTP status 404, both in `results/p2/source_check.json`; no other numbers were added. |
| 5k. F12: "HANDOFF updated" (D-026) | FAIL | `docs/HANDOFF.md` was last changed in `6fe8127`; at HEAD it still says the simulator is "planned", "P2: no audit yet (phase not finished)" and "Last commit: 7aa9bdd". D-026's statement is not true at this commit. (`docs/claims.md` C007-C010 were added as stated.) |
| 6. `make test`, `p2_report.py --check` | PASS | 190 passed, 1 skipped; evidence page up to date. |

Counts: **PASS 18, FAIL 1, UNCLEAR 0** (19 rows).

## New defects

| ID | Severity | Problem | Suggested fix |
|---|---|---|---|
| D1 | low-medium | Roles are self-declared and never tied to use. A training split registered as `role: test` (e.g. `{dataset: p3, split: train, role: test}`) can be the anchor of a pairing, and `check_config_against_registry` never looks at the matched entry's role. The guard trusts the label. | Require `role == split` when the split name is `train`, `val` or `test`, and have the P3 training loader refuse data whose registry role is not `train`/`val`. |
| D2 | low-medium | "Append-only" is a comment, not a check. Editing a train entry's role, or deleting it, frees its key for a test split, and the tests would still pass. | A test that compares `configs/split_registry.yaml` with its earliest committed version (`git show`) and fails if any earlier entry changed or disappeared; or make the `prereg-v1` seal cover the registry. |
| D3 | low | `pairs_with` is validated only when keys collide. An entry with a unique key may declare `pairs_with` a train split (or anything) and passes; such a "paired" set is not actually paired. No leakage results (distinct keys give distinct `SeedSequence` streams), but the declaration is misleading. Also `(dataset, split)` is not unique in the registry: the same name may be registered twice with different keys and roles. | Validate every `pairs_with` (target exists, is the test anchor with the same key); refuse duplicate `(dataset, split)`. |
| D4 | low | Seeds are compared after `int()`, so a config with `base_seed: 1.7` matches a registry entry `1` and generates with seed 1. `generate()` itself does not call the registry check (only `main()` does), so any other caller (a future Kaggle job, a notebook) bypasses it. `REGISTRY` is a path relative to the working directory. | Reject non-integer seeds in the config; call the check inside `generate()` or in the Kaggle job; resolve the registry path from the repo root. |
| D5 | low | No test covers the no-overwrite refusal in the three scripts (F10). | One test per script calling `main()` with an existing temp path. |
| D6 | low | Golden tripwire docstring says it fails "if a package update changes the images", but noise draws are not covered. | Say "noiseless images", or add one noisy golden value per class. |
| D7 | low | Data card: "the founding paper's classes (none, spherical subhalos, vortices)" has no committed supporting record. | Quote the paper (via the P1 verified-quote process) or drop the parenthetical. |
| D8 | low (process) | The new code (registry guard, overwrite guards, golden test) is explained in D-026 only; no `docs/learning/` note mentions the registry or the golden test, while CLAUDE.md asks for both. The P2 audit's row 37 caveat (`n_sub_poisson` breaks pairing of subhalo positions) is still not in the walkthrough; D-026 does not claim it. | One paragraph in `docs/learning/P2_simulator_walkthrough.md`. |

## Verdict

The three FAIL rows of the P2 audit are fixed. The notebook is now genuinely seeded: two fresh executions reproduce every committed printed value, and the images do not change when numpy's global random state does. H5 and the timing sentence now say only what the evidence supports. The split registry blocks the leakage path the audit described: no test or shift set can reuse a train or val `(base_seed, split_id)`. Its remaining gaps (D1-D4) all need either a mislabelled or edited registry, or a call that skips `main()`. They should be closed before any test or shift-rung config is registered (P4), not before P2 approval. The overwrite guards, golden tripwire and wider defaults test do what D-026 says, and C007-C010 are supported by the cited evidence. One D-026 statement is false: `docs/HANDOFF.md` was not updated (row 5k); this is fixed by the end-of-session handoff. The suite passes (190 passed, 1 skipped) and the evidence page is up to date. The open owner decisions from the P2 audit (F1 gate reading, F15 / D-019) are unchanged and outside this re-check.
