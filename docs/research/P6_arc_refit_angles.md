# D-410 · Directional specificity of a regional match

## Plan before computing coverage

In [D-409](P6_arc_refit_radius.md) the allowed circle covered a large
part of some grids. [Fioc](https://arxiv.org/abs/1209.5361) discusses
why positional coincidence alone is incomplete evidence for catalogue
association. Here we have selected simulations and fixed response maps,
with no justified probability distribution for halo directions. The
earlier [annular check](../../scripts/s3_arc_chance.py) considers
positions around a lens. Here center the diagnostic on each search disk.

Recover the original development grid and injection position. Validate
each offset against the earlier distances and both exposure orders
and scenes. Keep the maps and paired height comparisons fixed. Sweep
a reference direction around the disk center at the original injection
offset. The same direction must be used for every endpoint, exposure
and control on a disk. No image is changed. This tests only the
specificity of the spatial rule. The rotated reference need not
represent a physically likely subhalo.

For a peak of radius b and angle φ, the reference of radius a lies
within tolerance t if

    a² + b² − 2ab cos(θ − φ) ≤ t².

Partition the full turn at the boundary angles. Integrate the Boolean
criteria at interval midpoints weighted by angle. Handle constant
distances and tangencies. At the actual position use the original
inclusive test. Verify arc fractions against independent Cartesian
angular sampling with a discrepancy bound from the number of intervals.
Report the geometry for all disks. For each endpoint and their fixed
mean report direction coverage of repeat inside wins, double control
overlap, distinct repeat wins, averaged distinct wins, and repeat
direct and paired wins. Also report the simultaneous event for repeat
distinct and averaged distinct. Keep ties, positivity and the paired
control rule unchanged. Never multiply separate exposure fractions.

A wide interval indicates low directional specificity. A narrow one
does not give a false-positive probability. Do not choose a new
tolerance from this analysis. The scientific priority remains an
image-only method tested against independent no-halo images.

## [Outcome](../generated/P6_arc_refit_angles.md)

Only the Cubic result at 135499/114 has nonzero directional coverage
for a distinct regional match on both fresh pairs. A substantial
arc of alternative directions meets that rule. Its averaged control
and injection choose the same trial, so no direction can also clear
the averaged distinct rule. The simultaneous event has zero coverage
everywhere in this sample. These are nested checks of specificity,
not independent confirmations or a test of random halo locations.

Use the D-407 development inputs with
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python scripts/s3_arc_refit_angles_report.py`.
The coordinate loader checks development ancestors. It does not fit
new galaxy models.
