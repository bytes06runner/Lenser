# D-404 research handoff · Why does a false peak move?

**Planning only.** Phase 6, Stage 3. D-403 is the last completed experiment
([f213640](https://github.com/bytes06runner/Lenser/commit/f213640583eff33e96d5d1328242ba8673e0934d)).
There is no D-404 run, approved change or new detector. Keep the localization
holdout sealed. Continue from the latest main, including this plan.

## Start here

Read the [handoff](../HANDOFF.md), [D-403 report](../generated/P6_arc_shared_residual.md)
and [audit](../audits/P6_arc_shared_residual_review.md), especially the
common smooth target and signal safeguards. Under a fixed scoring rule
the two predictions chose the same false location on each positive control
after direct held noise was removed. Switching rules often moved it. The
nearest injected trial still failed to win. These are previously selected
simulations. No independent localization performance follows from them.

**Question.** If the leftover light is identical, is the peak moving because
the expected halo distortion changes, because the detector gives different
weight to correlated pixel errors, or because the two interact?

A halo bends background light. For a weak perturbation with deflection
δα at image position θ, the first-order brightness change before optics
is approximately −∇S(β(θ)) · δα(θ), where S is source brightness and β
maps image to source. Strong gradients help only along the deflection.
Blur, pixel integration and fitting the galaxy can erase the difference.
Use the existing finite deflection templates for scoring. This approximation
explains sensitivity and does not replace the renderer.

## What to borrow and where comparisons break

- [DeepLense Lensiformer](https://github.com/ML4SCI/DeepLense/blob/f9297cfa3f841f1a4ead9a0320063050a854502f/Physics_Informed_Transformers_For_Dark-Matter_Morphology_Lucas_Jose/models/lensiformer.py#L79-L106)
  combines patch information and produces a flattened prediction. That
  readout alone does not benchmark recovery of a small halo position.
  Retain a raw-image branch if a learned spatial baseline is needed.
- [DeepLense proposal 267](https://github.com/ML4SCI/DeepLense/pull/267)
  appeared open on review. Its [simulator](https://github.com/Kaushalt2004/DeepLense/blob/2626f3e1edc24ad2c44769f27a88a8788fe7ef3d/DeepLense_Subhalo_Recovery_Benchmark/subhalo_benchmark/simulate.py)
  uses a fixed lens and a point mass. Its [matched statistic](https://github.com/Kaushalt2004/DeepLense/blob/2626f3e1edc24ad2c44769f27a88a8788fe7ef3d/DeepLense_Subhalo_Recovery_Benchmark/subhalo_benchmark/detection.py#L61-L73)
  divides the mean signal difference by per-pixel null variance. The
  [evaluation loop](https://github.com/Kaushalt2004/DeepLense/blob/2626f3e1edc24ad2c44769f27a88a8788fe7ef3d/DeepLense_Subhalo_Recovery_Benchmark/subhalo_benchmark/sensitivity.py#L73-L103)
  separates null fitting, calibration and testing. It builds a signal
  template for the specified mass and position using separate samples.
  This is a useful known-location sensitivity check. It cannot establish
  blind localization on variable galaxies. Per-pixel variance can miss
  correlations introduced by reconstruction. Compare a diagonal control
  only after the covariance test. Calibrate a blind search on the maximum
  over all positions and profiles per no-halo image.
- Patent check was a targeted public web search for DeepLense, ML4SCI,
  gravitational lensing, dark matter and subhalo detection against Google
  Patents, WIPO PATENTSCOPE and Espacenet domains. No matching publication
  was verified. This is incomplete coverage, with no conclusion about
  patent status or reuse rights. The proposal is a code contribution.
  No external implementation was copied, run or modified.

## D-404 build sheet for the next account

1. **Freeze the protocol before computation.** Revisit [D-385](P6_arc_anchor_effects.md),
   [D-386](P6_arc_anchor_covariance.md) and [D-398](P6_arc_source_cubic.md).
   Earlier swaps used different anchors or changed the residual. Here keep
   the positive refit's residual identical while changing the scoring rule.
   Pin the D-398, D-402 and D-403 archives via their existing readers.
   Add a new producer, report and tests. Suggested stem
   `s3_arc_shared_transfer`. Never overwrite any parent archive.
2. **Reconstruct only existing development inputs.** Follow the adapters
   in [D-403](../../scripts/s3_arc_shared_residual.py) and the
   [exterior predictor](../../scripts/s3_arc_exterior_warning.py).
   Scalar projections alone do not contain the crossed products.
   Verify hashes, scene order, control pairing, blur support, masks,
   trial coordinates, exterior inputs, fit identities and mean images.
   For each fit retain its own µ, raw finite cubic template bank T,
   signed operators O and covariances C from [arc_block](../../src/lenser/arc_block.py).
   Never refit a hybrid. Never use a label or true position to construct
   a template, covariance, mask or candidate set.
3. **Cross each fit's Native (N) and Cubic (C) ingredients.** In the
   table, the first letter selects the transferred template and the
   second selects covariance. Both factors are changed within each
   exposure fit. Keep those fit identities paired throughout.

   | Cell | Effective pattern | Covariance | Role |
   |---|---|---|---|
   | NN | Native | Native | D-403 reference |
   | CN | Cubic | Native | Change the pattern alone from NN |
   | NC | Native | Cubic | Change weights alone from NN |
   | CC | Cubic | Cubic | D-403 alternative |

   For each trial and fit i, with H hidden and E exterior, compute

       t_ai = T_Hi − O_ai T_Ei
       v_i  = mean_observed_H − µ_i
       w_abi = solve(C_bi, t_ai)
       q_ab = mean_i(w_abiᵀ v_i)
       e_ab = mean_i(t_aiᵀ w_abi)
       r_ab = q_ab / sqrt(e_ab)
       score_ab = max(0, r_ab)² / 2

   Average the numerators and energies separately before normalization.
   Recompute energy in every cell. The endpoints reproduce the **positive
   refit residual r** from D-403. The original measured z uses a different
   residual. Keep z as a separate frozen comparator. The hybrids and r
   are diagnostic projections. Their fitted strengths have no calibrated
   physical interpretation. O changes the pattern through subtraction of
   the exterior response even though T is fixed. C includes correlations
   and uncertainty from the fitted model. A C effect alone cannot identify
   telescope noise as the culprit.

4. **Keep signal accounting explicit.** Reuse the signed D-403 split into
   held smooth residual, direct halo change and direct held noise. Verify
   closure trial by trial. Show all measured maps and maps with just the
   direct held noise term removed, retaining the injected component.
   Neither is a noiseless fit. Require the original control signal to
   vanish and the galaxy light to match across paired scenes.
5. **Compare rivals without selecting a convenient trial.** For each
   control keep the measured D-398 positive peak set for each basis as
   separate anchors. Also compare all full grids including zero controls.
   For injections evaluate the inherited nearest trial only after scoring.
   For each anchor report signed target minus strongest rival in each
   cell. Show the fixed NN rival and the freely moving rival separately.
   Preserve tie sets under the D-402 comparator. A clipped zero map has
   no positive leader. A unique win requires a strictly positive lead
   and response. Show paired injection-minus-control changes at the
   same trial, and separate nearby from all disks.
6. **Attribute before proposing a repair.** For a fixed trial pair let
   F be its signed contrast. Also show the free-rival version separately.

       Pattern at N = F_CN − F_NN       Pattern at C = F_CC − F_NC
       Weight at N  = F_NC − F_NN       Weight at C  = F_CC − F_CN
       Interaction  = F_CC − F_CN − F_NC + F_NN

   The mean of the pattern effects plus the mean of the weight effects
   must equal CC minus NN. Do not add the interaction again. For a
   grid-wide summary report RMS over all unordered pair contrasts
   within each disk, never treating those pairs as independent samples.
   Retain signs at actual competitors. A moving rival alone can change
   the free-margin interaction. Report each galaxy's result and check
   whether leaving out any galaxy reverses the descriptive ranking.
   Avoid percentages of a nearly zero total.
7. **Verify independently and stop on disagreement.** Require finite
   positive energies, symmetric positive definite covariance, agreement
   of direct and whitened solves, order invariance on swapping whole fits,
   and endpoint agreement for each signed component, ranking, ties and
   winners. Use the inherited [D-403 checks](../../scripts/s3_arc_shared_residual_report.py).
   Include tiny tests with equal operators, equal covariances, an
   off-diagonal covariance, opposing signs, moving rivals and ties.
   Have a separate reviewer reconstruct the contrasts from archived
   arrays without producer imports. Have another check masking, noise
   accounting, signs and scope. Preserve failed checks. Update the
   generated report, review, learning note, decisions and handoff before
   pushing. Use the existing local thread limits and short-run budget.
   Estimate cost first if a heavier development job becomes necessary.

## Choose the next experiment from the result

| Evidence to look for | Next isolated test and reason to stop |
|---|---|
| At both fixed covariances, swapping the pattern repeatedly changes the same critical rivals and the reverse swap of weights does little | Compare the current transferred pattern with the finite response of the **positive** refit to a perturbation of exterior light. For a frozen candidate bank estimate the change in µ under paired small opposite perturbations of exterior counts. Test step convergence and active constraints, then compare with the actual finite response. Never use the true halo to select the perturbation. Reject if sensitivity gains rely on one galaxy or amplify no-halo maxima. |
| At both fixed templates, covariance changes the rival ranking | Separate detector variance, fitted source and fitted lens uncertainty as in D-386 on this common residual. Check coverage on independent exposure noise before testing covariance shrinkage toward its diagonal. Estimate regularization on development calibration galaxies only. Avoid selecting the setting on these disks. |
| Conditional effects reverse or only joint changes matter | Treat pattern and covariance as coupled. Test a matched forward response and predictive covariance from the same exterior fit. Recalibrate on independent null images. Never deploy a crossed cell because it won a diagnostic. |
| Both largely preserve false peaks or the result varies by galaxy | First distinguish shared exterior noise from model error using independent exterior noise with a fixed hidden target, then compare frozen versus refitted operators. If the error persists, test the source prior or lens flexibility one factor at a time. |

The pattern test above follows from differentiating the held residual
y_H − µ(y_E). Its local response is T_H − J_µ T_E. The signed linear
operator O need not equal this derivative for a constrained positive fit.
This is a hypothesis to test, not a diagnosis. Vary the whole fit or
only its coefficients in explicitly separate arms.

## Other physical and mathematical options, in priority order

- **Where could a halo be seen?** [Euclid sensitivity maps](https://arxiv.org/abs/2211.15679)
  motivate reporting sensitivity by position. [Realistic galaxy simulations](https://arxiv.org/abs/2401.16624)
  and [source morphology](https://arxiv.org/abs/2403.04349) motivate
  conditioning on concentration, resolution and compact knots. In a
  later development set vary these independently of location, include
  weak-gradient positions and match the mass convention. Report the
  full search area alongside any high-sensitivity subset.
- **Is the source fit erasing the signal?** [Source regularization](https://arxiv.org/abs/2202.09378)
  and [information loss in population inference](https://arxiv.org/abs/2608.18224)
  motivate measuring overlap with nuisance directions. Compare halo
  template energy before and after a regularized projection along source
  and lens derivatives, with a fixed noise metric. Use this as a diagnostic.
  Do not project those directions out twice if C already marginalizes them.
  Population inference cannot give a single-halo localization threshold.
- **Are we fitting the wrong physics?** [Angular structure in the main lens](https://arxiv.org/abs/2310.10714)
  can mimic substructure. Inject smooth angular complexity in no-halo
  cases and check matched genuine injections before allowing extra
  lens freedom. [Pixel supersampling](https://arxiv.org/abs/2408.11090)
  motivates a convergence check on ray integration before blur and
  detector binning. Test it separately from a finer candidate grid.
  [Multi-band reconstructions](https://arxiv.org/abs/2502.18571) suggest
  checking common deflection across bands with separate light, blur and
  noise models only if suitable matched measurements exist.
- **Would a learned spatial model help?** [Segmentation](https://arxiv.org/abs/2009.06639)
  motivates a location map and explicit no-halo outcome. Compare a
  raw-image baseline with a raw-plus-exterior-residual model at matched
  training cost. [Polar inputs](https://arxiv.org/abs/2607.02663) are
  an ablation for arc geometry. Test center errors, preserve angular
  resolution and include the inverse coordinate transform. Class accuracy
  cannot establish localization.

## Gate before broader evaluation

No D-404 cell can qualify a new detector. Before a fresh development
search, freeze one image-only candidate, the baseline, a common search
area, angular tolerance, no-halo false-alarm budget and rejection rules.
Use separate source galaxies for training, calibration and evaluation.
Calibrate each method's maximum over the whole search on calibration
controls alone. Report the probability of raising an alarm **and**
locating the halo within tolerance over all injections, the no-halo
false-alarm rate, missed detections and uncertainty clustered by galaxy.
Show mass, concentration and morphology slices without tuning on them.
Reject a change that only helps a known location or hides failures by
discarding search area. If independent data are insufficient, report
that limitation. Leave the sealed holdout and phase gates untouched.
