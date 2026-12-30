# D-471 · Joint cost of the transparent design

[Reader](../../scripts/s3_d471_budget_report.py) · [Archive](P6_D471_execution.md) · [Review and assumptions](../research/P6_D471_capture.md)

Design `78e6f991f8dd95c64e0f71a98836ae30c172c30f`. Closed receipts at `bd9fb7c64f08bbcf4cb5d5cf3cb847b1b596ec3c`. All proposed timings below are assumptions or ceilings. No new measurement.

## Existing optimizer evidence

|Identical supplied gradients|Update coordinates outside tolerance|Of which encoder_0_0.weight|
|---|---:|---:|
|CPU vs ideal|64|57|
|CUDA vs ideal|64|57|
|CUDA vs CPU|0|0|

[Saved AdamW comparisons](../../results/kaggle/p6_s3_d471_backward/v1/results.json) use the CPU gradient on both devices. Counts across columns overlap.

## Reservations and workload

Remaining now 4.00 T4-hours and 9.50 CPU wall hours. A hypothetical 900 s test at maximum allocation costs 0.50 T4-hours and 0.25 CPU wall hours. After that charge 3.50 and 9.25 remain. Within those amounts allow 1 T4-hour outside learning plus 2 CPU wall hours outside Guarded and GPU sessions.

6 decision arms, 40,960 updates, 81,920 reverse passes, 830,764,786,647,040 direct convolution products before tree padding. 1,408 Guarded images and 788,480 mass-position scores before repeats.

Proposed cost screen for `decoder_2_0` dW alone · 6,912 destinations × 100,352 products (131,072 padded leaves per destination). 693,633,024 products per call. Its share of direct products is 6.84%. This share need not equal its time share. A fully materialized padded FP32 array would take 3.624 GB of device memory.

## Conditional ceilings after the hypothetical charge

|Subsequent cards allocated|Passes of both workloads|ms/update|ms for dW alone if all else free within training|Joint wall s/Guarded image|
|---:|---:|---:|---:|---:|
|1|1|219.72656|109.86328|9.5881|
|1|2|109.86328|54.93164|4.7940|
|2|1|109.86328|54.93164|14.0625|
|2|2|54.93164|27.46582|7.0312|

Charge the full GPU allocation against CPU wall time in this table. Only one GPU is active. The second pass is a sensitivity case.

## Illustrative joint costs after the hypothetical charge

|Allocated cards|ms/update|Wall s/image|Passes|T4-hours|CPU wall hours|Within both balances on assumptions alone|
|---:|---:|---:|---:|---:|---:|---|
|1|100|10|1|2.138|8.049|Yes|
|1|150|10|1|2.707|8.618|Yes|
|1|100|15|1|2.138|10.004|No|
|1|100|10|2|3.276|13.098|No|
|2|100|10|1|3.276|7.549|Yes|
|2|150|10|1|4.413|8.118|No|
|2|100|15|1|3.276|9.504|No|
|2|100|10|2|5.551|12.598|No|

Each row is a separate paper scenario. Fixed allowances are charged once. Extra setup, repeated scoring, unused reservation and review beyond the allowances would raise costs. No row qualifies an execution.
