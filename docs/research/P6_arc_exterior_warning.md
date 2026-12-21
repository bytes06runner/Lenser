# D-402 · Can the visible arcs warn us about a false peak?

## Why test a warning?

[Nightingale et al.](https://arxiv.org/abs/2209.10566) found that
a lens mass model could change the candidate list in Hubble data.
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) report a
candidate sensitive to source modeling in a cluster lens. Neither
study validates a score threshold for this simulation. [Erler et
al.](https://arxiv.org/abs/1809.06446) discuss contamination of
matched filters by correlated patterns. [Batson and Royer](https://arxiv.org/abs/1901.11365)
motivate withholding target measurements during prediction. We
test this invariance directly without assuming their risk identity
for data-dependent masks or correlated reconstruction errors.

[D-365](../generated/P6_arc_grid_error.md) found inconsistent
improvement from changing source grid origins. [D-372](P6_arc_bias_transfer.md)
found recurring errors. [D-373](P6_arc_interference.md) and
[D-374](P6_arc_signed_bound.md) caution that removing a shared
pattern can also remove genuine structure. [D-386](P6_arc_anchor_covariance.md)
shows why each operator needs its own weights. [D-401](P6_arc_source_region.md)
rules out common suppression against every control in that test.
Keep every D-398 score, trial and decision unchanged.

## Protocol before computing the warning

Use all matched D-398 development scenes. The D-307 disks were
selected using previous searches on these data. The warning is
blind to held values **conditional on those fixed masks and grids**.
It is not a blind survey. The observer supplies a search disk and
grid. Never pass the injected position, class, simulation components,
archived scores, or a site identifier into the prediction. Isolate
visible counts before fitting, normalization or smoothing. Verify
disjoint held and exterior blur footprints, trial order, digests
and reconstruction of both D-398 bases. Treat no disk as special.

For exposure fit i let µᵢ be the positive cubic exterior refit's
prediction for held counts, Oᵢ the signed joint linear predictor,
Cᵢ its covariance and y the measured mean across exposures.
Let tᵢ be the cubic halo change in held pixels less Oᵢ applied to
its exterior change. Predict a signed standardized residual

    b = meanᵢ [ tᵢᵀ Cᵢ⁻¹ (µᵢ − Oᵢ y_exterior) ]
        / sqrt(meanᵢ [ tᵢᵀ Cᵢ⁻¹ tᵢ ]).

This measures disagreement between a positive smooth prediction
and a signed reconstruction along each trial direction. The two
predictors share measurements and can share bias. Exterior noise
and a real halo can influence either fit. A sign match alone is
insufficient. Check the score identity by replacing µᵢ with the
actual held pixels **after** recording the warning. Test masking
by poisoning the excluded inputs. Keep the two measurement orders
symmetric. No learned coefficients or threshold tuning.

## Evaluation

For each basis flag only a unique largest strictly positive b.
Ties or no positive value mean no flag. The operational rule is
advisory only. Score the following independently for each basis.

- At each positive control maximum, report signed smooth and noise
  projections divided by the square root of mean template energy.
  Repeat at the same trial in the other basis. Keep ties explicit.
  A zero control peak is a negative case. Report false warnings there.
- Require every positive control peak to be uniquely located by the
  flag and no warnings on zero-peak controls. For a full-grid check
  require positive rank concordance with both signed smooth and
  measured projections in every control. Compare unordered trial
  pairs, count ties as zero and divide by all pairs. These trials
  are dependent. No significance test or rate estimate.
- Report all injected nearest trials separately. Veto a warning
  on any nearest trial or on any measured winner within the
  inherited radius of the injection. Also report whether b rises
  at the nearest point relative to its matched control, and count
  any such rise as a veto against subtraction. At fixed fits,
  subtracting b would change the signed paired contrast by the
  negative of that rise. The warning never performs this subtraction.
  Verify preservation of original control and injected maps, winners
  and signed components. A clean veto screen alone cannot justify
  using this signal for automatic rejection or correction.

Reject the warning if localization or safety fails. If it fails,
distinguish lack of direction from lack of exact position using the
full-grid checks. Leave the localization holdout sealed.

## Numerical conventions and checks

The measured rule is D-398's common nonnegative fit after averaging
the two quadratic scores. Each rank comparison uses D-373's inherited
tolerance of one hundred floating-point epsilons times the largest
of unity and the absolute values compared. A positive control tie
cannot count as a unique hit. A zero profile across the grid has no
positive winner. The injection veto checks every tied maximum within
the radius. The signed observed order includes negative values that
would otherwise all clip to zero.

After seeing the preliminary screen we added an explanatory check.
Could a single cutoff on b include all control peak positions and
exclude all nearest injection trials? For each basis, compare the
lowest warning at a positive control peak with the highest warning
at a protected trial. A nonpositive difference rules out strict
separation for any such increasing cutoff. No cutoff is selected.
Also show this bound when protection covers nearby injections only.
This does not test nonlinear classifiers or a different estimator.

## Reproduction

The producer ran at 5978ba3. The [archive](../../results/p6/s3_arc_exterior_warning_v1.json)
is pinned to d625bbd. Use the [handoff](../HANDOFF.md) thread limits
and full Git history. The score report uses committed records only.
The optional masked replay requires the original local development
inputs. Avoid rerunning the producer where its output exists.

```sh
.venv/bin/python scripts/s3_arc_exterior_warning_report.py
.venv/bin/python scripts/s3_arc_exterior_warning_check.py
```

## Reading the [screen](../generated/P6_arc_exterior_warning.md)

Smooth reconstruction error usually contributed more than direct
noise at the measured control maxima. The warning often ordered
trial pairs correctly on average, yet missed the largest misleading
peak in both bases. Shared errors can be invisible when the predictors
agree. The data do not establish that this caused each miss.

Neither basis flagged an injected nearest trial or a winning trial
inside tolerance. A broader check added after the screen found flags
elsewhere inside the same radius. In both bases the signed warning
also rose at some nearest trials after injection. Subtraction would
shrink the paired signed contrast there. The cutoff gaps are negative
even when protecting only nearby injections. Keep the original maps.
The [review](../audits/P6_arc_exterior_warning_review.md) covers the
masked replay and the distinction between strength rules.
