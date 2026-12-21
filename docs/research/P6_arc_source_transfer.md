# D-396 · Does the injected signal produce the common-strength wins?

[O'Riordan et al.](https://arxiv.org/abs/2211.15679) estimate
spatially varying sensitivity in simulated lenses with a specified
threshold and subhalo population. Here we have repeated maps on
previously inspected scenes. We can test dependence on the direct
signal term. A sensitivity curve or minimum detectable mass would
require new calibrated searches.

## Protocol before replay

For each [D-395](P6_arc_source_exchange.md) pair average the two
linear terms and the two energies at every trial. Subtract the
average signed signal from the linear term before reoptimizing the
nonnegative strength. Check against adding only smooth mismatch
and direct noise. Preserve each injected-image fit, including its
noise, covariance and template. No refitting of source light.
Reproduce D-395 observed wins and control gaps. Compare both maps
to the same separately fitted control. Report every site and all
pairs. Preserve the distinction between nearby and other sites.

Use the nearest score minus the largest score elsewhere. Recompute
the rival in each condition. Count positive and negative changes,
nearest wins, positive wins above the control maximum and transitions
in both directions. For every nearby observed win, show both
margins and control gaps, including any ties. For a clear win to
depend on the signal for localization, removing the term must end
the unique nearest win. If only the control comparison fails, count
that separately. If both survive, stop interpreting the win as
evidence for direct signal recovery.

Because fits can already encode the signal and the noise depends on
the scene, removal does not simulate another no-halo observation.
These conditional effects cannot establish causality for a blind
search. No component selection, deployment or holdout use.
