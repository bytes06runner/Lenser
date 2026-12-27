# D-448 · Independent galaxy positions in AEGIS and UDS

**Decision · no verified position reference yet in either field.**
We identified a way to test a proposed reference. Use separate Webb
observations to constrain where Hubble would place the light, keeping
every supported centre until the comparison is over. Test the entire
procedure on reserved galaxies. The [calculation](../../src/lenser/centroid_reference.py)
covers the last mathematical step. It has no field measurements as inputs
in this study.

## What would count as agreement?

We need the relative position of the same two components, including a
faint neighbour that may be absent from the bright sample. A star checks
the coordinate frame. A galaxy also tests which part of its light the
software selected. Keep the [original identity rules](P6_D437_plan.md)
and the [requirements for validation](P6_D446_plan.md).

[Skelton et al., source detection](https://arxiv.org/html/1403.3689#S3.SS2)
multiply each Hubble science image by the square root of its local
inverse variance and sum the results across F125W, F140W and F160W.
Detection includes smoothing, thresholding and deblending.
[D-439](../generated/P6_field_positions.md) checked X_IMAGE and Y_IMAGE.
[SExtractor](https://sextractor.readthedocs.io/en/latest/Position.html)
defines the barycentre by first moments on the filtered, background-subtracted
detection image. Confirm the actual release software, background, weights,
pixel conventions and coordinate conversion before applying that model.
The target is the expected noise-free light processed with the declared
detection definition for that field. The catalogue measures one noisy
realization. Assess Hubble noise, selection and deblending in recovery,
without adding the same noise twice to the reference.
An input profile origin, brightest pixel or centroid in a redder band can
differ from this quantity.

## Independent light, shared coordinate solutions

| Field | Specific candidate for independent photons | Why the published coordinates alone do not validate the position |
|---|---|---|
| AEGIS / EGS | [CEERS ERS 1345](https://www.stsci.edu/jwst-program-info/program/?program=1345), [early release](https://ceers.github.io/dr05.html) and [DR1](https://ceers.github.io/dr1.html) | [Bagley et al.](https://arxiv.org/html/2211.02495) describe tying the first epoch to a Gaia-linked HST F160W catalogue, including alignment propagated through other Webb filters. For the [later reduction](https://arxiv.org/html/2501.04085#A3.SS1), F277W is aligned to Gaia-linked F814W, then the other filters to F277W. [3D-HST also used F814W in AEGIS](https://arxiv.org/html/1403.3689#S2.SS1.SSS3). Check actual parent files and control objects before inferring shared errors. |
| UDS | [PRIMER GO 1837](https://www.stsci.edu/jwst-program-info/program/?program=1837), [NIRCam observing plan](https://primer-jwst.github.io/observations.html) | The [Dawn archive processing notes](https://dawn-cph.github.io/dja/imaging/v7/) for the August 2023 reprocessing describe alignment to an F444W mosaic tied to Hyper Suprime-Cam ultra-deep i band. The [ULTIMATE reduction](https://arxiv.org/html/2603.05289#S2.SS2) instead uses HST F160W or F814W where available. Independence must be checked per product. |

Both programmes describe F115W, F150W and F200W imaging. These are candidate
constraints only. There is no assumption of coverage for any catalogue row.
A new reduction would have to start before fitting positions to Hubble,
record the exposure and distortion-calibration ancestry and reserve the
galaxies under test from **every** alignment step. The [Webb TweakReg
documentation](https://jwst-pipeline.readthedocs.io/en/latest/jwst/tweakreg/README.html)
describes epoch-aware Gaia and external catalogue options. Confirm the
reference actually used. Validate differential registration separately on
reserved stars with proper motion and spatial residuals. Bound shared frame
terms even if instrument exposures are disjoint. If the frame is insufficiently
constrained, stop. No products were requested or acquired. A future use
requires checking product rights, versions and [MAST acknowledgements](https://archive.stsci.edu/publishing/mission-acknowledgements).

## What previous recovery tests measured

[Duncan et al.](https://arxiv.org/html/1903.12188#A1) injected extended
sources in CANDELS fields including EGS and UDS. Their H160 recovery
test addresses detection completeness. It cannot calibrate positions on
the combined Hubble image. [Skelton et al.](https://arxiv.org/html/1403.3689#S3.SS10)
compared deep and shallow combined images in GOODS-S with different
deblending settings. [Silva et al.](https://arxiv.org/html/1809.09796#S2.SS3)
found close components with a separate peak finder that were blended in
3D-HST. The shared Hubble images limit independence. Their selected
sample illustrates a failure mode and supplies no rate for Lenser.
Keep missing and merged neighbours in the validation denominator.

## Why interpolating the Webb colours can fail

The [NIRCam](https://jwst-docs.stsci.edu/jwst-near-infrared-camera/nircam-instrumentation/nircam-filters)
and [WFC3](https://hst-docs.stsci.edu/wfc3ihb/chapter-7-ir-imaging-with-wfc3/7-5-ir-spectral-elements)
responses differ. A bright emission line in one knot can move a centroid.
For a discretised, pre-detection scene s, let A map spectra and spatial
structure to calibrated Webb measurements and H to the target Hubble
light. If a perturbation v satisfies Av = 0 while Hv differs from zero,
two admissible scenes s and s + v can agree in Webb and differ in Hubble.
The difference may change a component or centre. This is a conditional
test of identifiability. No instrumental response matrix was evaluated.

A possible route is to bound each target pixel over all independently
allowed scenes, including colour gradients, line emission, variability,
PSFs, throughput, background, masks, local weights and registration.
For linear operators and nonnegative s, an upper witness for a target
row $h^\top$ is a vector a with $A^\top a\ge h$ entrywise.
Then $h^\top s\le a^\top y$ for noiseless $y=As$. With bounded
measurement error maximize $a^\top y$ over the entire allowed region
for y. For a lower witness use $A^\top a\le h$ and minimize $a^\top y$
over that region. Require bounds valid over the allowed
operators and discretisation errors. Propagate nonlinear processing
separately. Never choose one spectrum or segmentation because it
matches the Hubble answer. If support, component identity or transfer
cannot be bounded, report the case as unresolved.

## Exact conditional check

For each feasible fixed footprint let $w_i$ lie in a jointly valid box
$[l_i,u_i]$ for the filtered light. Use common affine coordinates. With
$\sum_i l_i>0$ the coordinate of the first moment is

$$
c=\frac{\sum_i x_i w_i}{\sum_i w_i}.
$$

At a minimum, increasing a weight below c lowers the mean and decreasing
one above c lowers it. Thus some minimizer takes upper weights for a
prefix of sorted coordinates and lower weights elsewhere. Ties at c
can use either endpoint. Sweep both orders for both extrema and repeat
for the other axis. Signed light is allowed if every total stays positive.
The axis limits are sharp for the box. Relaxing correlations to a box
can widen them.

For a measured left-minus-right displacement d, reference centroid
boxes U and V and a differential frame error box W symmetric about zero,
the error belongs to $d-U+V+W$. Each axis contributes its squared
distance from zero to the lower bound and its largest squared endpoint
to the upper bound. Combine bounds across **paired** footprint hypotheses.
The resulting enclosure can be conservative because the coordinates
share weights. A common translation cancels. Apply any nonlinear sky
projection to both measured and reference moments with validated
enclosures, or bound the differential remainder in W. Pixelwise sky transformation in general does not
commute with taking a moment.

[Code](../../src/lenser/centroid_reference.py) · [Tests](../../tests/test_s3_field_centroid.py)
· [Review](../audits/P6_field_centroid_review.md)

A lower bound above a predeclared tolerance rules out agreement under
the assumptions. The caller must supply every possible hypothesis for the same components
and explicit joint frame allowances. Missing correspondence, including
an unresolved split, merge or swap, invalidates the comparison. A small
lower bound alone cannot establish agreement. Only a sufficiently small
upper bound could certify agreement under a separately validated budget.
No real error bound, membership change or halo performance follows here.
See the [validation protocol](P6_D449_plan.md).
