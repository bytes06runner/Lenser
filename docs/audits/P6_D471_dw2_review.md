# D-471 · Review of the separately registered filter-gradient measurement

[Protocol](../research/P6_D471_dw2.md) · [Generated measurements](../generated/P6_D471_dw2.md)
· [Previous cancellation](../generated/P6_D471_dw.md)

## Before submission

**GO for the isolated measurement only.** Independent arithmetic and
deployment reviews compared the new policy with the closed version.
Same artificial input commitments, controls, compiler, numerical checks,
timing block, storage, licence scope and intervention deadlines. The new
budget includes both full reservations and keeps the non-training reserve.
The new job has its own identity and one-use lock. The monitor handles
acknowledged cancellation and separates runtime and queue alerts.

The deployment review identified a context-initialization risk. The
registered projection forces a device allocation and requires a non-null
context before loading the module. The reviewers accepted the changes
subject to registration and live supervision. The published tag
`d471-dw-cost-v2` and main matched `d1bcdf8` before submission. The
signed-in Active Events panel showed no active session at preflight.
The monitor observed RUNNING within the queue cap. No stop was needed.

## After return

**PASS for the isolated control checks. BELOW_CEILING for this block.**
The numerical reviewer checked every panel and slot against CPU repeat,
emulator, exact and binary64 evidence. Small nonzero differences from
unrounded sums on sparse inputs stayed within the registered tolerance.
The dense panel agreed exactly. The reviewer independently applied the
integer decision inequality and checked both debits. The extrapolation
is conditional on unchanged throughput for this derivative alone.

The deployment reviewer checked the returned private script against
the submission, the parentless tree and all file hashes, image, tools,
recorded context, worker counts, allocation and deadlines. Review of the
private PTX and machine instructions found separate addition and
multiplication, consistent with the tree. Both listing hashes match
the device record. The binary loaded at runtime and host assembly are
identified by reported hashes. The binary and host listing were not
retained for an independent reconstruction of the compiler output.

The service file list names agree with the retrieved files, but its
size fields disagree. The cause is unknown. The [receipt](../../results/p6/s3_d471_dw_v2.json)
preserves those fields separately. Two version-specific downloads were
byte-identical. A further read of that version through the session
output API matched each response body against the local file and its
HTTP Content-Length. Only byte counts and hashes from that check are
retained. This checks transfer consistency from the same service.
It does not provide independent device measurements. The discrepancy
does not change the timing decision.

The draft receipt checker called the packer's input commitment routine,
which rebuilt deterministic operand bytes on the host during review.
No device calculation was repeated. Review caught this dependency and
the [committed reader](../../scripts/s3_d471_dw2_report.py) uses static
commitments. It also compares exact and binary64 summaries, charges the
maximum allocation, and checks the transfer records. Both reviewers
accepted the corrected receipt and report. The public report can be
recomputed using the archived JSON alone. Original service logs and
instruction listings remain private.

## Scope and verification

No inference about sustained throughput, the entire network, the cause
of the earlier gradient discrepancy, blind localization or real galaxies.
Readiness remains failed. Earlier evidence, evaluation gates and the
sealed holdout are unchanged. The current permission is exhausted.

From the checkout with its Git history, run only the offline checks below.

```sh
.venv/bin/python scripts/s3_d471_dw_report.py | diff -u docs/generated/P6_D471_dw.md -
.venv/bin/python scripts/s3_d471_dw2_report.py | diff -u docs/generated/P6_D471_dw2.md -
.venv/bin/python -m pytest -q tests/test_d471_dw*.py tests/test_d471_tree_index.py tests/test_d471_plan_evidence.py tests/test_d471_back_receipt.py tests/test_d471_ready_receipt.py tests/test_s3_d471_design.py tests/test_repo_hygiene.py
```
