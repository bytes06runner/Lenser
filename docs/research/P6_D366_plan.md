# Small halos in complex galaxies • D-366 research handoff

**Research only, 20 December 2026.** Start from the documentation update after
`68bf0a3`. D-365 is closed. D-366 has no run, result, or approved detector.
The outline below is a proposal to specify and commit before calculation.
Keep the independent holdout sealed.

## What the next account should decide

When the observed light changes slightly, does the detector favor a wrong
spot because it propagated that noise, because it fitted a different galaxy
and lens, or because both fits miss the same feature? A cleaner-looking
image can still favor the wrong spot. Measure the change **along competing
halo patterns** as well as across the whole image.

- [Blind development search](../generated/P6_arc_scale.md) required an alarm
  in the right place. The subsequent [known-pattern check](../generated/P6_arc_oracle_grid.md)
  could supply information a real detector lacks. Keep those results separate.
- [Wider coverage](../generated/P6_arc_eligible.md) retained more simulated
  response but also raised control peaks. [Common-pattern removal](../generated/P6_arc_common_bound.md)
  failed even with a separate best strength per view. Do not retune it.
- [Grid uncertainty](../generated/P6_arc_grid_error.md) did not reliably
  distinguish smooth errors from halos. Check its repeat table before
  proposing another source correction. The [review](../audits/P6_arc_response_review.md)
  explains what the masking test establishes.
- [Earlier crossed scores](../decisions.md) at D-282, D-283 and D-340–342
  changed terms, fits or complete exposures. D-366 would cross the actual
  exterior data and the fitted operators on identical control pixels, then
  calculate the expected effect of another noise draw without generating it.

## What the literature changes

This is a targeted reading of methods and public source, not a systematic
novelty review. These papers are already indexed in the project bibliography
or research reference files. No paper claims or literature register changed.

