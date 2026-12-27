# D-450 · Does spatial spectroscopy settle the galaxy positions?

## Scope before calculation

Use the [D-450 question](P6_D450_plan.md) and the shorter wavelength
interval already stored by [D-449](../generated/P6_field_passbands.md).
Do not repeat the filter calculation. Read published methods and
instrument specifications only. No observation files, archive queries,
object matching, empirical fitting, detector work or holdout access.

- Check whether each published instrument setting spans that interval.
  Use [MSA-3D](https://arxiv.org/html/2408.08350) for EGS slit stepping, [GO-7014](https://arxiv.org/html/2612.24664)
  for EGS integral-field observations
  and [ESO KMOS manual, spectral bands](https://www.eso.org/sci/facilities/paranal/instruments/kmos/doc/KMOS_User_Manual_P97.pdf#page=18)
  for the common YJ range relevant to UDS. Use endpoint margins only.
  These do not measure sensitivity or certify usable wavelength samples.
- For illustration take distinct printed redshifts near unity with
  H-alpha coverage in the MSA-3D target table. Report the wavelength
  implied by each printed value. Check sensitivity to rounding at half
  a last printed digit. This is an illustrative convention, with no
  claim of a spectroscopic confidence interval. No survey yield or
  per-object match is inferred.
- Separately test what an exact spatial measurement must preserve
  to identify a fixed component's centre. Use algebraic tests only.
  Distinguish a property of a proposed linear operator from an
  observed galaxy, a multi-component assignment or a noise guarantee.

## Finding

**Spatial spectra can help separate bright knots in both fields. Neither
field has a verified error bound for our galaxy pairs in the evidence
reviewed.** The [calculation](../generated/P6_field_spectroscopy.md)
shows nominal wavelength access. It also places H-alpha from published
EGS redshifts inside the interval under the stated rounding convention.
This motivates checking where the line light comes from. It says nothing
about its strength in the neighbours of interest. A half-power edge is
not a cutoff.

The target is the relative position of extended objects in a filtered,
noise-weighted Hubble detection image. Its construction and object
boundaries matter. A gas knot can sit off-centre even if its line
position is measured exactly. See [Skelton et al., detection](https://arxiv.org/html/1403.3689#S3.SS2)
and the [D-448 target definition](P6_field_centroid.md).

## Evidence by field

**AEGIS / EGS.** [MSA-3D](https://arxiv.org/html/2408.08350) stepped
slits across selected galaxies. The sample uses CANDELS and 3D-HST.
A scan has a limited uniformly sampled area, position-dependent detector
gaps and different sampling along and across a slit. Check the actual
tracks and slit illumination for each neighbour. Target selection alone
does not force a measured centre. A centre adopted from imaging in a
[kinematic analysis](https://arxiv.org/html/2601.14976) cannot validate
that same input independently.

Integral-field spectroscopy records a spectrum at each sampled position.
[GO-7014, including appendices](https://arxiv.org/html/2612.24664)
reports a companion to CEERS 829. Its point-like line recovery tests
do not calibrate errors in the separation of extended blends. This
example is distinct from the redshift illustration above. In a separate
[CEERS 1019 analysis](https://arxiv.org/html/2512.09022), clumps also
helped register spectra to NIRCam. Check registration before using
agreement on those same clumps.

**UDS.** [Kiyota et al., sections II–III](https://arxiv.org/html/2504.03156v2)
observed Himiko with the NIRSpec integral-field unit including PRISM/CLEAR.
This is a published Webb example in UDS, separate from the nominal
settings table. PRISM spans our interval, while the detailed oxygen
clump map used G395H at longer wavelengths. Its spatial recovery cannot
be assumed for the shorter interval. The team tied the oxygen emission
peak to NIRCam F356W.
Their NIRCam clump photometry uses finite apertures without aperture
corrections. The analysis distinguishes clumps but supplies no limit
on the surrounding Hubble-weighted light for our pairs.

[KROSS](https://arxiv.org/html/1707.02302) provides ground-based UDS
YJ spectroscopy. The [common KMOS band](https://www.eso.org/sci/facilities/paranal/instruments/kmos/doc/KMOS_User_Manual_P97.pdf#page=18)
spans the interval with less room at the red edge. Seeing, sky emission
and masks still affect the usable samples. Separately, the
[KMOS3D release](https://www.mpe.mpg.de/ir/KMOS3D/data) includes UDS.
[Its reduction](https://arxiv.org/html/1909.11096) uses Hubble information
for alignment, including for partial frames. A single common translation
cancels from a pair vector. Relative frame shifts during stacking can
change the effective blur.

**Cross-checks in both fields.** [3D-HST grism extraction](https://arxiv.org/html/1510.02106)
uses detection footprints. Reusing them would assume part of the answer.
For Webb integral-field spectra check the pipeline and calibration history
for [wavelength-dependent position drift](https://jwst-docs.stsci.edu/known-issues/nirspec-known-issues/nirspec-ifu-known-issues)
and [resampling effects](https://jwst-docs.stsci.edu/known-issues/resampling-artifacts).
A published target in a survey field establishes neither overlap with
a particular candidate nor complete coverage of its neighbourhood.

## Which details must a spectrum preserve?

For fixed membership, masks, weights and instrument response, let
$s$ list the nonnegative light in all spatial and spectral cells.
Stack the independent measurements as $y=As$. Let $t$ be a nonzero,
nonnegative row that sums the target component's Hubble-weighted light
and $m$ the corresponding first moment along one axis. Assume $ts>0$.
For this finite noiseless model, $ms/ts$ is determined by $y$ for every
such scene exactly when either

- $m=ct$ for a constant $c$, or
- both $t$ and $m$ are linear combinations of the rows of $A$.

In the latter case apply those combinations to the measurements and
divide. For necessity choose any invisible perturbation $v$ with $Av=0$.
Every strictly positive scene accepts a sufficiently small step along
$v$. Equality of the ratios before and after the step requires
$(mv)(ts)=(tv)(ms)$ throughout that open set. Thus $(mv)t=(tv)m$.
Unless the rows are proportional, both must vanish on every invisible
direction. This places both in the row space.

The [exact checker](../../src/lenser/spatial_spectra.py) returns the
constant, measurement weights, or positive inputs with identical data
and different coordinates. A faint unmeasured component can change the
denominator alone. Nearly dependent rows can also yield weights that
magnify noise. The [tests](../../tests/test_s3_field_spectroscopy.py)
include a blend where combined moments survive but individual ones do
not. These are mathematical examples. No calibrated instrument matrix
or physically admissible collision for a particular pair was established.

### A practical way to bound missing light

Take an isolated image of positive finite flux and a shift-invariant,
unit-integral blur. Require finite absolute first moments for both.
The full-plane centre of their convolution is the
sum of the input centres. In the first-moment integral write each output
position as input position plus blur displacement and integrate each term.
A centred blur can therefore preserve a centre even when fine detail
is lost. Truncation, variable weights, chromatic shifts and changing
which pixels belong to a neighbour need separate checks.

Suppose captured target light $F$ has centre $a$ and missing light $G$
has centre $b$, with both parts nonnegative. The centre moves by
$G(b-a)/(F+G)$, or zero when nothing is missed. If $F$ is at least
$L>0$, $G$ is at most $U$ and the distance between the centres is at
most $R$, the displacement is at most $UR/(L+U)$. This follows from
monotonicity in the missing fraction. The [bound](../../src/lenser/spatial_spectra.py)
is sharp for the supplied limits. Place all allowed missing light at
the largest distance with the captured light at its floor. We tested
both directions against the earlier pixel calculation. A surface
brightness limit alone cannot supply both $U$ and $R$. An unbounded footprint or signed
background residual needs another argument.

Apply bounds jointly to both neighbours, allowing shared shifts to
cancel. Include the rest of the Hubble response, component alternatives,
sampling, alignment and noise in the [D-449 test](P6_field_passbands.md).
An ambiguous coordinate alone need not imply an ambiguous separation.
One sufficient way to rule out a uniform prediction guarantee is to
find physically admissible solutions to the same measurements whose
pair vectors are more than twice the proposed tolerance apart. A loose upper bound is inconclusive.

**Decision.** No independent source assignment, detector update or
holdout access. [Audit](../audits/P6_field_spectroscopy_review.md) ·
[Next evidence needed](P6_D451_plan.md).
