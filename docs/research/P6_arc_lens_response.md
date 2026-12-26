# D-425 · Does the reconstructed background already hide a correct location?

## Plan before making the contrasts

[D-424](P6_arc_lens_norm.md) distinguishes the score of the
known injection alone from its rank. The full score also includes
a reconstruction error. Is the obstacle already present in the
control fit, or is it introduced by the change of prediction between
the twins? [Vernardos and Koopmans](https://arxiv.org/abs/2202.09378)
describe how a smooth lens fit can absorb a perturbation. In a
different imaging problem, [Pueyo](https://arxiv.org/abs/1604.06097)
models how a subtraction procedure responds to the injected signal.
The analogy motivates checking a finite change through the fit.
We do not assume these methods or their performance transfer.

Use the D-420 raw projections on the D-421 roster. Keep a single
filter fixed within each contrast, including its energy, trial bank
and exposure weights. For a fixed signed projection Z define

    H = Z(h)
    M = Z(b − µ_C)
    P = Z(b − µ_I) − M
    observed development score F = H + M + P

Here h is the direct injection and b the common smooth image.
µ_C and µ_I are the matched control and injected fitted predictions.
M captures the baseline residual seen through this filter. It need
not be shared exactly between twins. P includes any change in fit,
including shot amplitudes that can change despite shared deviates.
The hidden target is clean. H + P is the finite residual difference
under one filter. This differs from subtracting two observed maps
with different filters. The actual control remains the original
all-control map. No proposed detector has access to these pieces.

[D-416](P6_arc_lens_freeze.md) already compared H and H + M at
the original filter. The additional H + P contrast tests the effect
of the finite prediction change in the absence of M. Use all four
corners to expose changes in the strongest rival.

Evaluate H, H + M, H + P and F. Check all trials directly against
the unnormalized exposure projections. Primary is nearby with
original injected filter, then switch just source and lens terms
together as in D-424. Report every other template, measurement
and uncertainty context, the full roster, and each galaxy omission.
Show individual leaders, nearest wins, repeated wins, target scores,
gap against every rival including zero and the unchanged control
comparison for F. No control clearance claim for the isolated maps.

For the nearest margin and target separately, add M then P and
reverse the order. Verify both paths, average their contributions,
and give signed and mean absolute results. Call a magnitude ordering
stable only if unchanged across paths, their mean and omissions.
Average exposure pairs per disk, disks per galaxy and galaxies equally.
Report wins lost and gained when adding either contribution alone.
A rival switch can cause nonadditivity in the margin even though the
maps add exactly. Retain the inherited tolerance for near ties.
Never optimize a subtraction or select a filter here. Previously
examined development simulations only. No training or holdout use.

## [Findings](../generated/P6_arc_lens_response.md)

The residual left by the control prediction dominates changes in
the nearest margin and target in mean absolute magnitude. This holds
over both orders, the order mean, contexts and omissions. The signed
nearby margin contribution of the prediction change depends on which
term is added first. Different rivals make that possible.

Adding just the baseline residual removes every nearby direct win.
The prediction change alone also loses both direct wins at 135499/113
despite raising the target. At 38709/210 it preserves the direct
wins. At 135499/114 the nearest trial already trails a neighbor on
the direct signal. With the primary filter the prediction change
rescues the second pair in isolation. Both full maps prefer a
different trial. The individual rows retain each winning index.

The filter in the primary comparison came from the injected fit.
Consequently M is the control prediction error seen through that
filter. It need not equal the score observed in a no-halo run.
Removing it requires information from a matched twin. To assess
whether its misleading pattern repeats, compare that term with
the native control score on the same and opposite exposure pairs.
Keep the remaining response HP separate from the transfer error.

Reproduce at 479c938 or later with full history and the D-420
archives at 88d3d45. No local refitting or new observations.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/s3_arc_lens_response_report.py | diff -u docs/generated/P6_arc_lens_response.md -
.venv/bin/python -m pytest -q tests/test_arc_lens_response.py
```
