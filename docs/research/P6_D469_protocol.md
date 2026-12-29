# D-469 · Pre-image registration protocol

Use only the [D-468](P6_D468.md) acquisition pair and ESA Gaia DR3.
The owner approved these images and independent reference stars.
No spectra, other scenes, Hubble patches, host knots or lens model.
This is a feasibility screen, separate from any test of the detector.

## Can the field support a held-back check?

Query the [fixed cone](../../data/manifests/d469_reference_v1.yaml)
centred numerically on the last pointing. Count unique source IDs,
cross-check a separate total and retain missing-motion cases in the
denominator. The cone covers both detectors with a wide margin. Its
boundary at catalogue epoch is a scope limit. It cannot exclude
arbitrary pointing errors or stars entering from outside the query.

Use the full sensor rectangle out to the outer pixel edges, even corners
with poor illumination. Also expand each side by ten arcseconds, well
beyond the nominal discrepancy, as a sensitivity test only. Use the
catalogue direction, proper motion and annual parallax at each exposure
midpoint in the header frame. Report both all entries and full-motion
solutions with complete finite positions, parallax and motion. A position
without motion can appear on the map at catalogue epoch only.
Keep negative parallaxes in this screen. No magnitude cut. Even an
unresolved object, a duplicate, a guide star or a star too faint to
detect gets the benefit of the doubt for an optimistic count.

Require separate enclosing triangles of fit and check stars around the
slit centre in each image. This tests interpolation in both directions
rather than trusting a single offset. Search disjoint triples among
common physical stars, assigning the same roles in both frames. Choose
the first feasible ordered pair in ascending numeric source-ID order
before revealing any check positions on the images. No replacements.
This minimum checks geometry only. Also report whether even a shift
fit and a separate check could have distinct stars. Never substitute
that weaker design. Stop if the generous geometry fails.

## Conditions before reading any pixels

Require independently calibrated camera distortion and wavelength
history, the identity of the acquisition and guide references, and
a physical slit transfer to each nod. Exclude those references,
duplicate or non-single candidates and sources lacking usable colour,
motion covariance or independent point-source evidence. Keep all
exclusions in the ledger. Recheck enclosure. Freeze an instrument-based
simultaneous search envelope before access. Accept only unique,
one-to-one unsaturated point sources within that envelope. Misses,
ambiguous assignments, edge truncation or failed checks stop the test.
Fit a similarity transform on corrected pixels with fit stars only.
No clipping, repartition or refit. Lock signed east, north and
cross-slit predictions before revealing the checks. Include full epoch
covariance, frame and spatial correlations, observer motion, colour
refraction, centroid error, residual distortion, rotation, common bias,
flexure, guiding and nod transfer in the simultaneous prediction bounds.

Let T(d) be the fraction of extended component light admitted after
a cross-slit shift d. Require an independent allowed absolute change
epsilon and a calibrated envelope over profiles, seeing, wavelengths
and nods. Use the largest b for which every |d| <= b satisfies
|T(d)-T(0)| <= epsilon throughout that envelope. A sufficient limit
is epsilon/B when the normalized cross-slit light density is bounded
by B. A shift removes and admits strips of width at most |d|. Each
strip has mass at most B|d|, so their absolute difference obeys the
same bound. Check the entire propagated interval against this limit.
No numerical allowance from a stellar width or half-slit. Missing
bounds, unresolved filter history or unbounded transfer stop the route
before pixels. No acquisition fit alone would authorize spectroscopy.
