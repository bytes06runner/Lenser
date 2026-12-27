# D-449 · Can Webb predict a Hubble centre?

## Scope fixed before the calculation

Use the [D-449 plan](P6_D449_plan.md) and [D-448 estimator](P6_field_centroid.md).
This is a published-specification sensitivity calculation. Do not acquire
curves, images, source catalogues or new exposures. Do not fit spectra,
measure positions, assign sources or change the detector.

- Use the common F115W, F150W and F200W short-wave sequence listed by
  [CEERS](https://ceers.github.io/dr06.html) and [PRIMER](https://primer-jwst.github.io/observations.html).
  Form the union of their published detector-average
  [NIRCam half-power intervals](https://jwst-docs.stsci.edu/jwst-near-infrared-camera/nircam-instrumentation/nircam-filters).
  Calculate only the internal intervals between these nominal bands.
  This selection probes the wavelengths around the Hubble stack. It
  does not describe every programme, filter, pointing or detector.
- Locate line centres for the Balmer lines H-alpha and H-beta and the
  stronger optical [O III] doublet member using the [SDSS vacuum line
  table](https://classic.sdss.org/dr7/algorithms/linestable.php). These
  are stress cases. Use $z=\lambda_{obs}/\lambda_{rest}-1$ and preserve
  rational arithmetic on the printed endpoints. No redshift or line
  strength is assigned to any object.
- Check sensitivity to uncertain response with algebra fixtures only.
  Distinguish a possible spectral ambiguity from a demonstrated position
  error. No binary pass or fail for individual galaxies is available
  from an interval between nominal filter edges.

## Verdict

**Reliable prediction is unverified in both fields.** AEGIS has a useful
extra measurement to investigate. The same spectral uncertainty remains
at shorter wavelengths in both scenarios. The specifications alone cannot
establish its effect on any galaxy. No case of a galaxy being misplaced
has been demonstrated by this calculation.

[Line-centre calculation](../generated/P6_field_passbands.md) ·
[Medium-band follow-up](../generated/P6_field_overlap.md) ·
[Independent audit](../audits/P6_field_passbands_review.md)

## Follow-up identified during review

After the base calculation, the independent literature review identified
additional bands. For each scenario intersect the remaining intervals
between the nominal Webb half-power ranges with the Hubble half-power
ranges. Compute each Hubble endpoint as the [SVO central wavelength](https://svo2.cab.inta-csic.es/theory/NOTE-SVOFPS-1.0.20121015.pdf#page=7)
plus or minus half the full width at half maximum. Use the profile
summaries for [F125W](https://svo2.cab.inta-csic.es/theory/fps/index.php?id=HST/WFC3_IR.F125W),
[F140W](https://svo2.cab.inta-csic.es/theory/fps/index.php?id=HST/WFC3_IR.F140W)
and [F160W](https://svo2.cab.inta-csic.es/theory/fps/index.php?id=HST/WFC3_IR.F160W).
The pivot and rectangular width in the [WFC3 handbook](https://hst-docs.stsci.edu/wfc3ihb/chapter-7-ir-imaging-with-wfc3/7-5-ir-spectral-elements)
have different definitions. The [printed inputs](../../configs/p6_s3_field_overlap_v1.yaml)
preserve the distinction. The ordering of adjacent filter names is arbitrary
where F140M and F150W share a blue edge.

| Field and evidence | What the comparison changes | What remains unknown |
|---|---|---|
| AEGIS · [SPAM](https://arxiv.org/html/2610.35570) with CEERS | Where present, F162M extends the nominal coverage across the red end of the Hubble F160W half-power range. F140M leaves the shorter interval unchanged. | SPAM registers to CEERS DR1. The [CEERS reduction](https://arxiv.org/html/2501.04085#A3.SS1) used a Hubble reference. The shared frame and local alignment corrections need independent checks. |
| UDS · [MINERVA UDS-2 public release](https://minerva.colorado.edu/data-release.html) with PRIMER | The posted list includes F140M and F182M. F182M narrows the longer Webb interval beyond the nominal Hubble half-power range. The overlap with F160W persists. | This scenario applies to that release only. No F162M entry was used. The [Dawn](https://dawn-cph.github.io/dja/imaging/v7/) and [ULTIMATE](https://arxiv.org/html/2603.05289#S2.SS2) processing histories differ. Establish actual provenance per product. |

Half power describes throughput relative to each filter's own peak.
Wings can transmit light. Overlap is a wavelength length, with no
weighting by flux, exposure, noise or local detector response. Exact
arithmetic on rounded specifications conveys no calibration precision.
These are conditional filter combinations, with no per-object coverage
check. The shorter overlap is shared by F125W and F140W and must be
counted only once as a wavelength range.

## Why positions require additional evidence

[Resolved H-alpha maps](https://arxiv.org/abs/1202.1822) show that line
emission can be clumpier than the continuum. [Wuyts et al.](https://arxiv.org/html/1310.5702)
found enhanced line equivalent widths in clumps. A uniform change in
brightness preserves a fixed-footprint centre. A brightening concentrated
on one side can shift it. The same total spectrum can therefore be
consistent with different spatial distributions. The selected
[RUBIES slitlets](https://arxiv.org/html/2409.05948) can constrain line
strengths for targeted light. An integrated slit spectrum cannot fix the
light distribution outside the slit.

The [NIRCam PSF documentation](https://jwst-docs.stsci.edu/jwst-near-infrared-camera/nircam-performance/nircam-point-spread-functions)
describes undersampling at short wavelengths. [WFC3](https://hst-docs.stsci.edu/wfc3ihb/chapter-7-ir-imaging-with-wfc3/7-6-ir-optical-performance)
reports widths before pixelation. Any transfer must include the
wavelength-dependent blur, pixel response, dithers, resampling and
correlated noise of each exposure. Reproduce [3D-HST detection](https://arxiv.org/html/1403.3689#S3.SS2)
with the local inverse-variance weights and filtering. Check support
changes from splitting or merging components. A common translation
cancels for a pair. Spatially varying distortions can remain.

[ASTRODEEP Appendix B](https://arxiv.org/html/2409.00169#A2) gives
matched F160W to F150W coordinate offsets for CEERS and PRIMER-UDS.
[ECOGAL](https://arxiv.org/html/2511.20751) also compared 3D-HST and
Webb positions in UDS for catalogue registration. These provide real
alignment checks. They do not establish simultaneous error coverage
for the combined-image centres of all relevant neighbours, especially
those missing from a matched sample.

## Conditional test for independent measurements

The [checker](../../src/lenser/spectral_transfer.py) verifies proposed
inequalities. Supply a feasible set of nonnegative spatial and spectral
coefficients s, a Webb response A, allowed noiseless measurements
$y=As$ and a Hubble response row h for each target pixel. Enclose
instrument errors jointly, including unsampled emission lines and
discretisation. Do not use the Hubble answer to restrict the scene.
The [tests](../../tests/test_s3_field_passbands.py) are algebra fixtures.
We have no validated response intervals or scene family for either field.

For each latent column j require
$\max_A a^\top A_j\le h_j^-$ and $\min_A b^\top A_j\ge h_j^+$.
Nonnegative s then brackets the target by the minimum of $a^\top y$
and maximum of $b^\top y$ over the measurement box. Choose the
opposite endpoint for a negative coefficient in each extremum.
The result can feed the [D-448 calculation](P6_field_centroid.md).

There is also a direct check for a proposed coordinate interval
$[l,u]$ on one fixed footprint. Let H map s to the filtered Hubble
pixels and x contain their coordinates. Bound the total light strictly
above zero. Verify upper bounds of zero on both
$(l\mathbf{1}-x)^\top Hs$ and $(x-u\mathbf{1})^\top Hs$.
This can preserve cancellations from an unknown common brightness.
Check all admissible component hypotheses and differential registration
before forming pair bounds. Nonlinear processing and feasibility require
separate evidence. Failure of proposed coefficients is inconclusive.

Conversely, if two admissible scenes can produce the same Webb observation
within the joint noise model but their Hubble pair vectors differ by
more than twice a predeclared radius, the triangle inequality rules out
a uniform guarantee at that radius. No such physical pair was established
here. No radius was chosen. The [validation plan](P6_D449_plan.md)
remains in force.
