# D-389 · Does the geometry effect depend on the other settings?

## Development diagnostic before computing the interactions

[Ballard et al.](https://arxiv.org/abs/2309.04535) revisit how
source assumptions affect evidence in SDSSJ0946+1006.
[Minor](https://arxiv.org/abs/2408.11090) finds reduced sensitivity
to source smoothness when integrating the light over subpixels.
Their analyses of the same lens motivate testing dependencies.
We hold the optics fixed and use the [D-387 crossing](P6_arc_source_design.md).
Our change of peak modifies effective regularization only over the
observed range. It cannot probe different priors or integration schemes.

At fixed O,T,M,L define d(p,w) as the grid score at geometry B
minus that at geometry A. Use every pair of peak and precision
settings. Check the effect of changing peak at each W, changing W
at each peak and their joint difference of differences. Keep both
the fixed contexts and the inherited nested weights. Check the
equal average over p,w against the D-388 geometry allocation.
Require reconstruction of all contrasts, including signed terms,
by the mean and binary interaction terms. A zero control signal
must remain zero throughout.

Use the original unique winner pair, B winner minus A winner,
for a direction check. Keep regional maxima and the full grid
separate. Report sign reversals, ties and how often changing
geometry changes the full winner or improves the rank of the
nearest trial. Count nearby injections and controls separately.
For controls recompute maximum instead of the radial comparison.
Track the largest RMS switch interaction against the RMS average
geometry effect on unordered pairs. Flag comparable or larger
interactions and any sign reversal. Separate dependence on p,W
at fixed outer context from dependence across outer contexts.

If the geometry signal remains dominant but the direction depends
on the outer context, test which of prediction, template, held
measurement uncertainty and incremental lens uncertainty modifies
that signal before attempting a correction. Otherwise investigate
the strongest inner interaction. Preserve the original method
and sealed sample. No tuning on any site.

## Reading the [report](../generated/P6_arc_source_interactions.md)

On nearby injections the geometry change always favors B’s original
winner over A’s. The sign of the regional change depends on the
outer setting at 135499/113 and 38709/210. At 135499/114 it stays
negative. Similarly, matched controls at 135499/114 and 38709/210
show sign reversals in their maximum. Changing the peak or exterior
precision at fixed outer settings did not cause these reversals.

The nearest trial actually lost rank across the entire crossing at
135499/113 and 135499/114 in the A to B direction. Reversing that
direction exchanges the comparisons. We cannot choose A based on
those answers. Inspect which outer inputs change the direction of
the regional effect.
