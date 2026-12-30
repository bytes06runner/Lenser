# D-471 · Review of live capture and transparent cost

**NO-GO for the primitive.** Independent reviews covered the host,
instrumentation and cost model at `440be5d`. Reviewers examined existing
records and public documentation. Nobody observed a live call. The
[decision](../research/P6_D471_capture.md) closes that route.

| Question | Evidence | Assessment |
|---|---|---|
| Can we identify the required hosted observer? | [Pinned images](../generated/P6_D471_execution.md), [build and permission review](../research/P6_D471_capture.md#image-and-provenance) | BLOCKED. The host reviewer separately checked public tags, releases, publishing and build recipes. No matching build evidence, affirmative permission or working observer was established. A public search cannot disprove private build availability. |
| Can we reconstruct each binding from official APIs and the archive? | [Capture rule](../research/P6_D471_primitive_plan.md#link-each-output-to-the-executing-plan), [execution evidence](../research/P6_D471_capture.md#why-ordinary-logs-would-leave-the-question-open) | BLOCKED. The instrumentation reviewer checked the operation-specific tensor roles, fallback attempts, descriptor access and callback scope. No archived handle lifetimes, per-attempt statuses or verified buffer ownership. Even a plan ID alone cannot recover internal arithmetic. |
| Are the planning denominators and debits reproducible? | [Archive reader](../../scripts/s3_d471_budget_report.py), [joint table](../generated/P6_D471_budget.md), [original limits](../research/P6_D471.md#L391-L399) | PASS for arithmetic. The cost reviewer independently recomputed steps, reverse passes, direct products, protected fits, scores, replay sensitivity and charges on both ledgers. Future speed and total cost remain UNKNOWN. |
| Would identical gradients resolve the full correctness gate? | [AdamW reference code](../../src/lenser/d471_backward.py#L302-L329), [recount](../generated/P6_D471_budget.md#existing-optimizer-evidence) | NO. Independent totals agree for both devices. A device-pair pass coexists with ideal-update failures. Their attribution remains open. |
| Is there a bounded cost question? | [Proposed screen](../research/P6_D471_capture.md#one-feasibility-test-for-owner-approval-only) | Design only. The reviewer required treating a short timing block as a conservative scheduling screen. The revised wording excludes a sustained lower bound, a general infeasibility claim and any readiness inference. |
| Scientific effect | [Original screen](../research/P6_D471_screen_request.md) | UNTESTED. Every arm, target, stop rule, independent real-source requirement and v3 restriction stands. No detector change or measured gain. |

## Reproducibility

The reader at `6b6d1a0` uses the saved job checks and the pinned planning
policy. It only reads metadata and performs budget arithmetic. The
hypothetical timing rows are separate assumptions. The old execution
report and the new budget report reproduced exactly. The receipt, design,
planning and repository hygiene checks passed locally.

```sh
.venv/bin/python scripts/s3_d471_plan_evidence.py | diff -u docs/generated/P6_D471_execution.md -
.venv/bin/python scripts/s3_d471_budget_report.py | diff -u docs/generated/P6_D471_budget.md -
.venv/bin/python -m pytest -q tests/test_d471_plan_evidence.py tests/test_d471_back_receipt.py tests/test_d471_ready_receipt.py tests/test_s3_d471_design.py tests/test_repo_hygiene.py
```

No tests of the proposed alternative were implemented or run. No new
data, private image query, budget reservation, GPU usage or gate change.
