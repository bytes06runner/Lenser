# Can the galaxy's structure help reveal smaller halos?

## Scope of the survey

This is a focused review of work most directly relevant to extended arcs,
source reconstruction, blind positions and false alarms. It covers primary
papers and preprints found by title, abstract and full-text search through
December 2026. It is not an exhaustive systematic review. Search terms included
source morphology, strong lens substructure, image segmentation, sensitivity
maps, supersampling, angular structure, smooth lens systematics and source
inversion. The [bibliography](P6_joint.bib) records the paper identifiers.
The [earlier comparison](P6_bending.md) explains the starting point.

## Where Lenser fits

[ML4SCI's projects](https://ml4sci.org/gsoc/projects/2026/project_DEEPLENSE.html)
include physics-guided work with real lenses. [DeepLense](https://deeplense.org/research)
works on simulation, discovery, image reconstruction and physical inference.
Its [software catalogue](https://github.com/ML4SCI/DeepLense) includes RealSky
for real source images. Our test asks a narrower question. Given a random
halo position, can a method both flag the image and locate the mass when
the source has structure? The comparison holds location, mass, noise draws
and lens fixed while changing which light model can explain the image.

[CERN's NA64](https://home.cern/science/experiments/na64/) searches for
dark-sector particles with beams. [CAST](https://home.cern/science/experiments/cast/)
searches for solar axions. A gravitational imaging test constrains mass
structure under an assumed model. It cannot identify a particle species,
demonstrate a connection to either experiment or establish CERN affiliation.

## Which evidence changed the design?

| Study | Relevance | Consequence here |
|---|---|---|
| [Vegetti and Koopmans](https://arxiv.org/abs/0805.0201) | Adaptive reconstruction of an extended source and lens perturbations | Test source and lens fitting together. Our compact parametric fit lacks their Bayesian model comparison. |
| [Ephremidze and colleagues](https://arxiv.org/abs/2502.18571) | Changing the source representation removed a possible substructure signal in a cluster lens | Keep a detector control and test false alarms. The cluster example motivates a check in a different setting. |
| [Nightingale and colleagues](https://arxiv.org/abs/2209.10566) and [O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714) | Main lens structure affects which candidates survive | Include angular perturbations and changed slopes in the negatives. |
| [Hughes and colleagues](https://arxiv.org/abs/2403.04349) | Compact bright structure can be useful for image classification | Test whether the gradient of the fitted knots improves position recovery. A classification score alone cannot answer that question. |
| [Minor](https://arxiv.org/abs/2408.11090) | Pixel integration changes the inferred evidence in a real lens | Integrate the brightness and all derivatives over pixels before applying the blur. Test finer sampling before physical inference. |
| [Ostdiek and colleagues](https://arxiv.org/abs/2009.06639) and [Tsang and colleagues](https://arxiv.org/abs/2401.16624) | Segmentation predicts local structure. The latter uses COSMOS sources and finds sensitivity depends on resolution and concentration. | Compare positions and count false alarms per image. Do not rank our rates against results with different halo populations or placement rules. |
| [O'Riordan and colleagues](https://arxiv.org/abs/2211.15679) | The detectable region varies with position | Keep random area placement and all injected images in the denominator. Mass conventions matter. |
| [Campbell and colleagues](https://arxiv.org/abs/2607.02663) | Polar inputs improved simulated detection for their CNN setup | A future learned comparison should match pretraining, effective resolution, centre uncertainty and halo concentrations. The present radial grid alone does not reproduce that study. |
| [Alexander and colleagues](https://arxiv.org/abs/2112.12121) and [Prasha and colleagues](https://arxiv.org/abs/2512.06642) | Domain adaptation and pretraining address representation quality in lensing | Test such encoders on position recovery under transfer before attributing any gain to physical sensitivity. |
| [Nierenberg and colleagues](https://arxiv.org/abs/2604.05237) | A population cutoff inferred from a sample of quasar lenses | The smallest individually located injected mass is a different quantity. |

## Which telescope data can answer the question?

- [HST COSMOS via GalSim](https://zenodo.org/records/3242143) supplies observed
  galaxy images already held locally. A simulated foreground lens gives
  controlled injection truth. The source retains observational blur and
  preprocessing. This tests transfer of morphology.
- [Hubble Frontier Fields](https://archive.stsci.edu/prepds/frontier/) and
  local SLACS images offer real arcs with uncertain foreground structure.
  A cluster requires a different mass model. The local SLACS and Euclid
  sample definitions are in the [data cards](../data_cards.md).
- [Euclid's newer catalogue](https://www.esa.int/fi/media/about-us/directorates/science/euclid/euclid-reveals-the-largest-ever-catalogue-of-strong-cosmic-lenses)
  expands the supply of candidate lenses. Catalogue membership does not
  label the presence, position or mass of a subhalo.
- [Roman commissioning products](https://archive.stsci.edu/blog/2026/12-Dec/roman-release.html)
  are available. The [archive guidance](https://roman-docs.stsci.edu/roman-news-hub/roman-data-access-faq)
  and [Abell field](https://science.nasa.gov/asset/roman/abell-3128/) support
  a separate instrument study. Confirm sky coordinates, quality flags,
  calibration, background covariance and filter-dependent optics before use.
  No Roman science pixels or external catalogues were downloaded for this test.

## Model and decision rule

D-204 adds a free radial power-law correction to the spherical term in the
existing angular fit. With Einstein radius b and slope offset d the radial
deflection is
$\alpha_r=b(r/b)^{-d}$. This approximation leaves the angular terms
unchanged. Bright residual peaks initialise positive exponential knots.
Refit the lens, smooth host and knot positions and amplitudes together.
The control keeps the extra light on the detector. It uses the same bounds,
component allowance and stopping conditions. Actual component counts may differ.

At each candidate location the perturbation of the image is
$-B[\nabla S(\beta)\cdot\alpha_h]$. Here B integrates over the pixel and
applies the point spread function. Use the complete reconstructed source S
in the main method. Compare with a host-only template on the identical fit.
After noise weighting, project both residual and template away from the
fitted Jacobian and take the scalar product with the unit projected template.
Divide by the floored residual scale and take the largest score over positions.
This local approximation ignores active bounds and possible alternative fits.
It supplies a search statistic, with no direct significance interpretation.

The D-201 reference assigns the residual band for each image. Each arm gets
the same count of calibration flags in each band on the same earlier
halo-free images. The score for the whole scan determines a flag. Repeated
views share a lens, and the paired bootstrap samples lenses within slope
assignment. Intervals omit the calibration uncertainty and method selection.

## Transfer and validation

D-205 reuses the earlier instrument model and locked thresholds. Each
galaxy in the local development pool is used at most once in the selected
sample. A smooth version of the same object supplies a matched control.
The sample comes from the [GalSim COSMOS data](https://doi.org/10.5281/zenodo.3242143)
under CC BY 4.0. See the [data card](../data_cards.md) for selection and
attribution. These are processed stamps from an earlier development pool.
The null fit assumes analytic light profiles even for truncated and
interpolated galaxy images. Poor performance on the smooth twins means
the gap cannot be attributed to clumps alone.

D-206 changes the galaxy size, ellipticity, number of knots and their flux
share together. Each group gets a single main-lens slope assignment shared
across both source recipes. The lower-mass injection has the same location,
concentration and truncation in both views. The finer fit is a position
diagnostic only. A new threshold calibration would be needed to turn that
search into a detector.

## Reproduction

Use the revision recorded in each result, a clean checkout and a fresh
output path. The transfer run verifies the local GalSim COSMOS manifest
before reading any stamp. The public replay needs only the saved scores
and truth. It cannot regenerate images or validate telescope calibration.

```sh
.venv/bin/python scripts/verify_bib.py docs/research/P6_joint.bib --online
.venv/bin/python scripts/s3_joint.py results/p6/s3_joint_repeat.json
.venv/bin/python scripts/s3_joint_cosmos.py results/p6/s3_joint_cosmos_repeat.json
.venv/bin/python scripts/s3_joint_stress.py results/p6/s3_joint_stress_repeat.json
.venv/bin/python scripts/s3_joint_report.py
```

## What the tests established

[Joint search results](../generated/P6_joint.md) · [Independent review](../audits/P6_joint_review.md)

![Matched positions, flags and false alarms](../generated/figures/P6_joint.png)

Joint reconstruction recovered larger halos in the analytic clumpy sources.
Most of that advantage was also present when the template used only the
host gradient on the same reconstructed image. The smaller halos failed
the recovery criterion. Increasing integration resolution alone did not
produce a clear location gain. Neither mass transferred to Hubble source
stamps. The simplified twins also failed to show recovery with a quiet
negative companion.

The [simulation-only comparison](../generated/P6_joint_signal.md) measures
how much a halo changes the light along the template nearest its true
position. Compare that to the error in the fitted halo-free model along
the same direction. On Hubble shapes, even their smooth twins, the error
often exceeds the smaller halo signal. Model error can reinforce or cancel
a perturbation and includes noise from fitting the negative. This motivates
testing a more flexible description of the galaxy. The comparison cannot
establish a fundamental mass limit. Reproduce with
`.venv/bin/python scripts/s3_joint_signal.py results/p6/s3_joint_signal_repeat.json`.
