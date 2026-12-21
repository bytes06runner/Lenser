# D-372 · Do reconstruction errors point the same way across fits?

[Question from D-371](P6_arc_directional_risk.md) · [Geometry and source checks](P6_arc_fit_noise.md)

## Motivation

[O'Riordan and Vegetti](https://arxiv.org/abs/2310.10714) show how lens
structure can mimic subhalos. [Ephremidze et al.](https://arxiv.org/abs/2502.18571)
find that a convincing substructure candidate depends on the source
model in a cluster lens. [Tagore and Keeton](https://arxiv.org/abs/1408.6297)
study statistical and systematic errors in source reconstruction.
A persistent pattern across noise draws can therefore be misleading.
Our exposures share simulated light and optics. They are neither
different observing bands nor independent galaxies.

## Fixed analysis

Use only the D-366, D-367 and D-371 archives. Retain every D-307
control disk and ordered offset. These sites were selected using both
streams. For each native bank i hold the entire filter fixed. In D-367
use the joint mean-input residuals in `banks[i].native_bias` for both
fits. The duplicate anchor copies must agree. Count them once. Do not
use the light-only residuals or switch banks with fits. Check the
matching projection against D-371 and replay the D-366 crossed cell
with exterior noise, restoring opposite held noise separately.

Let x be the native fit's signed projection and y the other fit's
projection in the same bank. Neither includes a new noise draw or a
template cost. Partition the vectors into m = (x+y)/2 and d = (x−y)/2.
Check the following identities pointwise before averaging.

- (x²+y²)/2 = m²+d² and xy = m²−d².
- A full hypothetical subtraction leaves (x−y)² = 4d².
- Its gain over x² is 2xy−y². The wrong sign gives (x+y)² = 4m².

Use mean products over offsets, then equal weight per disk in each
galaxy. Keep the banks separate. Report uncentered cosine, magnitude
ratio, signed agreement and disagreement fractions, and zero or tied
directions. Zero components stay in every average. Use the D-366
comparison tolerance of 100 times double precision epsilon times the
largest of unity and the absolute compared values. Call a direction
tied if either component ties zero. Cosine and ratios use aggregated
moments and are undefined at a zero denominator. No imputation.

For each bank add the D-371 fresh held plus propagated exterior noise
N to both native and remaining squared bias. Subtracting a deterministic
simulator quantity leaves this conditional noise unchanged. It does
not describe subtracting another noisy image. Report signs of the mean
product and gain separately, including every single-disk omission.
Consistent direction requires a strictly positive mean product for
every galaxy and bank, retained after every omission. Useful full
transfer additionally requires strictly lower squared bias throughout.
Undefined norms, ties or disagreements block a pass. Show individual
disk exceptions even when galaxy means agree. Reject missing or
misordered records and nonfinite data. Do not pool offsets for inference.

If transfer passes, investigate signed signal preservation using paired
injections before any image-only proposal. If it fails, keep the
detector fixed and distinguish direction and magnitude failures. Do
not fit a scale or select favorable disks. These are truth-assisted
diagnostics, never a detector or evidence of localization.

## Interpretation

[All results](../generated/P6_arc_bias_transfer.md) · [Independent checks](../audits/P6_arc_bias_transfer_review.md)

The vectors align positively for each disk and in both banks.
Some individual offsets have opposite signs. Full transfer reduced
squared mismatch for each galaxy mean under either bank, including
the omission checks. The disk exception has positive alignment but
insufficient overlap relative to the size of the subtraction. Its
conditional risk increases. The wrong sign increases the mismatch.

This is a reason to check signal preservation. It does not show how
to estimate the error in an observed image. A real halo would also
repeat. Do not subtract exposures. Before any image-only proposal,
compare the recurring pattern with archived signed injection responses
in the same trial coordinates and retain every control and failure.

## Reproduction

Use the [thread settings](../HANDOFF.md). To regenerate, use a clean
checkout at 2dee4f4 with the result absent. To reproduce the report
use 1020963 or later with the result present. Full Git history is
needed for the parent checks. No images or model weights are needed.

```sh
.venv/bin/python scripts/s3_arc_bias_transfer.py
.venv/bin/python scripts/s3_arc_bias_transfer.py --report
```
