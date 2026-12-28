# D-460 · Catalogue position checks

The [plan](../research/P6_counterimage.md) was committed at `b9edd09`
before model fitting. [Output](../generated/P6_counterimage.md) from
`99130bd`. This is a local implementation check. No independent labels,
independent validation population or external review are claimed.

- [Tests](../../tests/test_counterimage.py) check deflection against the
  major-axis potential implementation in lenstronomy, and forward roots
  against a two-coordinate nonlinear solve from multiple starts.
  Synthetic examples are software tests only.
- The elliptical potential has positive shape matrix Q. With S the
  trace-free shear and f the flat-cosmology distance ratio, the mapping
  is `β = (I − fS)x − fb Qx / sqrt(core² + xᵀQx)`. The shape is in the
  potential, not the surface density. The fitted strength is for unit
  distance ratio. Offsets use east and north in arcseconds.
- Transform I − fS to the identity and diagonalize Q in that metric.
  On putting t equal to the square-root denominator, the scalar equation
  is `core²/t² + Σ λⱼ β′ⱼ²/(t − fbλⱼ)² = 1`. Between poles the left
  side is convex. Search both sides of the minimum and the exterior
  branch. Check all roots by back-projection. Fail on unresolved axes,
  caustics, or ambiguous anchors.
- Each training fold excludes the whole held redshift block. The
  solver sees only the anchor coordinate and redshift at prediction.
  The report checks the committed archive against Git, recomputes the
  hierarchy and verifies decisions. Prior knowledge of multiplicity and
  catalogue selection makes this a conditional diagnostic. All folds
  share a cluster. Treat missing labels, field edges and faint central
  images as limitations of the set score.
- Both preservation checks failed. No detector claim. The follow-up
  changes the objective instead of selecting a threshold from this run.

## Replay

In a clean worktree at `99130bd` with the local project environment,
retrieve the public table at the [manifest URL](../../data/manifests/d460_macs1206.json)
to `data/raw/d460/mc1206_all.tsv`. The response header contains a
timestamp. The script requires the pinned table-body hash and records
the full local digest. Run `.venv/bin/python scripts/s3_counterimage.py`.
Existing result paths are refused. In the current checkout use
`.venv/bin/python scripts/s3_counterimage_report.py | diff -u docs/generated/P6_counterimage.md -`
for archive verification without acquisition.
