# Small halo localization • research handoff for D-375

**Pre-run plan after bc8e899.** Phase 6, Stage 3, exploratory development.
At specification D-374 was complete and D-375 had no outcome. Keep the
localization holdout sealed. No training or new images are needed for the
next check. The later branches below are proposals, not registered tests.

## Decision for the next account

**Find out whether the correct location can win on the full wide map
even when the simulation tells us the exact reconstruction error.** If
the answer depends on the galaxy, keep the disagreement. Do not keep
adjusting the strength of the same correction.

Read the [handoff](../HANDOFF.md), [D-374 bounds](../generated/P6_arc_signed_bound.md)
and [audit](../audits/P6_arc_signed_bound_review.md) first. Distinguish
these questions throughout.

| Question | Best evidence we have | What remains open |
|---|---|---|
| Can the model label the whole image? | [Matched internal comparisons and external references](../../README.md#image-classification-compared-with-ml4sci-deeplense) show a training recipe gain. | The ResNet still trails its external reference. The transformer exceeds a selected median. Different test sets preclude a head-to-head claim. |
| Can it raise an alarm **and** locate a small halo? | [Guarded full search](../generated/P6_arc_scale.md), small fine row. [Audit](../audits/P6_arc_scale_review.md). | Most small injections were missed. A location inside tolerance below the cutoff earns no hit. |
| Can a known patch be ranked correctly? | [Wide cubic](../generated/P6_arc_eligible.md) and [interference replay](../generated/P6_arc_interference.md). | Several winners fall within tolerance even though the nearest trial never wins. A patch check starts with a selected region and has no global alarm. |
| Does reconstruction remove useful information? | [Physical response](../generated/P6_arc_oracle_grid.md) and [separation budget](../generated/P6_arc_projection_gap.md). | In the earlier support, the ideal isolated signal could identify the nearest point. Omitting pixels and fitting away evidence cost more than weighting in important comparisons. Test the wider support separately. |
| Can the error be predicted? | [Supplied inputs](../generated/P6_arc_supply.md), [weight swaps](../generated/P6_arc_filter_cross.md), [uncertainty blocks](../generated/P6_arc_covariance.md), [repeat risk](../generated/P6_arc_directional_risk.md). | Changing weights matters. Neither light nor lens uncertainty consistently explains the reversals. Ranking error sizes is easier than predicting the signed error. |
| Can we safely remove it? | [Repeated mismatch](../generated/P6_arc_bias_transfer.md), [signal loss](../generated/P6_arc_interference.md) and [strength limits](../generated/P6_arc_signed_bound.md). | Error directions recur, yet different rivals impose incompatible requirements, even allowing sign reversal. This excludes a single fixed direction on these maps. It says nothing definitive about the lens equation. |

The nearby comparisons reuse sites and noise streams from the same
galaxies. D-307 used earlier peaks to select sites. They are valuable
for finding counterexamples. They cannot estimate population success.

## What the closest external work actually tests

This targeted survey combines primary papers and upstream implementation
review. It is not a systematic novelty review. The cited papers have
existing entries in the [main bibliography](../../paper/refs.bib) or
the research bibliographies here. Links identify the scope of each
comparison.

| Reference | Transferable lesson and limit |
|---|---|
| [ML4SCI DeepLense](https://deeplense.org/research), [project listing](https://ml4sci.org/gsoc/projects/2026/project_DEEPLENSE.html), [open benchmark proposal](https://github.com/ML4SCI/DeepLense/pull/267) | Closest new comparison. The proposed super-resolution benchmark uses a fixed lens and point mass. Its [simulator](https://github.com/Kaushalt2004/DeepLense/blob/2626f3e1edc24ad2c44769f27a88a8788fe7ef3d/DeepLense_Subhalo_Recovery_Benchmark/subhalo_benchmark/simulate.py), [statistics](https://github.com/Kaushalt2004/DeepLense/blob/2626f3e1edc24ad2c44769f27a88a8788fe7ef3d/DeepLense_Subhalo_Recovery_Benchmark/subhalo_benchmark/detection.py) and [evaluation](https://github.com/Kaushalt2004/DeepLense/blob/2626f3e1edc24ad2c44769f27a88a8788fe7ef3d/DeepLense_Subhalo_Recovery_Benchmark/subhalo_benchmark/sensitivity.py) separate calibration and test negatives. A global residual statistic tests presence. The matched filter knows the cell. Neither requires a winning blind location. Borrow per-method calibration and maps of false alarms. The proposal was unmerged at review. No comparable score found in the [CERN openlab catalogue](https://openlab.cern/our-projects/). |
| [Ostdiek et al.](https://arxiv.org/abs/2009.06639), [Tsang et al.](https://arxiv.org/abs/2401.16624), [Hughes et al.](https://arxiv.org/abs/2403.04349) | Segmentation provides a spatial baseline. Sensitivity can depend strongly on concentration, resolution and source structure. A system-level true positive rate on another mass range does not score a blind location. Compare raw-image position maps on identical scenes. |
| [Campbell et al.](https://arxiv.org/abs/2607.02663) and [Coogan et al.](https://arxiv.org/abs/2010.07032) | Polar inputs improved CNN inference in the former simulations. Targeted inference in the latter offers a route to position uncertainty. Test a polar view as a controlled addition only. Condition on an image-estimated center and perturb it in an ablation. Do not give the true lens center to the model. |
| [Despali et al.](https://arxiv.org/abs/2111.08718), [O’Riordan et al.](https://arxiv.org/abs/2211.15679), [Minor et al.](https://arxiv.org/abs/1612.05250) | Sensitivity varies across the arc. Compare projected deflection or enclosed mass on a declared physical scale as well as parent mass. Record profile, truncation, concentration and redshift. A sensitivity map conditional on position cannot replace whole-image recovery. |
| [Nightingale et al.](https://arxiv.org/abs/2209.10566), [He et al.](https://arxiv.org/abs/2202.10191), [O’Riordan and Vegetti](https://arxiv.org/abs/2310.10714) | Lens angular structure and mass decomposition can alter a candidate. Challenge a candidate with a physically allowed alternative smooth model and a separate negative control. Do not infer the simulator needs a new mass term until a matched injection test implicates geometry. |
| [Suyu et al.](https://arxiv.org/abs/astro-ph/0601493), [Nightingale and Dye](https://arxiv.org/abs/1412.7436), [Vernardos and Koopmans](https://arxiv.org/abs/2202.09378), [Ephremidze et al.](https://arxiv.org/abs/2502.18571) | Source discretization, regularization and lens flexibility interact. Test an alternative source correlation model with predictive normalization and an exterior validation region. A lower residual alone can indicate that the halo was fitted away. |
| [Minor](https://arxiv.org/abs/2408.11090) and [Powell et al.](https://arxiv.org/abs/2510.07382) | Verify pixel integration and multiple arcs at native resolution. A thin radio arc observed with very long baseline interferometry carries different spatial information. Its projected mass measurement cannot serve as Lenser's optical simulation target. |
| [Erler et al.](https://arxiv.org/abs/1809.06446), [Alsing and Wandelt](https://arxiv.org/abs/1903.01473), [Adam](https://arxiv.org/abs/2608.18224), [Gross and Vitells](https://arxiv.org/abs/1005.1891) | Separate response preservation from nuisance suppression, quantify conditional information and account for searching many positions. Local Fisher calculations and unresolved population results give no individual detection guarantee. Use empirical whole-search null distributions. |

## D-375 build sheet

Commit the decision and test conventions before calculating. A proposed
report script is `scripts/s3_arc_wide_rerank.py`, with
`tests/test_arc_wide_rerank.py` and `docs/generated/P6_arc_wide_rerank.md`.
Check names first. Follow [D-374](../../scripts/s3_arc_signed_bound.py)
for an archive-only report. Code and tests precede the generated table.
Do not edit used configs or prior results.

1. Reuse the validated join in `s3_arc_signed_bound.read()` and the
   [D-373 replay](../../scripts/s3_arc_interference.py). Its compact
   return omits distances and sets the nearest index to None outside
   the nearby subset. Attach the validated D-373 row by galaxy, site
   and stream, checking both digests, grid hash, ordered lengths, nearest
   index, distances and the recorded tolerance. Reject duplicate, missing,
   mixed-bank or nonfinite records. Use every control and both streams.
   No simulation, training, threshold or sealed data access.
2. Read the D-361 [wide cubic maps](../../scripts/s3_arc_eligible.py).
   For trial j let B, S and N denote the stored signed smooth mismatch,
   direct injection and direct noise projections in that order. E is
   template energy. For each exposure use its own fitted operator.
   Require S to vanish on controls and E to be nonnegative. Form

   ```text
   score_j(b,n) = S_j - E_j/2 + b B_j + n N_j
   (b,n) = (1,1), (0,1), (1,0), (0,0)
   ```

   Replay the stored scores within the parent numerical tolerance and
   reproduce the original D-373 ranking and distances before attribution.
   Report discrepancies or ambiguous ties before drawing conclusions.
   Removing direct noise leaves the fitted geometry, light and weights
   dependent on the original noise. The no-error control retains cost.
   No arm is a deployable score.
3. Re-rank the **entire** trial list, including the center, for each
   arm. Compare with [D-326](../../scripts/s3_arc_rerank.py) on its older
   bank and [D-356](../../scripts/s3_arc_margin.py) on the smaller support
   as precedents only. Use D-373 numerical ties. Keep tied winners and
   report ambiguous distances separately, with no unique win credited.
   Use a distinct exact arithmetic check for the original D-374 bounds.
4. Output every control peak and winner, any increase versus observed,
   every injected winner and distance, nearest rank, nearest win, within
   tolerance, winner shared with the control and strongest rival identity.
   Primary localization summary uses only the inherited nearby subset.
   Group by galaxy and stream. Include off-region failures separately.
   A control has no injected position. Any companion-relative distance
   is a diagnostic only. No location success or false-alarm rate on controls.
5. For nearest j, use the margin against the best other trial. Also
   calculate best inside tolerance minus best outside, reporting N/A
   if either set is empty. For each margin M, report

   ```text
   interaction = M(1,1) - M(1,0) - M(0,1) + M(0,0)
   ```

   For a **fixed** nearest and rival this must vanish up to rounding.
   Recompute for the observed rival and both D-374 limiting rivals.
   With re-ranking it can change purely because the winner switches.
   Do not call this evidence of a nonlinear physical interaction.
6. Test cost sign, a control with only cost, switched rival, exact and
   near ties, all-inside and all-outside positions, zero energy, reordered
   streams and broken score closure. Ask a separate reviewer to recompute
   winners from the original terms and D-373 distances without importing
   the new code. Generate the table with a committed script, document
   adverse rows, audit, update learning notes, decisions, handoff and log,
   and push only to the owner repository.

## Route by the result

Choose a branch from the **full table**, never a different detector by
galaxy or an after-the-fact subset. These are proposed checks. Assign
decision IDs only when the next account commits their protocols.

| D-375 outcome | First follow-up | Reason to stop or change course |
|---|---|---|
| Nearest still loses with neither error on any nearby case | Check amplitude versus shape on every pair, then physical template fidelity | More noise suppression alone cannot guarantee recovery on these fixed maps. If the isolated signal is ambiguous, quantify what positions can actually be distinguished. |
| Every nearest wins in isolation, adding only smooth mismatch breaks wins | Check source and lens modeling on the wide support, including a separate exterior prediction test | Do not repeat subtraction of the opposite fit's error. A correction must preserve signal after full refitting. |
| Every nearest wins in isolation, direct noise breaks wins | Estimate joint rank stability over all rivals | A sharper grid adds competitors. If even the correct model is noise limited, characterize sensitivity before spending on another network. |
| Both terms matter or only their combination fails | Report both fixed and changing rivals, then joint rank stability and model checks | A switch in the leading competitor can explain apparent interaction. Retain conflicts by galaxy and exposure. |

### A. Is the halo template too strong, too weak or pointed the wrong way?

The alternative here scales the **halo template**, unlike D-374 which
scaled a nuisance vector. On a fixed whitened map let q be the linear
term (selected B, S, N contributions), E the template's squared norm
and a a nonnegative multiplier. Completing the square gives

```text
L_j(a) = a q_j - a² E_j/2
a*_j = max(q_j,0)/E_j
max L_j = max(q_j,0)²/(2 E_j)               for E_j > 0
```

A zero template implies zero linear response. Flag any inconsistency.
Give a valid zero template score zero and keep ties with the null.
Check weak template limits, especially unphysically large multipliers.
For a **common positive** amplitude, nearest j beats k iff
`a (E_j - E_k) < 2 (q_j - q_k)`. Intersect all strict bounds as in
D-374. Zero produces only ties. Report common-amplitude feasibility
separately from profiling each location. Profile every control under
the same rule. Use direct-only and observed maps separately. No chosen
amplitude, changed threshold or interpretation as a physical mass.

For simulated response d and trial w in the **same** whitened space,
S = dᵀw and E = wᵀw. The isolated score is
`(||d||² - ||d-w||²)/2`. Check `S² ≤ wide × E` with D-361's
stored injected power `wide`. For nonzero norms report cosine and
norm ratio separately. A low cosine after profiling points to a
direction mismatch or genuine positional ambiguity. A near tie can
be physically unresolvable. [D-236](P6_direction.md) considered older
signal bounds and [D-267](../audits/P6_arc_scale_review.md) had a
scale-invariant guarded statistic. Neither substitutes for checking
the new wide score, whose quadratic cost changes under rescaling.

### B. Which physical changes are worth trying?

For a single lens plane, write the source position as
`β(θ) = θ − α_main(θ)`. The finite halo change in expected counts is

```text
d_j = P [ f(β − α_h,j) − f(β) ]
d_j ≈ −P [ ∇f(β) · α_h,j ]                  for small displacements
```

P includes the same pixel integration, blur, sampling and exposure
as the simulator, in its actual order. High brightness alone does
not guarantee a measurable gradient along the deflection. Check the
sign, axis order, angular units, source origin, finite differences,
edge padding and integration convergence before changing the model.
Use finite deflections near steep gradients. Use a uniform-source
null and a linear brightness ramp as analytical unit fixtures only.

Repeat [D-357](../../scripts/s3_arc_oracle_grid.py) on the wide support
only if justified. Hold support, residual operator and covariance
fixed. Cross reconstructed versus supplied source, inferred versus
supplied rays and scan versus injected profile. Keep true coordinates
outside the grid ranking. Verify closure at the separately supplied
center. Compare the full physical bank, the original bank and each
factor on identical contrasts. If broadening the profile family is
justified, use a physically specified mass, concentration and truncation
prior and recalibrate the search over all proposals. Do not translate
a point mass into a truncated halo by equating their nominal masses.

If reconstruction is implicated, test **one** image-only change at
a time. First check whether a source correlation prior chosen using
disjoint exterior pixels predicts withheld arc light while retaining
the halo response. Compare to the original prior and a negative
control that scrambles the correspondence between arcs. Model multiple
images through shared source coordinates, with blur guards around
each withheld area. Opposite angular sectors need not show the same
source light. Verify identical predictions when withheld values are
blanked. Then check a bounded smooth-lens alternative if geometry
is implicated. Refit under controls and injections separately.

For a Gaussian exterior-conditioned linear model with mean prediction
m_j and covariance C_j, compare the same held data y via

```text
log p(y|j,exterior) = −[(y−m_j)ᵀ C_j⁻¹ (y−m_j) + log det C_j]/2 + constant
```

Use stable solves and the normalization whenever covariance changes.
With a common covariance and a pure shift this reduces to the score
above. Do not sum overlapping held regions as independent evidence.
A candidate that changes exterior light must propagate that change
through the predictor. [D-321](../generated/P6_arc_evidence.md) already
tested a conditional mixture. Only advance a distinct physical change
with matched controls and direct and refitted transfer checks.

### C. Can the correct trial survive the entire competition?

The confidence quoted by a fit and variability of a fresh exposure
at fixed fit are different. Extend the [D-371 calculation](../../scripts/s3_arc_directional_risk.py)
to the joint **injected** trial bank if needed. The D-371 controls
and scalar variances alone cannot supply this covariance. Reconstruct
and verify the full development operator and exposure digests first.

Let R map detector counts to held minus predicted counts, C be the
frozen predictive covariance, T the matrix of residualized template
columns, and D the actual draw covariance in detector coordinates.
In the current independent Gaussian simulator use the appropriate
scene mean in the shot term, plus sky variance. Preserve the full
common exterior contribution and any known covariance. For a fresh
draw through this fixed linear operator,

```text
W = Rᵀ C⁻¹ T
V = Wᵀ D W
m = H (Wᵀ μ − diag(Tᵀ C⁻¹ T)/2)
K = H V Hᵀ
```

H subtracts each rival from the nearest trial. For continuous
nondegenerate Gaussian margins the expected rank is
`1 + Σ_k Φ(−m_k / sqrt(K_kk))`. A certain tie excludes a strict win.
Handle deterministic margins separately. The probability of winning
is a **joint** orthant probability. Never multiply marginal chances.
Use common seeded draws through the factorization, report Monte Carlo
error and verify symmetry, positive semidefiniteness, simulated
diagonals and pairwise probabilities. Retain singular directions.
For tolerance wins, re-rank each draw and use the winning position.
Only compare noise-only variances with a matching anchor and geometry.
A full noisy refit can change W, bias and mask selection. It is a
separate test before any practical claim.

## Beyond the diagnostics

**Alternative worth benchmarking.** A direct spatial network can
bypass errors introduced by reconstructing the source. Start with
a raw-image U-Net-like map and an explicit no-halo outcome. Compare
with raw plus an exterior-prediction channel and an otherwise identical
scrambled-channel control. Keep source IDs, training budget, sampling
priors and evaluator matched. If appropriate then add a polar branch
with periodic angle, correct area weights and inverse mapping to native
coordinates. Do not apply an untested super-resolution model upstream.
The [prior spatial study](P6_spatial_comparison.md) used a different
endpoint. [D-271](../decisions.md) already tried tolerance-aware
decisions on a coarse classifier. Avoid repeating that experiment
without changing the information supplied to the detector.

**Fair comparison.** Include the existing guarded full search and
a position-blind geometric reference. Count a success only when a
whole-image alarm passes its own fixed threshold and its location
lies within the existing tolerance. Score null images too. Keep
the model-selection data separate from calibration and evaluation
by source galaxy, including augmentations. Audit historical reuse.
The [D-267 code](../../scripts/s3_arc_scale_report.py) calibrates
each complete search, including all masses, refinements and spatial
positions. A per-position false-positive rate cannot replace that
control. Include abstentions, failed fits, wrong positions, silent
misses, negative alarms and quiet hits. Never filter to favorable arcs
after seeing the answers. Predefine sensitivity strata by simulated
mass convention, concentration, angular resolution, noise and source
morphology. Report denominators and uncertainty within strata.

**Promotion.** Any modification of the current local score must
satisfy the [paired screen](../generated/P6_arc_eligible.md) against
the declared reference. Every control peak stays level or lower,
every nearby winner moves strictly closer and signed direct and
paired response at the nearest trial are preserved. For a fundamentally
different score scale, raw maxima and transfer units are incomparable.
Specify an equivalent matched-alarm comparison and a separate safety
audit before testing. Never relax the existing screen retrospectively.

Before requesting GPU training, check whether enough untouched
development galaxies exist. Lock a minimum worthwhile gain and plan
power using paired discordances, including threshold uncertainty.
Estimate GPU cost and preserve the existing compute rules. For blind
evaluation freeze the method and comparator first. Resample whole
galaxies jointly across methods and calibration separately, recomputing
cutoffs as in D-267. Require a positive lower paired improvement in
located small injections and the existing negative-alarm guard. Report
uncertainty on false alarms as well as the pass decision. Require an
independent repeat before a breakthrough claim. No inspection of the
sealed ladder to estimate power, choose data or finish development.

## Completion and publication

The registered stress-test story has audited results. Background,
methods and limitations can be outlined now. A localization success
paper still needs an image-only candidate, independent blind comparison,
replication and audit. If the new method fails, keep the negative
evidence and decide separately whether to finish with the registered
reliability study. Formal Phase 7 requires review and approval. There
is no evidence-based countdown to a discovery.

Keep the ResNet schedule ablation on the existing
separate track. The next implementation starts from the documentation
commit containing this note.

## Post-run handoff

[Results](../generated/P6_arc_wide_rerank.md) · [Audit](../audits/P6_arc_wide_rerank_review.md)

The pre-run route selects **A**. D-376 should first reproduce the
D-375 baseline. On every wide cubic map compare the inherited fixed
template, common positive amplitude feasibility and separate amplitude
profiling as defined above. Use exact stored-value bounds on the
linear term and energy, independent of numerical display rounding.
Distinguish beating other locations from beating the zero-amplitude
null. Check the observed and isolated rankings, all controls, and
cosine and norm ratio where the injected power is defined. A profiled
maximum includes the original amplitude, so its raw peak cannot fall.
Do not call this an improved detector or reuse its old alarm threshold.

Inspect all sites, including the persistent competitor in the last
nearby site. Test whether it wins because it aligns more closely with
the injected change or because of its energy penalty. If shape remains
limiting, follow B. If physical alignment is sufficient but the observed
ranking remains unstable, follow C. Keep this next step archive-only
and specify its decision rules before running.
