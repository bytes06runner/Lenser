# D-438 · Independent verification

A separate recomputation used Astropy SkyCoord and the second
nearest entry in each full catalogue. It reproduced the
[spacing and cap distances](../generated/P6_field_ambiguity.md),
all row counts, bitwise warnings, exact flag histograms, repeated
numeric identifiers and SHA-256 digests of the namespaced rosters.
Both original files and their header checksums matched. Neighbors
outside the bright subset were retained in the comparison. Tests
also cover exact coordinate ties and the longitude boundary.

A separate literature check compared the [3D-HST manual](https://irsa.ipac.caltech.edu/data/COSMOS/images/3D-HST/3dhst_readme_v4.1.pdf),
[alignment procedure](https://arxiv.org/abs/1403.3689) and
[extraction flags](https://sextractor.readthedocs.io/en/latest/Flagging.html).
A registration statistic for alignment objects does not give
source-specific position errors. Shape ellipses measure extent
and cannot replace uncertainty ellipses or cutout masks. A
deblended detection is ambiguous without additional evidence.

The arithmetic passed. The identity gate remains closed. Prior
inspection of the flags makes the quality comparison exploratory.
No matching threshold, physical membership, new detector result
or independent efficacy claim follows. No holdout or images used.
