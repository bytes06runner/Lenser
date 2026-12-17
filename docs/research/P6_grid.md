# Does a more flexible source model preserve the halo signal?

[Earlier joint fit](P6_joint.md) · [Template mismatch](../generated/P6_joint_signal.md)

## Reason for this test

The earlier fit made large errors even on smooth versions of the Hubble
galaxy stamps. Its compact exponential components have limited freedom.
[Warren and Dye](https://arxiv.org/abs/astro-ph/0302587) exploit linearity in
source light at fixed lens parameters. [Suyu and colleagues](https://arxiv.org/abs/astro-ph/0601493)
examine how to regularise source inversion. [Vernardos and Koopmans](https://arxiv.org/abs/2202.09378)
show how assumptions about correlations affect the reconstruction of source
and potential structure. These papers motivate a controlled test of the
tradeoff. We use a simple quadratic penalty fixed before evaluation. We
do not select a prior with Bayesian evidence or fit a Gaussian process.
The [additional references](P6_grid.bib) are checked with the repository
bibliography verifier.

## Position score

Start with the nonlinear joint fit of the galaxy and lens in each image.
Weight all pixel quantities by the same estimated standard deviations.
Let Q span the initial fit derivatives retained by the singular value
cutoff. Remove these directions from the residual r, the template t and
the brightness basis A by applying $I-QQ^T$. Denote the resulting quantities
by r, t and A below. A includes the prior scale. For a halo amplitude h,
minimise over the brightness coefficients c

$$
\|r-ht-Ac\|^2+\|c\|^2.
$$

The resulting quadratic has weight matrix
$P=I-A(I+A^TA)^{-1}A^T$. The scan uses
$t^TPr/\sqrt{t^TPt}$ divided by the larger of unity and the root mean square
of Pr. The denominator uses the penalised curvature. Squaring P there
would discard the penalty cost. The code evaluates the small system
without forming an image-sized dense matrix. A unit test compares the
calculation with explicit least squares including the penalty rows.

The additional light has bilinear basis functions on the inferred source
plane. The detector control spans the image with the same number of
coefficients. Both pass through pixel integration and the same optical
blur. Their angular spacings and effective degrees of freedom differ.
Signed corrections can be negative. This is a local nuisance model, not
a physical reconstruction of a nonnegative galaxy. The method keeps the
joint fit's halo templates and rays fixed. It ignores active constraints.
A reduced residual can accompany a loss in sensitivity.

## What is independently tested?

D-205 is spent. Use only its halo-free images for calibration and match
the number of whole-image flags per search method across both views
combined. The baseline keeps the same winning position as D-204 but uses
the new common calibration protocol and local residual scale. Every
current arm uses the same galaxy groups. Exclude all earlier D-205
galaxy IDs and skip duplicates before scoring. The sources still come
from a development pool used elsewhere in the project. This is a
test within a known population. It uses observed Hubble source shapes
and simulated lensing, injections and noise.

The primary comparison is the lower parent mass on the original
COSMOS stamp. Correct localisation requires a flag and a position
near the simulated halo. Smooth twins and larger halos are controls.
All thresholds are fixed before evaluating new galaxies. The paired
bootstrap conditions on the chosen thresholds. No thresholds use
ground-truth positions. The retained template fraction uses the grid
point nearest the true position for diagnosis only.

## Changing the predicted response

[Initial light grid](../generated/P6_grid.md) · [Updated response](../generated/P6_grid_update.md)

D-212 leaves the brightness fit alone. For each trial deflection, the
modified template adds the negative spatial gradient of the fitted
correction dotted into that deflection before integration and blur.
The derivative is piecewise linear in the other coordinate within each
cell. It can jump at cell edges. The code uses the cell selected by the
floor operation. Finite differences check the sign away from those edges.
The extra template term is a partial update. It does not recompute the
foreground model or its unpenalised derivatives. Full nonlinear refitting
could change the answer.

The new evaluation excludes all D-205 calibration galaxies and all D-210
evaluation galaxies. Thresholds for earlier arms are reproduced from the
same calibration images. The new arm has its own threshold at the same
empirical flag count. This is still an exploratory development comparison.

## Reproduction

The simulations require the previously verified COSMOS sample described
in the [data cards](../data_cards.md). Use a clean checkout, the recorded
revision for each run and a fresh output path. The table replays require
only public files. The inputs contain Hubble source shapes under GalSim
COSMOS CC BY 4.0, [dataset and attribution](https://doi.org/10.5281/zenodo.3242143).
No new telescope downloads are required for replay.

```sh
.venv/bin/python scripts/verify_bib.py docs/research/P6_grid.bib --online
.venv/bin/python scripts/s3_grid.py results/p6/s3_grid_repeat.json
.venv/bin/python scripts/s3_grid_update.py results/p6/s3_grid_update_repeat.json
.venv/bin/python scripts/s3_grid_report.py
.venv/bin/python scripts/s3_grid_report.py --update
```

## Reading the comparison

![Positions, detections and false alarms in separate COSMOS samples](../generated/figures/P6_grid.png)

Across both samples the source grid more often pointed close to a larger
halo than the joint fit alone. Few of those positions cleared the cutoff.
The update did not establish a further gain. Neither grid reliably
recovered smaller halos. The detector control fits the background well
while leaving very little of the halo template. Residual size alone
would therefore be a poor way to choose the next method.

The [independent review](../audits/P6_grid_review.md) covers pairing,
the sign of the response and the limitations of the comparison. Recreate
the plot with `scripts/s3_grid_figure.py` and a fresh PNG output path.

For the next development test, fit nonnegative source light with a
smoothness penalty and refit the lens under both the no-halo model and
the candidate halo model. Compare the change in penalised fit at a
nonnegative halo amplitude. Match the search area and number of trial
positions. Check active bounds, failures and sensitivity to the source
penalty. Calibrate on separate halo-free groups and compare on new
galaxies before scaling up. The score needs empirical calibration because
the position is unknown and the null lies on an amplitude boundary.
