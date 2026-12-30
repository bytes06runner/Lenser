# D-471 · Independent review of execution evidence

[Findings](../research/P6_D471_execution.md) ·
[Archive reader output](../generated/P6_D471_execution.md) ·
[Primitive proposal](../research/P6_D471_primitive_plan.md) ·
[Independent implementation design](../research/P6_D471_transparent_plan.md)

**Scope.** Review of the saved records, published APIs and design
arithmetic only. No new primitive, device call, training or observation.
Prior failure and unresolved attribution stand. Design registration
grants no permission to execute.

| Review | Evidence | Assessment |
|---|---|---|
| Numerical attribution | [Closed device record](../../results/kaggle/p6_s3_d471_backward/v1/results.json) and [reader](../../scripts/s3_d471_plan_evidence.py) | PASS for independent recount of unique receiving edges, complete conditional counts, disjoint row flags and the conservative displayed-index exclusion under the stated direct FP64 assumptions. The remaining unclassified peaks are input derivatives. No excess-coordinate reconstruction. |
| Exact controls | [Integer bounds](../generated/P6_D471_execution.md#prospective-arithmetic-only) | PASS on paper. Independent reviewers checked all product ceilings, signed cancellation, structural zeros, orientation and integer reference safety. Input generation and implementation checks remain pending. |
| Runtime attribution | [Source trace](../research/P6_D471_execution.md#pinned-implementation-and-vendor-evidence) | UNCLEAR historically. Backend selection is not a record of either backward execution. No identified accumulator, internal reduction order, specific transform or implementation defect. |
| Instrumentation | [Capture requirements](../research/P6_D471_primitive_plan.md#link-each-output-to-the-executing-plan) | PASS for revised design only. Hosted access to verified live descriptor queries is unestablished. Execution remains blocked. |
| Scientific validity and resources | [Separate design](../research/P6_D471_transparent_plan.md) | PASS for the workload and joint budget arithmetic. UNCLEAR for sustained cost. Both alternatives require new authorization. A single backend cannot meet the existing paired-device gate alone. |

## Changes required by the reviewers

* The numerical reviewer independently reproduced the exclusion count
  with exact rational comparisons. The reader now verifies the entire
  expected derivative inventory. The proposal fixes the centred index
  mapping and requires the cancelling tap products to have positive
  absolute sum. No assumed failure at a displayed absolute-error peak.
* The instrumentation reviewer rejected treating a mock or a list of
  plans as sufficient. The revised design requires pre-existing evidence
  of supported capture, typed descriptors, handle lifetimes, buffer
  ownership and synchronized status for each actual execution. Extra
  or failed executions stop the test. The reviewer cleared the revised
  design at `16e8e85` for registration only.
* The scientific reviewer required a joint budget rather than combining
  separate time ceilings, and explicit guards on the auxiliary passes.
  The revised calculation charges GPU session wall time on both ledgers.
  Independent arithmetic agreed. A mixed allocation needs its own
  schedule. Throughput, protected fit cost and sample recovery are unknown.

## Read-only checks

```sh
.venv/bin/python scripts/s3_d471_plan_evidence.py | diff -u docs/generated/P6_D471_execution.md -
.venv/bin/python -m pytest -q tests/test_d471_plan_evidence.py tests/test_d471_back_receipt.py tests/test_d471_ready_receipt.py tests/test_s3_d471_design.py tests/test_repo_hygiene.py
```

The reader requires the full history at `bd9fb7c`, verifies exact file
bytes and receipt hashes, and uses no detector or tensor generation.
No independent reviewer endorsed a retry, a tolerance change, a
scientific draw or an improved-model claim.
