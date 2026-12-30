# D-471 · Backward diagnostic review

**UNRESOLVED. No readiness retry.** [Registration](../research/P6_D471_backward.md)
· [Generated measurements](../generated/P6_D471_backward.md)
· [Previous failure](../generated/P6_D471_readiness.md)

## Independent checks

The implementation, deployment and interpretation received separate
reviews before submission. The Mac integrity check cleared on its own
fixed algebra and runtime. It supplies no CUDA evidence. After completion,
independent numerical, resource and scientific reviews inspected the
saved artifacts. All agreed on the stop. No reviewer repeated the device
test or used an earlier batch as an extra sample.

| Question | Evidence | Status | Scope |
|---|---|---|---|
| Was the run registered? | `d471-backward-v1` at `219d841`, [policy](../../configs/p6_s3_d471_backward_v1.yaml) | PASS | Registration precedes both receipts. Existing limits, proposal, grid bytes, licence, input commitments and frozen files checked. |
| Did the intended code run? | [Receipt](../../results/p6/s3_d471_backward_v1.json), [Mac](../../results/p6/s3_d471_backward_mac_v1.json), [device](../../results/kaggle/p6_s3_d471_backward/v1/results.json) | PASS | Private returned launcher, isolated parentless bundle, file list, hashes, runtime pins and tensor commitments matched. No attached sources. |
| Did the job stay within approval? | [Resource ledger](../generated/P6_D471_backward.md#execution-and-reservations) | PASS | Earliest running observation within queue limit, completion within wall cap. Full cap charged across allocated cards. No throughput or training estimate. |
| Were routing decisions or skip additions implicated? | [Layer trace](../generated/P6_D471_backward.md#layer-trace) | PASS | Pool winners, rectifier masks and nominations match. Skip sums agree within tolerance against independently added contributions. |
| Is the first parameter breach real? | [Witness sums](../generated/P6_D471_backward.md), [verifier](../../scripts/s3_d471_back_report.py) | PASS | Signed gap persists with common operands. Independent exact integer accumulation of decoded binary32 terms corroborates the double-precision sums. |
| Did parameter gradients and steps match? | [Cross-device table](../generated/P6_D471_backward.md#cross-device-comparisons) | FAIL | Native gradients and updates exceed the unchanged tolerance. Common-gradient updates meet cross-device tolerance but show residuals against the ideal reference. |
| Does a direct-sum bound cover the trace? | [Conditional counts](../generated/P6_D471_backward.md#conditional-error-model) | FAIL | Independent traversal locates the excesses in CUDA convolution derivative comparisons. Repeated views can include the same coordinates. |
| Is a defect or rounding alone identified? | [Decision rule](../research/P6_D471_backward.md#interpretation-fixed-before-measurement) | UNCLEAR | Kernel arithmetic at the excess coordinates remains unknown. No causal transfer to the historical job. |

## Interpretation and reproduction

The signed gap splits exactly, up to the precision of the independent
sums, into the difference of the two sums and the difference of the two
local errors. The native bias gradient discrepancy and the largest
change in an update are at different coordinates. The first-step AdamW
formula on recorded gradients independently accounts for most of the
peak update gap. This says nothing about later steps or learning.

A measured trace means the data were collected. The optimizer discarded
its step. The diagnostic preserves the earlier gate and all scientific
endpoints. There were no science draws, model training, real-image
checks or v3 access. No changed blind detection result can be claimed.

Run from a full checkout with the project environment. These commands
read committed evidence only.

```sh
.venv/bin/python scripts/s3_d471_back_report.py | diff -u docs/generated/P6_D471_backward.md -
.venv/bin/python -m pytest -q tests/test_d471_back_receipt.py
```

The archive includes the device JSON byte for byte, the Mac receipt,
deployment hashes, timing events and the launcher response. The downloaded
private script and temporary package stay local. The public verifier
checks commitments and re-sums the saved terms. It cannot authenticate
the remote service on its own or reconstruct unsaved kernel internals.
