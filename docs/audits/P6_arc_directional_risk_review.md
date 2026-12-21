# D-371 · Opposite-exposure review

[Protocol](../research/P6_arc_directional_risk.md) · [Tables](../generated/P6_arc_directional_risk.md)

The design review flagged historical site selection, shared filter
amplitude and the distinction between opposite and native held noise.
The protocol added the fixed-filter measurement reference and scaled
ranking. Both streams helped choose these development sites.

An early filename collided with D-243. The output guard refused to
write. Its original script and result were verified unchanged against
the starting commit. D-371 uses a separate path. Static review and the
first replay on that path caught an incorrect assumption that D-366
stored bias by bank. The corrected check projects the disk-level
residual from common pixel units. Failed attempts produced no results.
A fixture now uses the archive layout and rejects the wrong stream.

The independent archive check used its own rank calculations. It
confirmed parent hashes, stream and control identities, directional
quantities, galaxy summaries, omission decisions and the mixed result.
An independent raw replay of the first sorted disk covered both
orders and every noncentral offset. It used the existing fit helper
and separate triangular solves without importing the D-371 scripts.
The full-image hashes, crops, stream keys, masks, covariance blocks,
opposite held noise, D-366 cells and original scores agreed within
numerical precision. Only that disk received an independent raw replay.

Unit tests independently recover conditional moments by enumerating
noise signs on a small fixture. Other tests cover disjoint masks,
a zero contrast, exact ties, undefined ranks, averaging and sensitivity
to dropping a disk. No offset is counted as an independent galaxy.
No new holdout or localization result is implied.
