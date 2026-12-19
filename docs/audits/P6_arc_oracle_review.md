# Development audit of small halo localization

## Inputs and independence

The exposure digests and historical producing trees link the tests to
the D-277 cohort. D-288 checked rendered counts against the simulator
at the endpoints of both physical grids. The score uses independent
Gaussian shot and sky noise as implemented in the development simulator.
The templates use nominal concentration and truncation. They do not
use the injected profile. The score differences on the archived pair
agree with normal log densities and the analytical expectations agree
with differences of Gaussian divergences. The likelihood fixture
also compares the quadratic repeat implementation with direct ratios.

A separate reviewer recomputed winners, margins and repeat counts for
D-288 and the restored-source maps in D-289. Both the code review and
archived checks use the project model conventions. No independent
astrophysical simulator or telescope observation was used. D-289 uses
the original initial smooth solution after checking convergence of its
continuation. The estimated translation is retained in the supplied
deflection arm, so this does not grant perfect knowledge of the source.

## Intervention and detector checks

The D-290 comparisons reproduce the earlier score arrays at the
observed fit. An independent calculation confirmed the loss of
nearby advantage in every pair when injecting into the fit target.
The repeated directions and galaxies are dependent. The data used
to fix the lens, normalization and weights include the injection.

A separate static review checked the D-291 transfer and identified
the importance of testing changes in active constraints. A dense
nonnegative least-squares fixture compares the derivative with direct
refits. D-292 checks actual residual vectors at fixed geometry.
Finite differences verify the padded smooth derivatives on a fixture.
A rank-deficient design checks the projected gain against explicit
least-squares fits. An independent archive calculation reproduced
D-291 and D-292 winners and found that the largest control response
on the final pair was spatially distinct from the injection winner.
The separate D-292 static review stopped at the account limit.

The tests address numerical and bookkeeping risks, including reference
scores and incorrect order across the mass blocks. A location is
forced even if scores are negative. None of these exercises validates
a detection threshold. All changes stay experimental.

## Noise and grid checks

D-293 replays the original scores from D-292 while projecting by an
independent least-squares calculation and differencing squared costs.
A separate reviewer verified stream assignments and closure of the
saved decompositions and recomputed the D-294 average. Repeated views
use the same galaxy, and the D-293 injected and control branches at
fixed stream share the underlying draws. The D-295 fixture checks the
ray translation with unchanged smooth deflections. The initial phase
must reproduce the original map and fitted light diagnostics.

D-288 handles ties in stored repeats by the first mass-major index.
Report generation now follows that same ordering for original and
expected scores. There was no change in the reported values.

A second calculation of the D-295 mean maps reproduced the positions
and score gaps. A separate online bibliography check resolved the
additional references in the [experiment bibliography](../research/P6_arc_oracle.bib).

## D-296

The geometry review identified redundant generation of the paired
injection via a shared helper and missing upstream optimizer checks.
The initial calculation used only the smooth image. A verification
path now renders just that image, checks its original control digest,
rejects failed initialization and compares the complete calculation
with the archived rows. The control-only replay agreed.

```sh
.venv/bin/python scripts/s3_arc_geometry.py --verify
```

The angular approximation fixture checks both a representable mapping
and coefficients outside the allowed box. Reductions along selected
directions are conditional on that selection. The check cannot
establish a reduction of the maximum after rescanning.
