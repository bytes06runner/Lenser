# D-473 · Independent checks of concurrent CPU scheduling

**PASS for the recorded engineering schedule. NO-GO for the full screen.**

The three reviews covered numerical correctness, timing and resources,
and scientific validity, provenance and leakage. The reviewers used
read-only calculations. No second operator run was permitted.

## Before registration

The initial controller implemented the integer ceiling in a helper but
did not enforce it on the dispatch path. Reviewers required early rejection
and a final check after serialization and the flushed acknowledgement.
On interruption, ordinary wait lost per-child terminal CPU and memory.
The updated controller uses wait4 on normal and forced exits. The single
reservation supplies one absolute expiry to all processes. The hard
deadline cannot be swallowed by the controller's failure recorder.
An incomplete record cannot certify a pass.

The numerical review required explicit map dimensions, exact raw and
reduced score bytes, all peak ties, and complete status and retention
histories. Equality of permitted warning sequences is intentional.
The leakage review required independent caches, both historical hash
encodings and evidence of actual execution overlap. Reviewers separately
cleared the amended implementation for the single engineering attempt.

## Evidence and independent recomputation

The registration tag `d473-cpu-schedule-v1` at `d89642b` was verified
on the remote before execution. The pinned [raw record](../../results/p6/s3_d473_cpu_v1.json)
at `88ac2ef` is its direct descendant. The [reader](../../scripts/s3_d473_report.py)
at `6636426` bound the control output to the [ledger and acknowledgement](../../results/p6/s3_d473_review_v1.json)
at `cf0558f`. The rendering update checks the producer against that
commit and separates executed discard counts from the discard policy.
No changes to the registration, calculation or saved data.

| Claim | Evidence | Verdict | Limits |
|---|---|---|---|
| Identical measurement | [Guard](../../src/lenser/d471_safety.py), [operator checks](../../src/lenser/d473.py), [archive tests](../../tests/test_d473_archive.py) | PASS | The numerical reviewer decoded the FP64 bytes independently, recomputed both reductions, coarse prefix, hashes and peak choices, then checked each stage, component choice and initial null. Discards and exact ties did not occur in this run. |
| Correct scheduling | [Controller](../../scripts/s3_d473_cpu.py), [clock breakdown](../generated/P6_D473.md#exposure-accounting) | PASS | The timing reviewer reconciled private checkpoints, monotonic intervals, overlapping calls and swapped dispatches, including final write and hash. Use matched throughput for the scheduling comparison. |
| CPU and storage | [Integer ledger](../../scripts/s3_d473_account.py), [usage](../generated/P6_D473.md#resource-ledger) | PASS | Recomputed the full debit, sum of simultaneous process peaks, measured scratch, worst-batch timing and stressed cost. RSS and scratch sampling may miss spikes. |
| Input, scope and provenance | [Registration](../research/P6_D473_cpu.md), [manifest](../../configs/p6_s3_d473_cpu_v1.yaml) | PASS for this scope | The leakage reviewer checked distinct raw and typed hashes, private worker transfers, separation of roles, source pins and replay. No physical or scientific independence certification. |
| Scientific performance | [Later gates](../research/P6_D474_request.md) | BLOCKED | No scientific data, fitting of learners, recovery test, external baseline win or observational evidence. |

All reviewers confirmed the engineering decision after examining the
original worker files, checkpoints and clock evidence. The controller
hash, final clock, successful exit and empty diagnostic stream reconcile.
The committed archive contains map bytes and attempted fits. Private
transport files and input bytes stay local. Their original comparison
was performed at intake. The public reader can audit the committed
hashes and decisions without reconstructing the inputs.

## Reproduce from a full clone with tags

```sh
.venv/bin/python scripts/s3_d473_report.py | diff -u docs/generated/P6_D473.md -
.venv/bin/python -m pytest -q tests/test_d473.py tests/test_d473_archive.py
```

Never invoke the spent launcher. The original D-472 assessment stands.
