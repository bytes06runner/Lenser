# D-414 · Review of the matched scene replay

The design review checked both switch paths and the separation of
the full scoring filter from the fitted light. The producer review
confirmed the masks, noise pairing and ownership of each operator.
The producer compares a triangular whitening solve against a direct
solve, and checks the original projections before writing results.

A draft report omitted a parent shard field removed by the older
archive loader. Restoring the field made the comparison against the
full configuration exact. The review also requested explicit switch
order decisions at the frozen tolerance. Both were addressed before
the first committed report. The final static review found no blocker.

A separate standard-library calculation using the saved projections
checked the parent pins, identities, exposure keys, deviates and
energies. It reproduced the D-411 endpoints and D-413 paired changes
across the trial grid, including the reversed exposure assignment.
It agreed on both switch orders, closure, control maxima, nearest
margins, galaxy weighting and omissions. The [report](../generated/P6_arc_lens_cross.md)
also reproduced byte for byte. Tests include pure prediction and
filter changes, interaction, exact cancellation, unequal energies,
invalid covariance and unequal numbers of disks per galaxy.

The independent arithmetic does not validate the pixel simulator.
The nearby comparison is sensitive to which galaxies are included
even when the ordering survives. It measures the change in paired
advantage, not the margin against the strongest rival. Keep the
existing detector and the holdout sealed.
