# D-471 · Independent numerical safety review

**GO for a proposal only. Execution awaits owner approval.**
[Design](../research/P6_D471_safety.md) ·
[Control table](../generated/P6_D471_safety.md) ·
[Archived measurements](../../results/p6/s3_d471_safety_v1.json) ·
[Original failure](P6_D471_numerics_review.md)

## What changed before registration

The mathematical review found that masked arrays could hide invalid
values and flattening a grid address could overflow before masking.
The guard rejects masked numerics and checks the address range including
neighbour offsets. The implementation review caught a check that would
reject a legitimate unbounded brightness coefficient. Only the prescribed
upper limits can use that representation. Validate returned parameter
feasibility and complete mass banks as well.

The controls review required independent roster enumeration, truncated
residuals on discarded attempts, incorrect callbacks, nonzero nulls,
strictly worse candidates and checks for tied peaks. The scientific
review required validation of diagnostic scalars, termination codes,
distinct vector hashes and fingerprints, plus partial logs if interrupted.
Corrections and negative tests preceded registration. An abrupt process
kill cannot guarantee a final receipt.

## Evidence checked after execution

Separate reviewers examined the saved outputs using independent
calculations. No reviewer repeated the experiment.

| Review | Confirmation |
|---|---|
| Mathematics | Reconstructed diagnostic fingerprints and checked parity, including different initial and continued vectors, signed invalid gradients and the effect of clipping. |
| Implementation | Checked the tag, recorded source and configuration digests and unchanged scoring kernels. Private bindings leave the original model, module globals and files intact. |
| Tests | Reconstructed the expected negative roster from the policy. Checked each call, stage, rejection reason and operator count, plus valid attempts, discards and leader fingerprints. |
| Scientific validity | Confirmed the all-controls rule, time ceiling, warning policy, scope and separation of engineering checks from detection performance. |

The registration tag `d471-numerical-safety-v1` at `1d484cb` preceded
the result-only commit `6692240`. The [earlier failed record](../../results/p6/s3_d471_numerics_v1.json)
remains byte-identical. The [results table](../generated/P6_D471_safety.md)
shows every historical failure mode rejected in the new controls before
operators. The auxiliary fits are still attempted, and the guard vetoes a
failure before candidate selection. Invalid raw gradients are intercepted
before projection. All valid branch fingerprints and genuine convex solver
comparisons agreed.

## Limits and decision

The repeated matrix warnings remain visible. Their count depends on
the per-call capture policy. The earlier [scalar comparisons](../generated/P6_D471_numerics.md)
and the new checks address different questions. This run checks the
visible numerical values and exact agreement on fixed valid inputs.
It cannot identify the source of the hardware warnings, recover earlier
optimizer states or inspect opaque numerical library workspaces.

Branch coverage uses controlled solver returns on a small indexed tensor.
Only the convex comparisons use genuine optimizer trajectories. No
closed fixture or scientific draw was run and no performance claim
follows. The additional checks can increase CPU cost, especially inside
optimization loops. Measure that cost before considering the
[bounded experiment](../research/P6_D471_screen_request.md). Keep the
scientific and observational validation gates unchanged.