| Evidence | Implication for Lenser |
|---|---|
| [Despali et al.](https://arxiv.org/abs/2111.08718) and [O’Riordan et al.](https://arxiv.org/abs/2211.15679) map strong spatial variation in sensitivity. | Record position and observing conditions. Retain the full search area and count misses outside favorable regions. A sharper grid cannot create physical information. |
| [O’Riordan & Vegetti](https://arxiv.org/abs/2310.10714) show how angular structure can mimic subhalos. [Ephremidze et al.](https://arxiv.org/abs/2502.18571) show how a source model can do the same in a cluster lens. | The same false alarm has competing explanations. Cross the fit and the counts first. Test lens shape and source light separately only if this points to the fit. A second noise draw is not a second observing band. |
| [Vernardos & Koopmans](https://arxiv.org/abs/2202.09378) study correlated priors and the loss of perturbations to a smooth fit. [Adam](https://arxiv.org/abs/2608.18224) studies information loss for a population of unresolved perturbers. | Assess how much halo contrast survives each proposed light model. A population sensitivity result cannot set the detection limit for a single object. |
| [Image segmentation](https://arxiv.org/abs/2009.06639) predicts spatial labels. [Tsang et al.](https://arxiv.org/abs/2401.16624) test a U-Net with COSMOS backgrounds and show sensitivity to halo concentration and resolution. [Hughes et al.](https://arxiv.org/abs/2403.04349) vary source morphology. | The strongest alternative model to benchmark is a direct position map with a no-halo outcome. Score separately by mass, concentration and image quality. Whole-image classification can exploit cues unrelated to the correct location. |

## Code inspected, read-only

The links pin the inspected versions. No upstream code was executed or copied.

| Implementation | What to borrow and what to avoid |
|---|---|
| [ML4SCI Lensiformer](https://github.com/ML4SCI/DeepLense/blob/f9297cfa3f841f1a4ead9a0320063050a854502f/Physics_Informed_Transformers_For_Dark-Matter_Morphology_Lucas_Jose/models/lensiformer.py#L76-L117) | It combines input and lens-corrected patch information before a class readout. Preserve the raw image alongside a reconstruction in a later ablation. Keep a spatial output for localization. |
| [ML4SCI physics-informed super-resolution](https://github.com/ML4SCI/DeepLense/blob/f9297cfa3f841f1a4ead9a0320063050a854502f/DeepLense_Physics_Informed_Super_Resolution_Anirudh_Shankar/DC/models.py#L90-L203) | Differentiable sampling and multiscale consistency are useful checks. A simple Sérsic source assumption can hide real complexity. Verify predictions at native detector resolution with the original blur. |
| [PyAutoLens imaging sensitivity](https://github.com/PyAutoLabs/autolens_workspace/blob/00353853210a83bae2f6d82a6f8e8db899cf11a7/scripts/imaging/features/advanced/subhalo/sensitivity/start_here.py#L799-L874) | Simulate perturbations at defined locations and refit with and without a perturber. Use this as a later sensitivity-map design. Knowing where to inject does not calibrate the maximum over a blind search. |
| [Herculens correlated field](https://github.com/Herculens/herculens/blob/1322147cb4bcf640b6a9c9ca643a2b9a9f4bc9dd/herculens/GenericModel/correlated_field.py#L19-L84) | A possible alternative prior for source light. Check its correlation scale on exterior data only. Its flexibility and spectral limitations warrant separate controls. No new dependency for D-366. |
| [lenstronomy truncated NFW](https://github.com/lenstronomy/lenstronomy/blob/b3ed0d3fdf0b6e441446d18dde3bc60bc2dd4441/lenstronomy/LensModel/Profiles/tnfw.py#L110-L139) | Lenser already evaluates finite deflections in [arc_scale](../../src/lenser/arc_scale.py). Match angular scale, normalization, truncation and mass definition when comparing simulations. The upstream snapshot does not identify the installed release. |

[DeepLense](https://github.com/ML4SCI/DeepLense) is an ML4SCI project.
Neither the [ML4SCI project listing](https://ml4sci.org/gsoc/projects/2026/project_DEEPLENSE.html)
nor the [CERN openlab catalogue](https://openlab.cern/our-projects/)
provided a matched small-halo localization benchmark in this search.
Keep the [classifier comparisons](../../README.md#image-classification-compared-with-ml4sci-deeplense)
separate. No superiority claim is supported.

## D-366 build sheet

**Scope.** Existing D-365 no-halo controls only. No training, new scenes,
position selection, injection access for analysis, model selection or score
changes. The archive stores summaries, not every operator. Reconstruct the
operators using the original development inputs. If assets are unavailable
report the missing hashes and stop. Never substitute a sealed set.

1. Read [D-365 inputs](../../scripts/s3_arc_grid_error.py) and validate the
   D-365 archive against its producing commit, seed, fingerprint and parent
   hashes using the [report pattern](../../scripts/s3_arc_grid_error_report.py).
   Filter for control scenes before worker dispatch. Pair by source identity,
   scene recipe, disk and distinct stream. Preserve image digests. Reject
   duplicate, missing or mismatched pairs. The shared [scene loader](../../scripts/s3_arc_fixed.py)
   reconstructs both simulation means internally. Only the control observation
   and its smooth mean belong in this analysis.
2. Use the [same exterior and eligible masks](../../scripts/s3_arc_eligible.py)
   and [joint operator](../../src/lenser/arc_block.py). Fit each stream
   separately, blanking all non-exterior values before normalization or fit.
   Verify equal ordered masks, optics, grid and control means. Never swap
   individual arrays across differently ordered coordinates. Freeze each
   full state including peak, weights, deflections, light, covariance and
   operator. Swapping counts later must not trigger a refit.
3. Before crossing, reproduce each diagonal D-365 uncorrected noiseless
   and observed error in its native covariance. Verify D-361 wide cubic
   template energies, scores and signed components. Then switch **only**
   the diagnostic metric to a common scale as described below. Abort on
   identity or numerical failure. Retain all sites including poor fits.
4. Commit the exact contrasts, checks and output schema in the decision
   log before running. Suggested new paths are `scripts/s3_arc_fit_noise.py`,
   `tests/test_arc_fit_noise.py` and `results/p6/s3_arc_fit_noise_v1.json`.
   Use the existing provenance and exclusive-write runner. Save per-site
   quantities with stream IDs and hashes. A separate committed report
   script should generate the tables after the archive is committed.

### Calculations to specify before the run

Let E be the exterior and H the hidden eligible pixels. A_s maps exterior
counts to H for frozen state s. Stream t supplies the counts y_t. Use the
same smooth simulation mean μ on both streams. Verify the actual
[noise generator](../../scripts/s3_sensitivity.py) and sky scale at the
parent revision. For its independent Gaussian shot and sky draws,
Σ = diag(|μ| + sky²). Use W = Σ_H^(-1/2) and normalize squared norms by
the number of held pixels for between-site reporting. These truth-based
weights are **diagnostic only**. The native detector keeps its own weights.

For fit and counts labels A and B, form signed vectors

    r_st = W (μ_H − A_s y_t,E)
    b_s  = W (μ_H − A_s μ_E)
    n_st = −W A_s (y_t,E − μ_E)
    r_st = b_s + n_st

Report the signed cross term 2 b_sᵀ n_st with the squared energies. The
mean-input residual b_s still depends on noisy fitted parameters. Calling
it a noise-free fit would be incorrect. Same-stream input helped determine
the fit. Swapping streams probes this dependence, without proving overfit.

Use the following effect coding, with A positive and B negative.

    m = (r_AA + r_AB + r_BA + r_BB) / 4
    f = (r_AA + r_AB − r_BA − r_BB) / 4
    c = (r_AA − r_AB + r_BA − r_BB) / 4
    i = (r_AA − r_AB − r_BA + r_BB) / 4

Check every vector equals m + sign(s) f + sign(t) c + sign(s) sign(t) i.
The mean squared norm over all cells equals the sum of the squared norms
of these coefficients. This identity is for the balanced table, not for
an individual cell. The interaction equals −W(A_A − A_B)(y_A,E − y_B,E)/4.

**Independent-draw check without rendering.** Conditional on a frozen
operator, the expected squared prediction error for new independent
exterior noise and a noiseless held target is exactly

    R_s = ‖b_s‖² + ‖W A_s Σ_E^(1/2)‖²_F .

The second term sums squared matrix entries. For a noisy independent
held target add the trace of W Σ_H Wᵀ. Compute this only for the stated
noise model. This conditional expectation does not apply to in-fit
counts. With ΔA = A_A − A_B, expected disagreement of the two frozen
fits on the *same* fresh input is

    J = ‖W ΔA μ_E‖² + ‖W ΔA Σ_E^(1/2)‖²_F .

Report each term alongside R_A and R_B. A large J may reflect sensitivity
to noise in the fitted state even when the mean prediction looks similar.
The fit includes both source and lens. No component here isolates either.
The table mean m shares fitted-state dependence and realized exterior
noise. Compare it to the average of b_A and b_B before interpreting
recurring structure. Even agreement cannot establish a systematic bias.

### Connect the diagnostic to a wrong peak

Use **every** noncentral trial versus the central trial of its existing
disk. Freeze each native wide cubic template bank in turn. For reference
state k use its native covariance C_k and residual template difference
d_kj = t_kj − t_k,center in held counts. Apply the fixed row
d_kjᵀ C_k⁻¹ W⁻¹ to each vector r_st and to each effect above. Use triangular
solves. This gives a common filter within each comparison. Repeat with the
other reference bank. Never choose a reference or rival after reading scores.

For native replay restore the held noise and the difference of the half
template energies. Verify both diagonal maps against D-361 after subtracting
the center score. For the attribution tables keep held noise out and list
the fixed cost separately. Report root mean square over offsets by disk and
both reference banks, including zero directions. The center is a reference,
not a true halo position in a control. Do not infer a detection rate.

### Verification and branch rule

- Unit checks should cover an identical operator, identical counts, zero
  noise, a known interaction, common pixel permutation, and rejection of
  mismatched order. Compare the trace formula with an exact symmetric toy
  noise ensemble. Blanking all non-exterior observations must leave the
  state unchanged. An independent reviewer should recompute the identities
  and spot-check a site from raw development inputs.
- Keep a site table and group by galaxy. Report conflicting directions
  explicitly. Do not count two streams or neighboring sites as independent
  galaxies. No significance claims on this reuse.
- At each site compare m, f, c and i by squared norm per held pixel.
  For each reference bank separately use root mean square of each
  projected effect over all noncentral offsets. Within each galaxy
  average the site metrics with equal site weights, separately for
  each effect and metric. Keep the site rankings visible. Use no
  pooled vote. Require a unique largest effect in every galaxy and
  all three metrics, with the same label throughout. Treat a gap no
  greater than 100 times double-precision machine epsilon times the
  larger of unity and the largest metric as a numerical tie. This is
  a numerical routing convention, not a statistical test.
- Only unanimous m dominance triggers a shared-pattern investigation.
  Only unanimous i dominance counts as interaction dominance. Any tie
  or disagreement between metrics or galaxies routes to mixed evidence.
  This conservative rule chooses a diagnostic, never a detector.

| Observation | Proposed next diagnostic, one change at a time |
|---|---|
| Count propagation dominates | Predict the noise in trial contrasts from the frozen transfer and compare to independent repeat scatter. Check native covariance before proposing any reweighting. |
| Fit changes or the shared mean dominate | Hold weights and geometry fixed while refitting source light on E. Then vary geometry with the same source prior and re-solve light. Replay both endpoints and interaction. Test a correlated prior only if the source arm is implicated. |
| Interaction dominates or evidence is mixed | Freeze the existing detector. Check weight, normalization and fit-bound changes on the disagreeing sites before adding flexibility. Do not select a correction per site. |

**Later model comparison.** If warranted, compare a direct spatial
segmentation baseline against a raw-image plus exterior-prediction
variant and a matched scrambled-prediction control. Use location labels
only for training. A full image or a control receives a single whole-search
decision, including the possibility of no halo. Keep a separate development
calibration pool and an untouched development evaluation pool disjoint by
source galaxy. Lock each method's full-search cutoff at the same false-alarm
budget before evaluation. Report localization within the existing angular
tolerance, missed detections, wrong locations and no-halo alarms. Compare
paired galaxies with uncertainty, stratify by mass and observing conditions,
and retain all attempted searches. Earlier [change-map supervision](P6_spatial_comparison.md)
changed a classifier, so it cannot substitute for this localization baseline.
Any correction to the existing score must still pass the
[D-361 paired screen](../generated/P6_arc_eligible.md) before independent
development evaluation. No large run, holdout opening or promotion is
authorized by this note.
