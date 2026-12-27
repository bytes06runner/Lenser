# D-439 · Independent verification

An independent reader rechecked the file digests, headers, unique
within-field identifiers, complete joins, coordinate differences
and flag counts. The [reported offsets](../generated/P6_field_positions.md)
agreed. Direct conversion in UDS and conversion via binary32 in
AEGIS reproduced the printed coordinates. This formatting test
originated during review, so it is exploratory. It is separate
from the planned precision envelope. Neither can prove what
software the catalogue team used.

The scientific review checked [3D-HST photometry](https://irsa.ipac.caltech.edu/data/COSMOS/images/3D-HST/3dhst_readme_v4.1.pdf),
[alignment](https://arxiv.org/abs/1403.3689) and
[SExtractor position errors](https://sextractor.readthedocs.io/en/latest/Position.html).
The detection image is shared by the photometry workflow.
CXX_IMAGE, CYY_IMAGE and CXY_IMAGE describe object extent.
No centroid covariance or independent registration calibration
for the candidate galaxies was supplied. The tables cannot
distinguish multiple components of a galaxy from neighbors.
Membership and mask retrieval remain blocked. No inference
about detector performance follows.
