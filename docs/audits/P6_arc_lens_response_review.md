# D-425 · Independent checks

A separate standard-library calculation from the D-420 exposure
files and D-409 geometry reproduced the wins, repeated wins, signed
and absolute effects, and omission checks in the [tables](../generated/P6_arc_lens_response.md).
It used no project imports or new report as input. The prediction
change has a smaller average absolute effect but can change the
nearest winner in either direction. The sign of its nearby margin
effect depends on the path.

Static review confirmed fixed-filter ownership, normalization,
prediction sign, rival competition and averaging. It identified
incomplete reporting for alternative filters and galaxy omissions.
The revised report includes every filter in individual results and
omission counts for the win comparisons. Tests now cover the parent
join, actual tie and control handling, group weighting, stability
and signed response calculations. A second run of the expanded
report reproduced the file byte for byte.

The primary filter depends on the injected fit. The control
residual under that filter can differ from the actual control
score. The two exposure pairs share the clean hidden signal.
This is a mechanism check on previously examined simulations.
