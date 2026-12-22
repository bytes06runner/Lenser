# D-412 · Audit of competitor changes

A separate reviewer independently calculated the fixed and moving
margin changes from the D-411 archives before receiving the generated
report. No project imports or sealed inputs were used. The independent
calculation reproduced the joint trial values and confirmed the
nearby sign reversal when competition is reopened. It also found
that dropping a galaxy can change the sign of the paired fixed gain.

The [analysis](../generated/P6_arc_lens_rivals.md) verifies the margin
identity in both directions. Unit tests cover a rival switching to
or from zero, tied locations, ties with zero, an unchanged rival,
nonfinite inputs and unequal counts per galaxy. The real comparisons
have no tied rivals. The control and injected maps use their own
fitted filters. Their difference cannot isolate lens parameters.

These checks reuse the same selected development disks. There was
no refitting, threshold calibration, model selection or validation
against independent galaxies.

The final row-by-row comparison matched every displayed value,
including the split between position changes and zero crossings,
omission summaries, offsets, controls and both switching penalties.
