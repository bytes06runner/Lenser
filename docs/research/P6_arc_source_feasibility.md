# D-400 · Can partial suppression recover the nearest location?

## Decision rule before calculation

[D-356](../generated/P6_arc_margin.md) studied fixed template
strengths. Here use the [D-399](P6_arc_source_residuals.md)
common-strength profiles, paired control fits and changing rivals.
Keep the native and cubic families separate. No tuning, reranking
on new images or inference with supplied truth.

At a trial define z = (signal + u smooth + v noise) / sqrt(E)
using the mean linear contributions and mean template energy.
Apply the same retained fractions u,v in the closed unit square
to every location of the injected and matched control images. The
control signal must be zero. Because the score is half the squared
positive part of z, a clear unique nearest win requires the nearest
z to exceed zero, all rival z values and every control z. These are
jointly necessary and sufficient strict linear inequalities.

Maximize the smallest of the signed gaps. Reuse the [D-392
game](P6_arc_source_hull.md) with the corners of the square as
actions. Every mixed action has the same gaps as its mean retained
fractions by affinity, and every pair of fractions is attainable.
Verify corner reconstruction, direct profiling, primal and dual
bounds, and an independent linear program with explicit fractions.
Classify near-zero optima as unresolved using the inherited tolerance.
Report localization alone and with controls, separate sites and
a shared nearby solution. Also test changing either fraction alone
with the other fixed at full strength. Check for a single constraint
that blocks every corner. Show how much of both errors can remain
along the equal-scaling line from zero before losing a clear win.

If even individually optimized fractions fail, stop scalar suppression
on these maps. A positive result would be an upper bound with truth,
without identifying a usable method or a physical exposure time.

## Reading the [bounds](../generated/P6_arc_source_feasibility.md)

The nearby sites have no shared solution with the native prediction.
At 135499/114 no single trial blocks the entire square, but there is
always some trial that prevents a win. For the cubic prediction there
is a narrow positive optimum even with the paired controls included.
The isolated response at 135499/114 already loses, so some residual
must be helping it. Either error alone at its measured level still
excludes a clear win.

The linear margin is in model-dependent units. Neither the residual
components nor their beneficial proportions are observable. Check how
restricted this feasible region is, and whether comparison with every
control peak instead of just its paired image eliminates it.
