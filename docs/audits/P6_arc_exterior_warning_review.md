# D-402 · Review of exterior warnings

**Decision.** Reject this warning as a veto or subtraction rule.
The [report](../generated/P6_arc_exterior_warning.md) evaluates
the [predeclared screen](../research/P6_arc_exterior_warning.md)
on reused development simulations. A positive control peak means
a positive score on a no-halo disk. No survey alarm threshold was set.

## Independent checks

- A separate calculation using the D-398 archive found that the
  smooth term usually dominated direct noise at positive control
  maxima. The maximum of the smooth term alone can occur at a
  different trial from the maximum after noise is added.
- Review of the signed projection confirmed that subtracting a
  warning reduces the paired signed contrast by the injected
  warning minus the control warning. This identity holds before
  clipping and squaring. It cannot predict a change in detection
  probability. The producer checks whitened products against
  direct covariance solves and recomputes the held projection
  after freezing the exterior predictions.
- A separate read of the raw arrays without project imports
  initially disagreed on cubic peak hits. The reviewer had used
  fixed-strength scores. D-398 fits a common nonnegative strength.
  Average the signed terms and energies across exposure fits,
  divide the signed sum by the square root of mean energy, clip
  below zero, then square and halve. Recomputing that way
  reproduced both bases, including positive peak hits, zero
  controls, rank concordance, eligible winner vetoes and paired
  warning rises. The report checks the identity against the
  original score combiner on the entire grid.
- A separate scalar calculation from raw projection and energy
  arrays, using the reported nearest indices and nearby labels,
  reproduced the negative cutoff gaps. This bound and the check
  for any flag inside the radius are exploratory. They leave the
  original screen unchanged.

## Masked replay

The [audit script](../../scripts/s3_arc_exterior_warning_check.py)
replaced every non-exterior image value with a nonfinite value
before fitting. Reference columns remained available for checks
after prediction. Warning records must match exactly. Combined
profiles must match within numerical tolerance and preserve
winner sets, including ties. Recorded output follows.

```text
Full masked replays identical on 16 scenes. Combined scores and winner sets checked on 32 maps.
```

This verifies exclusion conditional on the supplied masks and
grids. Earlier searches used these scenes to select the disks.
Repeated trials and paired images are dependent. The experiment
provides no independent false alarm rate or new localization result.
The holdout stayed sealed. No detector scores or earlier results changed.
