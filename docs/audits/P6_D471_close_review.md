# D-471 · Offline closure audit

**Scope.** Review the [numerics and budget](../research/P6_D471_close.md)
at the closed measurement checkpoint `182a958`. The
[producer](../../scripts/s3_d471_close.py) was committed at `8f8c6c9`.
The [receipt](../../results/p6/s3_d471_close_v1.json) and presentation
clarification at `bf75bc8` preserve the original calculation. The reader
checks the archived producer hash, identical calculation source before
the reporting function, the policy, clean provenance and exact
recomputation. [Report](../generated/P6_D471_close.md).

## Independent challenges

* **Arithmetic.** The numerical reviewer checked the saved operands,
  coincidence of the failure sets, decay rounding and neighboring weight
  test independently. Matching failure counts alone would be insufficient.
  The bound on differing device values within each affected tensor closes
  that gap. The first step uses the identical supplied gradient control,
  separate from chain errors and the earlier readiness trial. Retained
  reference and observed extrema agree with the reconstructed failures.
  The [unmatched passing GPU cases](../generated/P6_D471_close.md#identical-supplied-gradients)
  remain visible. No unique machine trace or diagnosis of the unsaved
  coordinates follows. The Mac example cannot be pooled with Kaggle.
* **Work and budget.** A separate review checked shapes, reverse-pass
  multiplicity, per-layer padding and the resource ledger. The isolated
  median or a nominal device peak would not price this computation.
  The calculation uses the registered dense block and includes a slower
  synchronized sensitivity case. Charge both assigned accelerators in
  the observed configuration. Include verification, setup, screening
  and CPU wall time. Neither optimistic per-update overhead nor protected
  fit throughput has a measured upper bound. Preserve the hypothetical
  case which fits on paper. It cannot establish feasibility.
* **Scientific validity.** A separate review checked the
  [alternative](../research/P6_D472_proposal.md) against the original
  blind inputs and decisions. A signed residual alongside smoothed light
  would reproduce the input at every scale and create a structural
  dependence. Use its absolute value and require raw rank checks. A
  swap can also change the smooth penalty because recipient sites and
  masks vary. Report the whole intervention, with separate common-mask
  and different-mask controls. Keep the single-image evaluation and
  the original failure criteria.
* **Corrections before publication.** Both design and budget reviewers
  flagged that a site count prices only one penalty term. The
  [printed cost](../generated/P6_D471_close.md#proposed-d-472) now
  distinguishes both terms for paired and swapped QR, plus the pixel
  and ridge rows. These counts bound explicit design rows before masking.
  They do not certify streaming speed, stability or detection performance.
  The interpretation and audit links have been completed.

## Reproduction

Use the project environment with full Git history, including the
receipt commits. No device, source images, training code execution,
network or unsealing required for the offline calculation.

```sh
.venv/bin/python scripts/s3_d471_close.py | diff -u docs/generated/P6_D471_close.md -
.venv/bin/python -m pytest -q tests/test_d471_close.py tests/test_d471_closure_archive.py
```

[Scalar tests](../../tests/test_d471_close.py) exercise signed ties,
integer square-root boundaries, damaged reference inputs, tolerance
and index drift, shape totals, reservation arithmetic, decision
inheritance and the non-executable policy. The
[archive test](../../tests/test_d471_closure_archive.py) checks exact
report reproduction, the corrected row counts and overwrite refusal.
No closed fixture or training batch was rerun.

**Decision.** Close D-471 without a readiness registration. Historical
readiness FAIL and unresolved convolution attribution remain. No D-472
run, cost guarantee, model selection or inference about galaxies.

The arithmetic, budget and scientific reviewers each rechecked the
corrected package and cleared publication of the NO-GO decision only.
