# D-460 · Can a smooth cluster model predict the other images?

**Exploratory public-catalogue experiment.** The owner permits work with
published measurements as supplied, without outreach. This is a
different question from [D-459](P6_D459_director.md). No group enters
the independent roster. Keep v3 sealed. No retired simulations or
science pixels. Public image endpoints timed out or returned errors.
The new input is the [Richard et al. catalogue](https://doi.org/10.26093/cds/vizier.36460083)
for MACS J1206.2−0847. Membership, redshifts and positions are catalogue
hypotheses partly informed by lens models. [Source procedure](https://arxiv.org/html/2009.09784#S3.SS5).
The raw schema, labels and redshift inconsistencies were inspected
before this plan. Model scores were not.

## Fix the question before fitting

Changing a lens from circular to elongated might bring multiple images
of one galaxy into alignment. Tidal shear can mimic part of the same
shape change. [Caminha et al.](https://arxiv.org/pdf/1707.00690#page=8)
model this cluster with additional mass components and member galaxies.
We ask a narrower question with a simpler model. Compare a softened
circular potential plus shear with an elliptical potential plus shear.
Run the elliptical model without shear as a diagnostic. Use the
[CLASH-VLT centre and redshift](https://arxiv.org/pdf/2508.05195#page=4).
Fix all bounds and decisions in the [config](../../configs/p6_s3_counterimage_v1.yaml).
No tuning on results.

- Keep every row with a multiple-image tag in the attempt ledger. Reject
  a whole system on duplicate image labels or discrepant redshifts.
  Exclude low-confidence rows and require multiple remaining background
  entries. Do not correct or guess catalogue mistakes. Group systems
  transitively by adjacent median redshift gap divided by one plus
  the lower redshift, using the configured threshold. This deliberately
  keeps potential same-redshift knots together. All observations share
  one cluster. Blocks do not establish statistical independence.
- Fit on all other blocks. East and north offsets in the local tangent
  frame. Minimize mean squared scatter of back-projected positions
  within system, weighting systems equally. Use a shared source redshift
  per training system. The source-plane objective can favour excessive
  focusing. Bound the core and mass scale, report active constraints
  and judge predictions **in the image plane**.
- For each held system rotate the anchor through every retained image.
  Give the predictor only its position and its measured redshift. Find
  all other roots of the lens equation. Never supply the number, positions
  or redshifts of the remaining images. This is conditional prediction
  in known multiple systems. Missing catalogue images and demagnified
  central images can produce penalties even for valid physical roots.
- Primary loss is order-one optimal subpattern assignment
  ([metric background](https://arxiv.org/abs/2306.14380)). Match predicted
  to remaining catalogue positions one to one. Clip distances at the
  median training radius and charge the same for every unmatched entry.
  Divide by the larger set size. No predicted companion costs the full
  cap. Also report the maximum one-to-one matches within the configured
  angular radius and unmatched prediction counts. Failures incur full
  loss and zero hits. Average anchors within system, systems within
  block, then blocks equally. Keep every direction and fold.
- For a promising result require the configured primary reduction versus
  circular plus shear, lower loss in a strict majority of blocks, positive
  gain after every single block omission from the summary, no decline
  in matched fraction, no increase in unmatched predictions per anchor,
  and no fitting or root failures. Report bound hits as a stability
  warning. This screen has no inferential or promotion authority.
  No change to the approved independent geometry or blind detection
  tests. A result on cluster positions cannot establish improved
  detection of small dark matter haloes in galaxy lenses.
