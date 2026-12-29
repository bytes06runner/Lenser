# D-471 · Independent review of solver safeguards

**BLOCKED before device work, training and screening.**
[Registered method](../research/P6_D471_numerics.md) ·
[All controls](../generated/P6_D471_numerics.md) ·
[Archived inputs and results](../../results/p6/s3_d471_numerics_v1.json)

## Scope and provenance

Independent reviews covered arithmetic, optimizer handling and the
decision rule before registration and again on the archived evidence.
The provenance review matched the clean revision, script, configuration
and input digests. Tag `d471-fixed-algebra-v1` at `8bf774f` precedes
archive `a878c91`. Only the warning summary and fixed control inputs
were needed. The closed fixtures, training inputs and v3 were untouched.

## Arithmetic passes on the declared controls

The arithmetic reviewer tallied the recorded products against the
archived warning sites and projection ranks. The [scalar calculation](../../src/lenser/d471_numerics.py)
uses Python products and compensated summation outside the matrix
backend. It checks finite operands, materialized intermediates and
outputs. The exact controls agreed even where warnings appeared.
The other products met their componentwise rounding bounds. The
reported absolute differences use different scales. Final algebra
scores met tolerance and the winning positions matched.

These checks cannot see internal library registers or recover the old
optimizer states. Warning capture also differed across runs. Neither
the cause of the historical warnings nor correctness of every earlier
fit follows from this evidence.

## Failure handling fails

The [probe](../../src/lenser/d471_status.py) measured convergence and
budget exhaustion on fixed convex problems. It placed those codes in
controlled fit records and intercepted the first operator call after
the unchanged acceptance check. No science score was computed.

- [Joint fitting](../../src/lenser/joint_light.py#L117-L129) collects
  status histories for source and detector light. The
  [acceptance check](../../src/lenser/arc_null.py#L48-L55) reads the
  start, source and null histories but omits the auxiliary detector
  history. Exhaustion at either tested end of that history passed.
- [Null refitting](../../src/lenser/positive_refit.py#L123-L134) checks
  cost and parameters. It projects a gradient without first checking
  its raw entries. Injected NaN passed with a nonfinite projected norm.
  Either sign of infinity passed with a finite norm after clipping.
  Injected bad costs and parameters were rejected. The valid controls
  reached the expected boundary.

The failures were deliberate tests of the caller. Their frequency
does not estimate the failure rate in galaxy fits. The status and
provenance reviews independently concurred with the arithmetic review
on the [mandatory stop](../research/P6_D471.md#L348-L355).

## Smallest next check

Propose a separately registered guard around the pinned calculations.
Record and reject any unsuccessful attempt, including discarded
components. Reject nonfinite raw solver values and derivatives before
projection and check every materialized intermediate. Require all
invalid controls to stop before operators and all valid controls to
retain their original values and status. Keep the frozen detector
unchanged. Review the proposed guard before testing on fixed inputs.
Do not reopen either fixture, restart jobs or infer a model gain.
