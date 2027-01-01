# D-476 B · A blind localization challenge

**Prospective external design registration only.** [Parameters](../../configs/p6_s3_d476_design_v1.yaml)
· [Budget and simultaneous bounds](../generated/P6_D476.md) · [Release decision](P6_D476.md).
No scientific execution, new sample or executable release. The [original
screen](P6_D472_screen.md) remains blocked. No substitution, interim look
or follow-up tuning. A future execution registration must pin code, rights,
resource evidence, power considerations and manifests before draws.

## Estimand and controls

Condition on fixed fitted parameters and calibration. Does using the correct
smooth training companion improve the chance that **one noisy exposure**
triggers an alarm in the right place? Use fresh synthetic source groups
from the [physical law](P6_D471.md#independence-and-source-law), the
[future namespace](../../configs/p6_s3_d472_cpu_v1.yaml) and all prior
exclusions including the stopped checks. Every row sees identical anonymous
crops. All methods and calibration predictions must be frozen before
screen outcomes are available. No external method may be added after
viewing the core results on these images.

|Arm|Fixed score and information|Question|
|---|---|---|
|Disk|Balanced signed disk regression|Is a spatial label sufficient?|
|Rival|Disk plus injected target versus outside-site penalty|Does ranking alone explain a gain?|
|Swapped|Smooth training contrast from the other source in the same block|Does a different galaxy with the same foreground work as well?|
|Paired|Smooth contrast from the same source, sole candidate|Does the match transfer to a single image?|
|Guarded small_fine|Unchanged small-mass bank|Can a matched physical template do as well?|
|Guarded both_fine|Maximum across both mass planes|Does the result survive template uncertainty?|
|Tsang-style disk|New supervised segmentation adaptation|Can a nonlinear map recover more without pairing?|
|Blind grid evidence|New PyAutoLens-style matched-null adaptation|Does a direct physical search recover more?|

Preserve the [exact losses, QR checks and derivatives](P6_D472_proposal.md),
[protected comparison pin and numerical guard](P6_D471.md#one-comparison-with-fixed-controls)
and descriptive coarse grid. Both banks share one null per exposure.
For an injected contrast m and smooth contrast s the paired penalty contains
−2ms. Exchanging sources can change s² and recipient masks too. This
identifies the whole intervention. Regularizing bright arc edges could
reduce false peaks even without learning gravitational structure. Success
against Disk alone is inadequate. Test the same prediction against Rival,
Swapped and **both** physical banks. A gain confined to bright arcs leaves
the mechanism ambiguous even if the population screen passes.

## Shared physics and firewall

Use the [pinned configuration](../../configs/p6_s3_d471_proposal_v1.yaml)
and [ray and noise law](P6_D471.md#image-and-nuisance-contract) exactly.

- Parent NFW M200c = 5 × 10⁸ solar masses **before** truncation, at the lens
  plane. Concentration uniform 10–20, truncation radius 2–5 scale radii.
  One halo uniform in area from 0.65 to 1.55 arcsec, independent of arc
  brightness. Smooth companion has zero amplitude. No truth-dependent crop.
- Use 96 × 96 pixels integrated on the centred oversampled lattice,
  Gaussian PSF FWHM 0.151 arcsec before binning, and central 56 × 56
  electrons at 0.08 arcsec/pixel. Centre with (size−1)/2. Increasing
  column is +x and increasing row +y. Keep negative pixels. The
  [common grid](../../src/lenser/refinement.py) includes sites beyond
  the injection annulus. Do not mask dim or inconvenient sites.
- Train on the same independent-noise radial/oval blocks. Calibrate
  only on smooth twist groups. Separate twist evaluation groups share
  within-pair Gaussian sky and minimum-rate Poisson contributions. No
  sharing between groups. Never load the partner, smooth brightness,
  predicted noise from true intensity, physical parameters, role,
  filenames, ordering or truth at inference. Only public constants.
  Isolate scorer, calibration service and truth join. Retain raw signed
  maps, attempts, exact hashes, thresholds and predictions before joining.
- Audit ancestry as a graph over permitted source, lens, noise, twin and
  transformation IDs and hashes. Keep each component together. Exclude
  previous, failed and fixture parents. No backfill. Keep v3 inaccessible.
  Require the [original physical checks](P6_D471.md#approval-and-sequence),
  new authorized namespaces and parity on every execution path. A failed
  solver, warning, missing arm, unmatched image, invalid fit or changed
  replay blocks release. No regeneration.

## B1 · Segmentation adaptation

[Tsang, Şengül & Dvorkin](https://arxiv.org/html/2401.16624v1#S3) used
bright-region placements and reported positional performance conditional
on detection. Do not transfer those rates. No author detector commit,
weights or training data are cleared. Independently implement the [disk-only
U-Net specification](P6_D471.md#one-comparison-with-fixed-controls). Freeze
the asinh transform using background standard deviation, widths 16/32/64/128,
two biased 3 × 3 convolutions and ReLU per level, max pooling, bilinear
decoder and skips, signed linear logit and bilinear sampling on the common
sites. Use balanced pixel logistic loss with closed two-pixel disks, whole
training blocks and no auxiliary term. Use the linked optimizer constants,
block schedule and final checkpoint only. Freeze **new** initialization and
permutation stream digests at execution registration, disjoint from closed
controls. No augmentation or target calibration labels beyond the common
smooth cutoff rule. Zero logit is the signed null. The closed optimizer
and gradient discrepancies prevent runtime clearance. Do not reuse a
failed registration or assume another backend resolves them.

## B2 · Physical adaptation

[Nightingale et al. §3.7](https://arxiv.org/html/2209.10566v2#S3.SS7)
motivates a blind smooth-versus-perturbed search. The [pinned exporters
and MIT notices](P6_D474_evidence.md#reproducibility-limits) use different
statistics and reconstructions. Never splice the likelihood exporter
into an evidence comparison. This design fits every fixed grid site
with identical priors on common nuisance parameters. No visual box,
true centre, continuous recentering or winner chosen by the owner.

- Use a centred elliptical power law and external shear with the generator's
  population priors. Fix common cosmology and redshifts. As a flexible
  misspecified source use a sum of three exponential components. Total
  magnitude and primary centroid have the source-law priors. Split flux
  by Dirichlet(1,1,1), secondary offsets independently uniform by area
  within 0.2 arcsec of the primary. Each scale, axis ratio and orientation
  has the common source-law prior. No knowledge of actual source family
  or ray map. Use the same optical integration in both fits and a normalized
  Gaussian pixel likelihood of mean μ and variance μ+B from each **trial**
  model. Record the approximation to Poisson plus Gaussian counts.
- At each site add one TNFW halo. Use the fixed target parent mass and
  marginalize concentration and truncation over the public intervals.
  Convert r200c from the parent mass and critical density at lens redshift.
  Divide by concentration and angular-diameter distance to obtain the
  angular scale, then multiply by the truncation ratio in the same units.
  Normalize the untruncated parent before tapering. Require independent
  signed quadrature parity. The [historical wrapper][wrap] links a
  [physical radius conversion][conv] to a profile expecting consistent
  angular units. Prohibit this wrapper and its concentration relation. Convert [row direction and y,x ordering][axis]
  exactly once, test asymmetric impulses and shear sign under reflection.
- Use static nested sampling and the [fixed live points, error and call
  limits](../../configs/p6_s3_d476_design_v1.yaml) for the smooth null and
  each site. Use log marginal likelihood differences, including prior
  volumes. Zero log-evidence difference is the signed null. Refine the unique highest site with the larger live-point
  budget at the **same** position, retaining the matched null. Replace
  only that site's estimate. If the best site switches, record instability
  and veto the comparison. An initial tie receives no refinement and loses
  placement. The full-search alarm rule still applies. Use the same
  procedure on calibration and both evaluation arms of each pair.
  Derive per-fit RNG streams by hashing the registered seed, anonymous
  crop digest, site and stage. The second seed is for an independent
  integration check, separate from exact replay. Use the first seed for
  reported scores. Never select between integrations. Freeze first-seed
  calibration cutoffs for both. Require agreement on tie status, winning
  site, sign at the peak, H and L alarms and all binary endpoint decisions.
  Apply the evidence uncertainty limit to each log evidence including the
  null and refinement. Require the quadrature sum of independent log
  evidence errors for each difference to meet the same limit. A mismatch,
  failed convergence or missing cell vetoes the comparison. The common
  null contributes shared uncertainty across sites. Runtime release requires a pinned sampler,
  tested distribution transforms, a prior sensitivity rationale and
  numerical equivalence evidence. A log-evidence error estimate cannot
  certify a population recovery rate.

## Decision rule locked before outcomes

Retain [all original tests](P6_D471.md#one-shot-decision), including
calibration order statistics H and L floored at zero. For each method
calibrate on its **full image maximum**. Freeze the thresholds before
evaluation. No equalization on evaluation examples. An alarm is max > H,
including tied maxima. At either c = H or L, J(c) is the number
of injections with maximum strictly above c and a unique positive peak
within **0.3 arcsec inclusive** of continuous truth divided by **all**
injected groups. Report both cuts. Require the one-sided exact smooth alarm upper
limit ≤ **10%** for every arm. A missed injection, tied peak or invalid fit
cannot count as located. Preserve the zero-failure veto. Any partial
accounting shows missing injections as misses and missing smooth images
as alarms. For a worst-case contrast also grant missing rivals hits.
Do not calculate a valid verdict on incomplete outputs.

Keep the original absolute J(H) and target-lift lower floors, useful
observed difference and positive simultaneous lower bounds for Paired
against every rival on J(H) versus rival J(L) and unique positive
nearest-site wins. Truth ties take the lowest index. Retain signed
target-lift noninferiority versus every other core learner. Apply the
same two gain requirements and lift safeguard to both external rivals.
Lift means injected score strictly higher at the truth-nearest site
than the separately scored smooth value. Compare sign consistency, never
raw amplitudes across methods. Require the core and external gates jointly
for a matched superiority claim. Report all outcomes even on failure.

**Multiplicity.** The [arithmetic](../generated/P6_D476.md) keeps every
core tail intact. For each challenger add both rank tails, one alarm tail
and two discordance tails each for adverse recovery, nearest-site and
lift contrasts. Also reserve two tails for an upper bound on Paired
minus Swapped at H versus H. Use exact one-sided binomial bounds on each
discordant probability with the entire group count as denominator.
Lower difference = lower(win only) − upper(loss only). Reverse the
bounds for the upper difference. Sum the tail budgets without recycling.
A simultaneous upper bound below the registered useful gain rules out
that size of ordinary H versus H recovery advantage over Swapped in this
population. It says nothing directly about other contrasts. Failure to
clear a lower bound alone may be inconclusive. No power guarantee.

**Reporting.** Publish full group counts, both switch counts, H versus H,
quiet hits, angular error distribution and missing peaks, signed target
and outside changes, margins, overlap with bright arcs, pointwise exact
95% marginal intervals, adjusted bounds, invalids and time by stage and
method including all attempts. Use one independent group per endpoint.
Slice descriptively by true parent mass and morphology. The test contains
only one mass and twist family. No mass trend or transfer to other families
is estimable. Within twist, report both handednesses, axis ratio, modulation,
concentration and placement radius split at their prior midpoints. Preserve the required
**pre-blur smooth surface brightness quartiles at the continuous injection**
on the screen, computed from truth only after predictions are frozen.
Use linear empirical quantiles with boundary ties in the upper bin.
Report denominators and failures even for sparse or empty bins. These tables
cannot change the decision or select a winner.

[wrap]: https://github.com/PyAutoLabs/PyAutoGalaxy/blob/ad43356b531e9dc55a7721b70caab4ae204a6bfb/autogalaxy/profiles/mass_profiles/dark_mass_profiles.py#L923-L949
[conv]: https://github.com/PyAutoLabs/PyAutoGalaxy/blob/ad43356b531e9dc55a7721b70caab4ae204a6bfb/autogalaxy/profiles/mass_profiles/dark_mass_profiles.py#L1495-L1541
[axis]: https://github.com/PyAutoLabs/PyAutoArray/blob/5a9f31f9798e503eb17ac8e4cd00d3f9de932e63/autoarray/geometry/geometry_util.py#L271-L290
