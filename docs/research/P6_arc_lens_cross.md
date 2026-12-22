# D-414 · Where did the paired halo advantage go?

## Protocol before replay

[D-413](P6_arc_lens_repeat.md) found a smaller change between an
injected scene and its control even at some positions where the
direct halo projection increased. [Source modelling in Abell S1063](https://arxiv.org/abs/2502.18571)
and [angular complexity in lens models](https://arxiv.org/abs/2310.10714)
illustrate different routes to false candidates. Here we separate
two computational changes within our own score. Neither isolates a
physical cause. We specify the counterfactuals explicitly because
[order-averaged attributions depend on how inputs are replaced](https://arxiv.org/abs/1908.08474).

[D-407](P6_arc_exterior_repeat.md) crossed exterior fits within each
scene. [D-411](P6_arc_positive_response.md) saved same-scene scores.
Neither retained the other scene's smooth residual projected through
the current filter. Replay the pinned D-407 and D-411 development
inputs, split by parent shard and fresh exposure pair, with the
original masks, trial order, draws and positive fitted prediction.
Use the existing short local worker pool, one thread each. No new
draw, training, tuning, threshold, detection rule or holdout access.

## Cross the fitted prediction with the scoring filter

For C (control) and I (injected), let p supply only the fitted
prediction µ and f supply the complete filter including trial bank,
transfer, covariance and energy. With common clean smooth light b
and template t, compute at every trial for J (joint transfer) and
S (signed source-only transfer)

    M_pf = mean[t_fᵀ K_f⁻¹ (b − µ_p)] / sqrt(mean[t_fᵀ K_f⁻¹ t_f])
    D_pf = S_pf − J_pf
    prediction = ((D_IC − D_CC) + (D_II − D_CI)) / 2
    filter     = ((D_CI − D_CC) + (D_II − D_IC)) / 2
    interaction = D_II − D_IC − D_CI + D_CC

Average matched exposures within each pair before normalizing.
Repeat the split for J and S separately. The two contributions
already share the interaction. Verify both paths and their sum.
Store projections of the added light separately, under either filter.
Adding the direct change under the injected filter to the smooth
difference must recover the full paired advantage change in D-413
on reversing the pair label. Verify the identity at every trial.
No truth information or hybrid enters detector selection.

Require identical smooth light, sampling, exposure keys and deviates.
Absolute shot amplitudes can differ. Require positive energies,
independent projection solves, order invariance, and reproduction of
both original endpoints. Stop on any mismatch. Use absolute and
relative tolerance 1e-7 for replay and 1e-10 for algebra within a
replay. Treat differences within replay tolerance as unresolved.

## Readout

After scoring, evaluate the nearest trial. Show every disk, pair,
direct change, both switch orders and interaction. Check each original
control maximum over all trials with ties and zero, and reproduce
nearest margins against zero and every other trial. Compare mean
absolute prediction and filter contributions at the nearest trial,
separately for all and nearby disks. Average pairs within disks,
disks within galaxies and galaxies equally. Keep signed means,
whole-grid mean absolute contributions and every galaxy omission.
Only call a component consistently larger in a group if the absolute
comparison survives every omission there. Report dependence on
switch order. Do not interpret relative percentages of cancelling
terms. A filter includes more than pixel variance. A prediction
includes the full refit. Selected overlapping disks and clean hidden
pixels limit this experiment to diagnosis.
