# D-399 · Which residuals compete with the signal after the cubic change?

The [cubic test](P6_arc_source_cubic.md) lowered pixel error on
these development scenes. A matched filter depends on the signed
projection of an error onto a template, as motivated by the
[contamination study](https://arxiv.org/abs/1809.06446). Inspect
the D-398 score components at frozen fits. Use the same measured
image, native and cubic operators and trial identities.

For each basis, average linear projections and template energy
across the two fits before optimizing. Retain the injection.
Factor direct noise and smooth residual into four conditions.
For each, show full-grid unique nearest wins, rank ties and signed
nearest margins, and count nonpositive nearest projections.
For each nearby injection show the signed linear contributions
at the nearest trial and at the observed strongest rival,
divided by the square root of that trial's averaged energy.
Verify the observed scores and full rankings against D-398.
Confirm that removing errors by subtraction gives the same
result as adding retained terms. Reject invalid energies.

Report the effect of adding each error with the other absent and
present. Report the difference of those effects on the nearest
margin to expose nonlinear interaction. Keep the optimizing
competitor free to change, including at zero. A response that is
negative at the nearest point is clipped to zero by the
nonnegative fit. These are simulation diagnostics, conditional
on operators fitted in the presence of noise. Do not interpret
them as calibrated sensitivities, or choose a candidate by site.
