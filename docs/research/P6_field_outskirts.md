# D-451 · Can wider images bound the position shift from missing light?

**Decision · Close this calibration route for AEGIS and UDS on the
current evidence.** Wider images measure extended light. The studies
below leave open how far the unmeasured part can move each neighbour's
centre in the Hubble image. Neither field qualifies for source assignment.

## What was fixed before review

The [plan](P6_D451_plan.md) asks for independent calibration of the
[Hubble position](P6_field_centroid.md) for extended neighbours.
The [identity rule](P6_D437_plan.md) scales a search radius by positional
errors that must themselves be validated. It supplies no separate
reference accuracy allowance. The [risk plan](P6_D449_plan.md) requires
simultaneous coverage across assignments and search regions. It does
not allocate a numerical tolerance to this transfer. We therefore
reviewed methods only. No numerical acceptance threshold was selected,
no candidate outcomes were examined and no new survey data were fetched.

For each alternative assignment, the target is the centre of the
expected filtered detection light inside its footprint. This combines
F125W, F140W and F160W with local square-root inverse-variance weights
before filtering and separation of neighbours. The detection software
can also change the footprint. See [Skelton et al.](https://arxiv.org/html/1403.3689#S3.SS2)
and [SExtractor positions](https://sextractor.readthedocs.io/en/latest/Position.html).
Light beyond the spectral map matters only insofar as it contributes to
this target, including light spread into it by the optics. Total galaxy
flux out to infinite radius is a different quantity.

## Evidence by field

### AEGIS / EGS

- [CEERS DR1](https://ceers.github.io/ceers-dr1-release.html) provides
  wide Webb images in the EGS region with archival Hubble coverage.
  Its [reduction, Appendix C](https://arxiv.org/html/2501.04085#A3.SS1)
  ties F277W to a Gaia-linked Hubble F814W reference and propagates the
  solution. Its sky mask combines Webb and Hubble detections. A common
  translation cancels in a separation. Distortion and masks that depend
  on the original images can still affect neighbours differently.
- [Cox et al., aperture recovery](https://arxiv.org/html/2510.08743v1#S3.SS5)
  inserted extended model galaxies, blurred them for the relevant filters
  and reran detection on mosaics. They measured an F444W correction to
  the light inside an aperture. This addresses faint wings. Insertion
  after sky removal cannot measure the response of that earlier operation
  to the added galaxy. A flux correction also leaves the direction of
  missing light unknown.
- The [CEERS morphology study](https://arxiv.org/html/2602.22306)
  places model galaxies in blank F200W mosaic regions, fits or masks
  neighbours, and studies recovered profile parameters. Restricting
  a comparison to successful fits would miss crowded failures.

### UDS

- The [PRIMER NIRCam release](https://arxiv.org/html/2612.27221)
  covers the CANDELS UDS region. Its reduction masks sources and poor
  pixels and estimates the sky per exposure. Its F277W frame extends a
  solution based on Gaia-linked CANDELS F814W. Independent Webb photons
  alone cannot rule out correlated registration errors. Reprocessed
  Hubble images are still Hubble exposures.
- [Weibel et al., completeness](https://arxiv.org/pdf/2403.08872#page=9)
  placed extended profiles in real mosaic cutouts and measured detection
  as a function of magnitude. They avoided masked stars and limited added
  crowding. This is a different reduction. The test does not replay sky
  estimation on raw exposures or constrain directional errors when the
  light of neighbours overlaps.
- [ULTIMATE-deblending](https://arxiv.org/html/2603.05289#S3) treats
  the outer response to a point source and the overlap of sources.
  Its catalogue construction can assign faint detections inside a
  bright object's aperture to the bright object. Importing that assignment
  would settle a disputed boundary by assumption.

### A cross-field test of the evidence

[Stacked outskirts](https://arxiv.org/html/2611.04605#S2) uses CEERS
and PRIMER UDS mosaics among other fields. It masks neighbours and
combines images with varied orientations. The resulting radial profiles
are useful for population trends. Oppositely directed light can cancel
in a stack even if each galaxy's centre moves appreciably.
[ASTRODEEP completeness](https://arxiv.org/html/2409.00169) tests
point-like injections in empty regions. Neither procedure measures
a simultaneous error limit for extended, crowded pairs.

Survey overlap alone does not establish that the same components,
surrounding sky and usable pixels are present in a particular spectral
map and wider image. No such intersection was inferred. Even where it
exists, the [colour transfer](P6_field_passbands.md) into the weighted
Hubble image, local blur, masked wings and uncertain ownership need
joint limits.

## When can a radial profile suffice?

Here is a conservative test that does not assume symmetry. Fix a supported
component, footprint, weights and centre $a$ of its captured light.
Assume the missing contribution is additive and nonnegative.
Let $F$ be its captured target flux with $F\ge L>0$. Partition
the omitted nonnegative target light into regions $j$ with actual flux
$G_j$ and simultaneous bounds $0\le G_j\le U_j$. Every contributing
position in region $j$ must lie within $R_j$ of $a$. If rings are
centred on another point, add the allowed centring offset to the outer
radius. Include the part beyond the last measured ring or bound its
moment separately.

The triangle inequality gives the displacement bound

$$
\left\|\Delta a\right\|
\le \frac{\sum_j R_jG_j}{L+\sum_j G_j}.
$$

To certify a proposed nonnegative allowance $b$ under these box limits,
it suffices to check

$$
\sum_j U_j\max(R_j-b,0) \le bL .
$$

Multiply the first bound's ratio by its positive denominator to compare
it to $b$. The largest possible excess occurs when each positive
coefficient takes its upper flux limit and each negative one takes zero.
Using every upper limit in the denominator can underestimate the worst
shift. For example, extra light at the centre increases the denominator
without increasing the moment. This check is exact for the relaxed
scalar ratio. Correlations and known directions can tighten it.
A single region recovers the [D-450 bound](P6_field_spectroscopy.md).
This is an analytic check, with no field values substituted.

Alternatively, a simultaneous limit $B$ on the norm of the omitted
first moment about every permitted $a$ gives a shift at most $B/L$.
Equal missing flux at equal radius on opposite sides gives opposite
shifts. Splitting the flux equally between those sides gives zero
shift. A population mean radial profile gives neither the individual
upper limits nor a guaranteed direction. No symmetry assumption can
repair that gap without independent validation.

## What would change the decision?

For each extended neighbour, require an independent upper envelope on
the omitted target moment and a positive captured flux floor, or the
joint regional limits above. Require them across every allowed centre,
footprint and correspondence. A fully missed neighbour has no positive
captured flux floor. Account for missed-neighbour and correspondence
risk separately or reject the case. Bound signed sky errors, leakage
between components, differential registration and reassignment. Signed
perturbations affect both the numerator and the denominator. Require
the perturbed total to stay strictly positive. For each supported pair add
the component displacement limits conservatively, then include the
remaining error budget without counting shared shifts twice. Reject
unresolved identities. Test coverage across reserved independent
regions under the [validation protocol](P6_D449_plan.md).

The exact missing evidence is a calibration of **individual differential
position error** through the full measurement process for that population
in each field. An injection before sky estimation with known asymmetric
outer light, blends, masks and an independent coordinate reference could
test the pipeline. A separate real-source transfer check would still be
needed. This review establishes no physical impossibility and no change
in halo recovery. Keep the detector frozen and holdout sealed.

[Independent review](../audits/P6_field_outskirts_review.md) ·
[Phase decision](P6_D452_plan.md)
