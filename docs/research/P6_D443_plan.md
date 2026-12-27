# D-443 · Is the overlap supported by more than one frame?

Use the frozen [D-442 periods](P6_field_epochs.md), parent roster,
individual sky footprints and margins. No acquisition or fitting.
[Koekemoer et al.](https://doi.org/10.1088/0067-0049/197/2/36)
describe CANDELS dithers, persistence and detector defects. A centre
near an edge or supported by only one frame is vulnerable to a
single rejection. Assess this before designing calibration.

For each period and band require at least two distinct exposure
roots covering the centre at the specified margin. Require both
periods and the same block. Report single-band and joint-band
counts, their union without duplicates, and support where one
visit per period supplies both frames in both filters. This last
test avoids relying on neighboring pointings. Do not choose a
margin or filter from the results. Keep the original requirement.
For joint support report exposure-time balance between periods
by band using all frames within a block. Describe each block
separately. Durations are not inverse variances. Missing counts
or inconsistent metadata must stop the run.

If even the two-frame opportunity in either band at zero margin
falls short, stop this route. Otherwise assess calibration support
against the external visit records before proposing pixel work.
Never transfer infrared repeatability to optical morphology without
validation. No source admission, threshold changes, sealed data
or training.
