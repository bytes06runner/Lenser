# Which lensing predictions deserve review?

Development evidence log, 2026-12-16. Read these comparisons as exploratory tests
on simulated triplets. They use no sealed evaluation images and no Roman pixels.

## What DeepLense does and where Lenser fits

[DeepLense](https://deeplense.org/research) works on simulation, finding lenses,
reconstructing images and inferring physical properties. Transfer to observations
is one of its stated concerns. The [ML4SCI project list](https://ml4sci.org/gsoc/projects/2026/project_DEEPLENSE.html)
includes physics-guided learning on observed lenses. A useful contribution would
be an evaluator that a researcher can run on predictions from more than one model.
It should accept grouped predictions and report how many mistakes remain when
only a fixed share of the images can receive human review. The public replay
below is an example of inspectable outputs. We have no common held benchmark
with external methods that would support a ranking across projects.

## Evidence that changed the tests

The bibliography for this note is [P6_source_light.bib](P6_source_light.bib).
Verify it with `.venv/bin/python scripts/verify_bib.py docs/research/P6_source_light.bib --online`.

| Primary source | What it tested | Limitation | Decision here |
|---|---|---|---|
| [O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714) | Lens angular structure can resemble substructure | Its detection threshold depends on its simulations | Include angular negatives with no clumps added to the mass |
| [Paugnat and Gilman](https://arxiv.org/abs/2502.03530) | Circular and elliptical departures from an elliptical mass profile behave differently | Quasar flux ratios differ from extended arc classification | Reserve the elliptical formulation for independent evaluation groups |
| [Warren and Dye](https://arxiv.org/abs/astro-ph/0302587) | With a fixed deflection map, source brightness enters the imaging problem linearly | Our small positive basis is a restricted approximation to a source inversion | Fit nonnegative amplitudes with the lens fixed and compare with detector additions |
| [WFC3 IR optical performance](https://hst-docs.stsci.edu/wfc3ihb/chapter-7-ir-imaging-with-wfc3/7-6-ir-optical-performance) | Optical resolution before detector sampling | A Gaussian on the simulated grid omits the true optics | Broaden the later simulated blur and compare rendering resolutions |

## What the experiments measure

D-182 compares ways to order an existing classifier's predictions for review.
A change in which true classes survive can lower error even if the classifier gives
every image the same answer. The coverage guard caught exactly this problem.
The compact-halo diagnostic uses a single truncated NFW perturbation placed near
the brightest smooth image pixel. This location-biased diagnostic says nothing
about survey completeness. Its parent mass is defined before truncation.

D-184 changes the decision itself. It compares a fitted readout of the student's
scores with readouts from approximate lens and source fits. Source brightness is
matched before lensing. Lens magnification can change total detected light. The
blur intervention changes the true lens image while the reported blur stays fixed.
The nominal and blurred images used unusually sharp optics. The fit measurements
were useful but adding network scores had no established benefit. The clumpy-source
recall failure rules out selecting the combined method.

D-185 changes the Gaussian optics and sampling, renders independent groups and drops
the student. A flexible main-lens fit predicts a smooth image. We map positive
residual peaks back to the source, add compact brightness components and project
them through the same model. Nonnegative least squares estimates their amplitudes
with the base lens and smooth source fixed. The score reports remaining mismatch
and improvement. Searching and fitting the same pixels can absorb genuine lens
signals or noise. Neither score is a significance. Paired coarse renders test
sensitivity to sampling, not numerical convergence. D-187 reuses the D-185 groups
to test extra light components placed on the detector directly. It is post hoc.

All intervals resample whole independent scenes, holding trained rules fixed.
They omit training variability and the search across approaches. Results apply
to a controlled source recipe and the smooth, point-mass population and toy vortex
classes. These labels do not identify dark matter in observed images.

## Roman instrument check

[STScI commissioning documentation](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/image-mosaics-datasets)
and the [MAST release](https://archive.stsci.edu/blog/2026/12-Dec/roman-release.html)
support a metadata search. The [public WFI product list](https://mast.stsci.edu/search/roman/api/v0.1/list_products?dataset_ids=r0106101001001007001_0001_wfi11_f146)
lists `r0106101001001007001_0001_wfi11_f146_cal.asdf` for the field. It is a candidate
only. The [annotated lens](https://science.nasa.gov/asset/roman/searching-for-dark-matter-in-galaxy-cluster-abell-3128/)
has a display location. Field coordinates cannot substitute for the arc position.
Obtain independent astrometry, check the calibrated world-coordinate transform,
quality flags and footprint, then obtain approval for the exact science download.

No science product was acquired. `lenser.roman_background.compare_l2_background`
checks supplied masked patches for matching units, filter and sampling. Before
using it, record the product, calibration, footprint, patch limits, source masks,
coverage and uncertainty map. Compare several independent blank regions and use
separate stars or a matched optical model for blur. Keep any noise-model tuning
patches separate from checks. Do not assign a dark matter label to the arc or sky.

## Reproduction

For the public check install Lenser and run `python scripts/s3_review_replay.py`.
It checks classification decisions from saved arrays without checkpoints.
For scientific reruns use the matching recorded commit, simulator and model extras,
the verified private student and reference outputs at the script paths. Use fresh
output paths. The detector control requires the original source record. Each script
refuses a dirty run or existing output.

```sh
.venv/bin/python scripts/s3_hst_gate.py results/p6/s3_hst_gate_repeat.json
.venv/bin/python scripts/s3_hst_readout.py results/p6/s3_hst_readout_repeat.json
.venv/bin/python scripts/s3_source_light.py results/p6/s3_source_light_repeat.json
.venv/bin/python scripts/s3_detector_control.py results/p6/s3_detector_control_repeat.json
```

## Interpretation and next comparison

The extra source model improved clumpy-source classification against the signed
peak baseline but missed the probability and vortex-recall screens. The direct
detector control left the paired accuracy difference compatible with zero.
Lens magnification changes apparent patch sizes and can create multiple images
of the same patch. The smallest component is finer than the fitting subpixel grid.
The control cannot distinguish all these effects. The public replay rebuilds its
paired accuracy intervals from the stored classifier weights and per-group features.

Next, check convergence of the fitting grid itself and compare with a size-matched
detector basis. A more discriminating experiment would find candidate source knots
in one arc, then predict their light in a disjoint counterimage. Choose the masks
from a blind image fit and propagate the optical blur at the mask boundaries. Use
new scenes with varied source profiles. Include line-of-sight-only controls and
extended subhaloes separately from the point-mass populations. Before scaling
training, require a held improvement over a matched comparator without sacrificing
vortex recall or confidence quality.
