# D-381 · What happens when the exterior predicts the arc?

## Before computation

[D-380](P6_arc_information_path.md) tracked separation through the
prediction operator. [Vegetti and Koopmans](https://arxiv.org/abs/0805.0201)
model the source and mass perturbations jointly. [Vernardos and
Koopmans](https://arxiv.org/abs/2202.09378) examine how regularization
affects that separation. Here we can isolate two contributions of
the already fitted operator without another prior choice.

Replay the same fits, sites, controls, optics, guard, template banks
and unit-strength rule with known smooth light. For each grid
response and the actual perturbation write the held and exterior
parts as h and e. O is the fitted prediction matrix. Cross the
response switch a and noise switch b, each off or on.

    response = h − a O e
    noise = n_h − b O n_e
    covariance = D_h + b² O D_e Oᵀ

The two regions have independent direct Gaussian pixel noise. Fix O
throughout. This is a conditional intervention using supplied signal
and noise components. It does not remove the original noise from
the fit. Recompute Gaussian likelihoods in each arm and verify the
endpoints against D-380 held and residual Gram matrices. Increasing
the noise covariance cannot improve ideal separation at fixed a.
A response change can increase or decrease it.

For the D-379 fixed rival and separately for the actual change
against zero let q_ab be squared noise-normalized distance. Split
the loss from held to residual by averaging both switch orders.

    response cost = ((q00 − q10) + (q01 − q11)) / 2
    noise cost    = ((q00 − q01) + (q10 − q11)) / 2
    interaction   = q11 − q10 − q01 + q00

Report the exterior-only distance separately. Adding its square
to the costs must recover the D-380 union-to-residual loss. These
are conditional signed contributions with a declared allocation of
the interaction. Treat neither intermediate arm as a deployable
measurement. Inspect all nearby views for consistency. Retain all
others, actual expected ranks, archived direct-noise and isolated
winners, radius checks and no-halo maxima. Keep the detector frozen.

If response costs dominate, focus on signal transfer. If imported
noise dominates, prioritize a lower-variance exterior predictor
with explicit reconstruction and response checks. If effects vary,
preserve the disagreement. Do not relax the optical guard.

## Reading the [factorial replay](../generated/P6_arc_exterior_split.md)

Noise imported by the prediction operator costs more separation
than the response change in every nearby fixed pair. The same
ordering holds for the actual signal against zero. The latter
quantity shares its pixels and operator across banks and is counted
once per view. Response changes can improve separation even while
noise degrades it. Replacing the profile alone cannot remove this
noise pathway. The original smooth error was removed here, so the
diagnostic does not rank that error against the noise.

Disentangle source fitting and the extra lens correction within
the operator. Both see the same exterior pixels. Their propagated
noise has a cross term and splitting independent draws would give
the wrong attribution.
