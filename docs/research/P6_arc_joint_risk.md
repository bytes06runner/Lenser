# D-378 · Can the nearest trial survive the whole search?

## Plan recorded before computation

Follow [branch C](P6_D375_plan.md). [Despali et al.](https://arxiv.org/abs/2111.08718)
motivate location-specific sensitivity and noise checks. [Gross and
Vitells](https://arxiv.org/abs/1005.1891) motivate accounting for an
entire search. Here each draw re-ranks the full discrete grid.
There is no conversion to a detection significance.

Use all [D-377](P6_arc_wide_physics.md) native and supplied SGP
maps. Pin the validated archives and join D-373 locations by galaxy,
site, stream and both exposure hashes. Exclude the known center
from every competition. Fix both the reconstruction and trial
strength. Cross the smooth residual B and archived direct noise N
on and off, keeping S − E/2. Verify score closure and retain no-halo
controls separately. The residual can itself depend on fitting noise.

Replace N with a hypothetical independent Gaussian draw through
the frozen operator. Use the full projected detector covariance V,
including shared exterior pixels. Do not use the score Gram matrix.
For either mean m, nearest j and competitor k, integrate its chance
of beating j as Φ((m[k]−m[j])/sqrt(V[j,j]+V[k,k]−2V[j,k])).
Add these chances to unity for expected rank. Deterministic ties
do not outrank but prevent a unique win. Check positive semidefiniteness,
retain singular directions, verify simulated diagonals, pairwise
probabilities and ranks against analytic results.

Use 2^15 common draws per residual toggle, seeded by the inherited
seed, decision ID, galaxy, site, stream, scene and bank. Separate
banks have independent draw streams. Report unique nearest wins,
unique winners within the inherited radius and paired changes with
simulation standard errors. On controls report mean maximum score
and its paired shift. These are separate conditional calculations.
No cross-site independence, fresh refits or false alarm estimates.

Inspect all nearby rows separately, retain the rest as diagnostics.
If removing B consistently rescues both metrics, prioritize estimating
B. Mixed effects rule out blanket subtraction. If even supplied,
residual-free patterns seldom win exactly, quantify resolution versus
noise before changing reconstruction again. No changes to the detector,
selection, thresholds or sealed holdout.
