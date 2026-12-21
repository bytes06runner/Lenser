# D-383 · Matched exposure checks

[Report](../generated/P6_arc_paired_exterior.md) · [Tests](../../tests/test_arc_paired_exterior.py)

The original generator creates separate shot and sky Gaussian draws
from the image key and stream. The producer verifies both saved
exposure digests and exact agreement of the underlying smooth and
injected count columns. The original fit, detector and optics remain
fixed. Only the other image's exterior counts enter the update.
The fitted bank is selected by name. The supplied bank is checked
only for archive continuity.

Review checked signed shifts, half weighting, shared errors,
conditional variance and scoring. Unit tests blank every non-exterior
mate pixel and add a common perturbation. Replayed smooth and
injection responses agree with the baseline. This is fixed-fit
transfer. Nonlinear template refits can change it.

The initial report failed baseline replay. Producer keys ordered
scene before stream while prior ranking keys used stream before
scene. Static review confirmed the bug. The corrected join includes
an explicit conversion, regression coverage of all combinations,
baseline score and winner checks and zero signal on controls. No
measurements changed. A separate calculation directly from the
archives reproduced the gate failure, control increases, direct
variance reductions, signed transfer and shift additivity.

The additional variance breakdown is descriptive and was added
after seeing the results. The original screen is unchanged.
Both anchor orders reuse each exposure. Control maxima are
uncalibrated scores. A rising peak is a failed safeguard here,
without implying an increase in a measured false alarm rate.

As in D-384, the D-383 margin uses the strongest current competitor.
The rival index identifies the fixed variance contrast.
