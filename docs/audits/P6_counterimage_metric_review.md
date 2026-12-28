# D-461 · Check the change in the fitting objective

The [plan](../research/P6_counterimage_metric.md) was committed at
`955a61b`. The [runner](../../scripts/s3_counterimage_metric.py) at
`269ba86` produced the [archive](../../results/p6/s3_counterimage_metric_v1.json)
pinned by `eb74adc`. Local checks only. No external review or new labels.

## What stayed fixed

The fit uses the local response of the lens equation to small changes
in image position. The final score still uses the nonlinear forward
solver. [Tests](../../tests/test_counterimage.py) compare the Jacobian
with central differences and the joint displacement with a direct
inverse-matrix calculation away from singularities. They check that
reordering the images leaves the result unchanged after reordering
back, and that rank loss stops the solve.

The [report](../../scripts/s3_counterimage_metric_report.py) reads both
Git-pinned files, checks their producing commits and rebuilds summaries
from the saved attempts. The paired comparison checks block membership,
the distance penalty, anchor order and target counts. The run also
checked the source ledger and the same input table. At `41cbcc6` the
replay path allowed refreshed query timestamps while retaining the
exact table-body hash and recording the local file hash. No fit was
replaced. To check the archives without acquiring the catalogue, run

```sh
.venv/bin/python scripts/s3_counterimage_report.py | diff -u docs/generated/P6_counterimage.md -
.venv/bin/python scripts/s3_counterimage_metric_report.py | diff -u docs/generated/P6_counterimage_metric.md -
```

## Decision

[Stop this branch](../generated/P6_counterimage_metric.md). At fixed
oval geometry with external shear, the change recovered some close
matches but increased mean set error and unmatched predictions. The
round baseline still had the highest weighted close-match rate.
Raw hit totals count repeated directions through the same systems.
The fits reached parameter limits throughout. Large offsets can also
invalidate the local approximation. This comparison cannot isolate
which limitation caused the errors. A predicted image absent from
the catalogue need not be a physical false alarm.

Keep the detector fixed. None of these positions can count as fresh
galaxies in the independent test.
