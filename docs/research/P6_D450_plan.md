# D-450 · What would resolve the remaining spectral ambiguity?

**No empirical run is cleared.** The [D-449 review](P6_field_passbands.md)
identifies the same shorter wavelength interval in both fields. Do
not repeat the half-power calculation, infer missing flux from its
width or relax the [source requirements](P6_D437_plan.md).

## Next discriminating evidence

Look for documented spatially resolved spectra or an independently
validated spatial spectral model across the shorter interval for
extended neighbours. Check whether both sides of each pair and the
surrounding light can be measured. A [NIRSpec integral-field
observation](https://jwst-docs.stsci.edu/jwst-near-infrared-spectrograph/nirspec-instrumentation/nirspec-integral-field-unit)
is an instrument capability. Its presence, selection and suitability
for either field are unverified. A single integrated spectrum need
not tell us which knot carries the line. Distinguish actual releases
from planned filters. Trace any Hubble information used in alignment,
targeting, segmentation and spectrum extraction.

For a future instrument calculation specify detector-specific throughputs,
line profiles and continuum constraints, PSFs, sampling, dither pattern,
local noise weights, projection, registration and a simultaneous error
region. Establish feasible scenes independently. Use the same Webb
constraints for both directions of the test.

- Seek admissible scenes that agree in all those measurements while
  putting the target pair vectors too far apart for a common prediction.
  Require the same correspondence or classify a component ambiguity.
- Alternatively bound the signed centroid inequalities over the entire
  admissible set and all supported footprints. A failed bound leaves
  the question unresolved. Include calibration and discretisation errors.

Require a justified tolerance before interpreting position differences.
No new acquisition or fitting on this evidence alone. Retain the
[reserved validation and error checks](P6_D449_plan.md) for each field,
including faint and missed neighbours. If the necessary evidence is
absent, record the blocker and preserve the detector and sealed holdout.
