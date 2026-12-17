# What predicts an image and what predicts a simulator label?

[Generated evidence tables](../generated/P6_bending.md) · [Background and earlier controls](P6_source_light.md)

## Scientific question

We asked whether matching residual patterns to the predicted change in light
from a mass perturbation improves a classifier when background galaxies have
bright knots. It did, within the original development recipe and in a fresh
repeat with the same weights. The improvement did not survive every change
to the main lens. A separate search for an extended halo improved on smooth sources after
adjusting for the primary lens and leftover image structure. It still
struggled on clumpy sources.
These outcomes answer different questions.

## Evidence log · 2026-12-16

- [Tessore](https://arxiv.org/abs/1611.05452) describes the information in the mapping
  between extended images. D-188 checks whether proposed extra source light
  predicts measured pixels on the opposite side. The split is a proxy for a
  counterimage. Proximity of traced rays does not establish conjugacy. The
  poor prediction and frequent parameter bounds rule out a positive conclusion.
- [Auger and collaborators](https://arxiv.org/abs/1007.2880) measured scatter in
  density slopes for the SLACS population. D-190 varies the primary density
  slope around an isothermal model. The choices are stress conditions. They
  do not sample the observed population. The retained angular perturbations
  remain isothermal even where the elliptical power law changes.
- [O'Riordan and collaborators](https://arxiv.org/abs/2211.15679) studied location-dependent
  sensitivity. D-191 tests a blind position scan on extended halo injections near
  a bright pixel. The experiment does not reproduce their mass definition,
  selection or telescope. A positive flag away from the injection is insufficient.
- [O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714) studied false detections
  from angular structure. Use angular negatives for all scan thresholds.
  D-191 additionally varies source morphology, which exposes a failure hidden
  by the pooled calibration rate.

## How to read the experiments

**D-189.** Start with the unrestricted development classifier using the image
fit measurements of D-185. For each additional template take the directional
derivative of the source brightness with respect to the lens deflection,
integrate over pixels, blur once and divide by the same estimated noise used
for fitting. Project these templates and the residual away from the local
smooth-model Jacobian. Use their cosines as features. A high score identifies
a resemblance, not a significant mass. The projection ignores active bounds
and the subsequently added knot basis. The radial control remains competitive.
Rotating the vectors leaves their magnitudes unchanged but alters their
alignment with the source gradient and the nuisance subspace.

**D-190.** Use the stored weights unchanged on fresh scenes, keeping the same
underlying random numbers when changing the source or mass profile. The
bending rule improved accuracy on the original clumpy recipe. An isothermal
assumption can turn a steeper smooth lens into a false vortex. Separate slope
rows are essential because good vortex recall can reflect a preference for
predicting that class. Confidence intervals in D-190 resample paired scenes
without fixing the slope mixture.

![Classification changes and false flags by density slope](../generated/figures/P6_profile.png)

**D-191.** The original classification experiment uses concentrated point
masses and a toy line. The blind binary test instead injects one extended,
truncated NFW halo. Its location is relative to the brightest pixel of each
source version, so it can change between source conditions. The same noise
draws are used for the negative and injections within a group. Fit the
calibration cutoff using maxima across the entire grid on circular negatives.
The primary lens is still isothermal. Elliptical negatives and injections
then test transfer. The source-control version projects out signed brightness
directions. These can absorb halo signal. The larger injections on smooth
sources were missed despite broad grid access. Pooled cutoffs had different
false-alarm rates for different galaxies. Wilson intervals in the record
condition on the estimated thresholds. No result here is a survey detection.

**D-192.** Treat D-190 as spent and train on it. Evaluate new groups without
using their labels to choose a model. Preserve the slope mixture in paired
bootstrap draws. The paired stability penalty improved probability quality
relative to the original while failing the joint screen. There was no clear
accuracy gain over matched augmentation. Keep the D-189 reference for
development. No selection, preregistration or model freeze follows.

## Searching without knowing where the halo is

[Verified counts, paired gains and controls](../generated/P6_scan.md)

**D-194.** Remove the local response to a change in the main lens density
slope from both the residual and each candidate template. This approximates
a spherical perturbation at fixed Einstein radius. The full elliptical lens
has more freedom. Divide each image's maximum by the remaining noise-weighted
root mean square, floored at unity. The division can change a flag. It cannot
move the maximum. The combination improved localisation at the larger parent
mass, mainly on smooth sources. The lower mass remains difficult.

**D-196.** Freeze those thresholds and ask whether the position itself carries
information. An injection near an arc gives a brightness guess an advantage.
The alternative draws a position uniformly by area in a ring and uses that
same sky position across matched views. Concentration, truncation and the
random noise draws stay paired. The peak placement uses each view's own
brightest noiseless pixel. The brightness guess uses the observed injected
image. The negative-twin guess uses the search maximum on the matched halo-free
image, available only in simulation. Both guesses inherit the search flags.
They isolate localisation and cannot establish which detector is best.

![Blind search, matched brightness locations and negative flags](../generated/figures/P6_placement.png)

The advantage over the brightness guess persists on smooth sources with
random placement. On clumpy sources it largely disappears. A row with no
observed successes can have a collapsed paired bootstrap interval. That
does not establish equivalence. Rows share lenses and the placements share
a negative. Marginal Wilson intervals appear in the figure. For differences
use the group-paired intervals in the table.

All masses in these scans refer to the parent NFW spherical overdensity
mass before truncation. These are injected single halos in the lens plane.
The Gaussian blur, analytic sources and matched noise do not describe a
calibrated Roman observation. A subsequent test needs different source
morphologies, instrument responses and structure along the line of sight.

## Scope and reproduction

All comparisons here are exploratory. Repeated development tests have no
family-wide error guarantee. Intervals condition on estimated models and the
simulation recipe. Neither individual galaxy detections nor a comparison with
other projects follows from these results. No sealed data or external
observations were used.

Run `.venv/bin/python scripts/s3_evidence.py` to reconstruct the classification
tables on CPU from public records. To repeat the scientific calculations,
install the simulator and model extras in the documented environment and
use each record's code revision with the earlier public result files. Run
with a fresh output path and a clean checkout. Reruns do not replace parents.

```sh
.venv/bin/python scripts/s3_cross_arc.py results/p6/s3_cross_arc_repeat.json
.venv/bin/python scripts/s3_bending.py results/p6/s3_bending_repeat.json
.venv/bin/python scripts/s3_profile.py results/p6/s3_profile_repeat.json
.venv/bin/python scripts/s3_halo_scan.py results/p6/s3_halo_scan_repeat.json
.venv/bin/python scripts/s3_invariance.py results/p6/s3_invariance_repeat.json
.venv/bin/python scripts/s3_scan_control.py results/p6/s3_scan_control_repeat.json
.venv/bin/python scripts/s3_placement.py results/p6/s3_placement_repeat.json
.venv/bin/python scripts/s3_scan_evidence.py
.venv/bin/python scripts/s3_profile_figure.py profile_repeat.png
.venv/bin/python scripts/s3_scan_figure.py placement_repeat.png
.venv/bin/python scripts/verify_bib.py docs/research/P6_source_light.bib --online
```

## Which misses can a cutoff repair?

[Earlier calibration and position ceilings](../generated/P6_residual.md)

D-199 treats the winning location as fixed. If it lies far from the injected
position, changing a flag cannot repair that error. For the rest, a stricter
or looser cut might matter. Use the ratio of the unscaled and scaled maxima
to recover the floored residual scatter. This works because each image uses
a single positive divisor across positions. Choose the cutoff separately
for each image, including each injection. The underlying source class
is unavailable to the rule.

On new smooth sources many correct positions cleared the new cutoff.
The same rule frequently flagged images with a different primary slope
even without an injected halo. The screen failed. On clumpy sources
the best position was usually wrong before applying any cutoff. A change
in score calibration alone cannot repair that part of the failure.

## Recalibrating on harder negatives

[Matched calibration and twin counts](../generated/P6_matched.md) · [Independent review](../audits/P6_bending_review.md)

D-201 treats D-199 as spent. It takes only the earlier negative scores
for calibration. Within each residual band, choose the strictest empirical
cutoff required by any populated source and slope condition. Empty and
sparsely populated bands limit this procedure. At prediction time each image
chooses its band from the fit alone. Compare with a common cutoff calibrated
to the same total count of false alarms. Both are fixed before rendering
the next groups. The earlier split has a different calibration library and
allowance. Its comparison measures the combined change.

![Correct locations for each mass alongside false flags](../generated/figures/P6_matched.png)

The new split passed the development screen. Relative to the common cutoff
it located more of the larger halos on smooth sources. Relative to the
earlier split it traded some correct locations for fewer false flags.
A post hoc check asks how many successes also have a quiet negative twin.
The table shows why the reduction in false alarms should not be read as
a similar gain in clean recoveries. The lower mass and clumpy sources
remain unresolved. Calibration and evaluation use the same simulated
family of lens shapes. The sample is small and the selection of this
procedure reflects earlier development work.

### Reproduction of the cutoff experiments

Use a fresh output path for each simulation. The reporting commands read
the archived records. Changing a repeat output cannot change the report.

```sh
.venv/bin/python scripts/s3_residual_cuts.py results/p6/s3_residual_cuts_repeat.json
.venv/bin/python scripts/s3_matched_cuts.py results/p6/s3_matched_cuts_repeat.json
.venv/bin/python scripts/s3_residual_report.py
.venv/bin/python scripts/s3_matched_report.py
.venv/bin/python scripts/s3_matched_figure.py matched_repeat.png
```

### Next test

Keep the D-201 rules fixed as references. On a fresh development split,
compare the current position estimator with a joint fit of source light
and lens deflection. Include an equally flexible detector-light control.
The primary question is whether the winning location becomes more accurate
on clumpy sources before any cut. Then test correct flags with matched
negative budgets and preserve the smooth-source results. Separate realistic
galaxy morphology, optical blur and additional mass along the line of sight.
No survey interpretation follows from these simulations alone.
