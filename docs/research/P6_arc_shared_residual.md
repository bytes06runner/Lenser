# D-403 · Do the reconstructions make the same mistakes?

## Motivation

[Nightingale et al.](https://arxiv.org/abs/2209.10566) examine how
the assumed lens mass distribution affects candidate detections.
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) show how
different reconstructions of the background source can change the
interpretation of a candidate. [Erler et al.](https://arxiv.org/abs/1809.06446)
motivate testing residuals along the search templates. These studies
motivate controls. None supplies a threshold for these simulations.

The [exterior warning](P6_arc_exterior_warning.md) measured disagreement.
If both methods miss the same light, that warning can be small.
Agreement on a noisy target can also arise from shared measurement
noise. Use the simulation truth for attribution only.

## Plan before replay

Reuse all matched development disks and exposure fits in D-398 and
D-402. For each Native and Cubic signed operator O compare its
prediction with the **same** positive cubic prediction µ. The
positive fit is shared across bases. Their template directions and
covariances differ. The bases are not independent confirmations.

Write the mean measured counts as y = g + s + n for the smooth
no-halo image, added halo change and direct noise. Use subscripts H
for hidden and E for exterior pixels. Within a basis let L(v) mean
the average over fits of tᵀ C⁻¹ v divided by the square root of
the mean tᵀ C⁻¹ t, separately per trial. Use each fit's own template
t, covariance C and residual v. Work in signed projection units
before clipping or optimizing strength.

    z = L(y_H − O y_E)                measured D-398
    b = L(µ − O y_E)                  D-402 disagreement
    r = z − b = L(y_H − µ)            positive prediction residual

Verify r by a direct held-pixel solve. Replay the development inputs
because z and b alone cannot separate direct noise. Split z into
L(g_H − O g_E), L(s_H − O s_E), L(n_H − O n_E). Split r into
L(g_H − µ), L(s_H), L(n_H). Check that the difference reconstructs b.
The positive fit can respond to exterior signal and noise. Its first
term includes that dependence. All fits, templates and weights stay
fixed within each calculation. Removing explicit noise does not
undo its effect on fitted quantities.

## Comparisons

- On each control, compare the two smooth residual images in held
  pixel space by uncentered cosine, stacking both fits. Also compare
  their signed trial ordering using D-402 concordance. Count strictly
  positive agreement separately for each, with undefined cosine
  excluded and reported. Check the sign of both smooth terms at each
  measured positive maximum. Report whether it remains the unique
  positive maximum for r, and for each smooth term alone. Keep control
  disks with no positive maximum in the full-grid analysis.
- Report signed margins at the measured control peak and at the
  nearest injected trial against the strongest other trial, allowing
  the rival to move. In the decision tables require strict positivity
  as well as a unique lead. Use D-402 tolerances and retain ties.
  Compare peak identities across bases on the same ordered grid.
- On paired nearest trials show changes in z, b and r, including
  separate changes in smooth, direct signal and noise for r. A
  smaller rise can reflect leakage through the exterior fit.
  Keep the signed detector unchanged. These are truth-assisted
  diagnostics on previously selected disks. No rate estimate,
  blind test, fitted correction, or holdout access.

## Additional check for comparable exterior inputs

The smooth term of the signed predictor O g_E uses a smooth
exterior at a frozen fit, while µ was fitted on measured exterior
counts. After the archive-only review and before reading replay
values, add a comparison in which both predictors use their actual
observed inputs and face the identical smooth held target. On controls,
subtract L(n_H) from both z and r. Compare the resulting trial orders,
signs and leadership at original peaks. Check that their difference
still equals b. This removes only direct noise on the hidden pixels.
Exterior noise remains a potential cause in either prediction.
