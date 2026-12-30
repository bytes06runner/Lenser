# D-471 · Independent readiness review

**Evidence integrity PASS. CPU/GPU parity FAIL. Full training BLOCKED.**
[Registered scope](../research/P6_D471_readiness.md) ·
[Device result and timings](../generated/P6_D471_readiness.md) ·
[Private version](https://www.kaggle.com/code/srijeetbanerjee/lenser-d471-readiness-v1/versions/1)

## Before submission

Separate numerical, resource and provenance reviews checked the fixed
policy. Before registration reviewers caught an input below the frozen
initialization floor, a diagonal projection benchmark, missing sparse
hashes, omitted transfer timing and an incomplete independent reference.
The registered implementation uses deterministic ramps, coupled sparse
columns, factorization and blocked solves, full array commitments,
separate transfers and independently differentiated double precision
losses. Preallocated repeats would still be disposable first steps.

The private wrapper installs hash-locked packages in its monitored
temporary workspace. Its runtime deadline includes time since packaging.
The owner required an external queue check as well. The CLI reported
RUNNING inside the deadline. The prior fixture jobs stayed cancelled.
The service returned a private T4 script with empty source lists and
the specified image digest. The remote registration tag resolved to
`679cb14`. Tag protection settings were outside this check.

## After completion

Independent reviews inspected the raw evidence without rerunning any
calculation on the device. The returned script matched the submitted
SHA-256. The extracted bundle contained only the allowlist in a single
parentless commit including the MIT licence. The archive verifier
matched the entry point, source blobs, policy, dependency versions,
payload, deployment and recorded tensor commitments. The immutable
device receipt is byte-identical to the downloaded result. The outer
receipt retains the launcher JSON and timestamped status observations.

Each device passed its independent logit-level calculations, including
the sign and size of the analytic logit derivatives. Initial weights,
data, positions, masks and rival choices matched. The intervention
changed the auxiliary gradients. The selected objective's parameter
gradients diverged beyond tolerance. AdamW first moments, weight changes
and final weights also failed. Their counts overlap. The loss itself
agreed within tolerance. The records contain summaries and hashes,
so a reviewer can audit decisions and identity but cannot independently
recompute individual element errors or identify the offending layer.

Both verdicts are negative. The sparse overhead timing covers only an
artificial repeated template block. Timing order, caching and cold device
startup preclude any speedup or steady-state throughput claim. The full
protected fit and later arms were never reached. Charge the full
reservation to the original caps. Sampled disk and Torch memory are
partial observations, not a measurement of total platform memory.

## Reproduction and stop

Run from a full checkout with the registered history available.

```sh
.venv/bin/python scripts/s3_d471_ready_report.py | sed 's/[[:blank:]]*$//' | diff -u docs/generated/P6_D471_readiness.md -
.venv/bin/python -m pytest -q tests/test_d471_ready_receipt.py
```

No submission or archive flags. Keep the current evidence closed.
If authorized separately, isolate the earliest divergent backward
operation on fresh fixed algebra by comparing layer inputs, activation
masks, pooling choices and parameter gradients to a double-precision
reference. Keep the current error limits. No basis for choosing a
different platform or launching science from these receipts.

## Portability of the grid test

The [registration CI job](https://github.com/bytes06runner/Lenser/actions/runs/52655756856/job/162951671266)
caught a grid hash difference in the local regeneration test. The
original test required every machine's native trigonometric functions
to return identical bits. The submitted runner already used the exact
transported coordinates on both devices. It checked their digest and
separately compared the local grid under its original strict absolute
bound. The corrected test reads the base64 grid from the returned
launcher's capsule (element at index four), verifies the original digest,
then enforces that same separate shape and numerical check. The
[transport copy](../../tests/fixtures/d471_ready_sites.b64) contains
coordinates only. No job, tolerance, detector or result changed.
