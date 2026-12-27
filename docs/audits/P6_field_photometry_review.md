# D-437 · Independent verification

A release review found the missing GOODS-N band and the corrected
UDS table before any counts. The project checked the field-specific
headers in the [release manual](https://irsa.ipac.caltech.edu/data/COSMOS/images/3D-HST/3dhst_readme_v4.1.pdf).
The preliminary UDS filename was corrected in f3ed70f. The earlier
configuration produced no result. The checker pins the table list,
release filenames, flux triplet positions, header digests, field
row counts, input hashes and the original magnitude selection.

A separate calculation with vectorized NumPy and Astropy SkyCoord
reproduced each [cumulative cut](../generated/P6_field_photometry.md)
on the original local ASCII files. Sizes, hashes, versions,
coordinate distributions and distinct IDs within each field
agree. A simple ID match across catalogues is unsafe. The same
integer can occur in unrelated fields.

The reviewer inspected preliminary quality flags while checking
feasibility. Treat subsequent flag summaries as exploratory. The
upper bound includes uncertain blends. It is not a set of eligible
independent galaxies. There are no explicit astrometric uncertainty
estimates or optical structural fits in these tables. No holdout
or science images were used.
