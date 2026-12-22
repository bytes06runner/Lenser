# D-412 · What moves when the lens response is removed?

## Design before the calculation

[D-411](P6_arc_positive_response.md) found more motion from the
lens switch than from the brightness constraint. Studies of
[angular complexity](https://arxiv.org/abs/2310.10714) and
[Hubble candidates](https://arxiv.org/abs/2209.10566) show that
smooth mass modelling can change apparent evidence for substructure.
Our calculation tests a different question within an existing fit.
It cannot identify the actual error in the foreground lens.

Use the D-411 pins, every exposure pair and every selected disk.
Keep the clean hidden light, original positive residual, covariance
and trial set fixed. Start with joint J and remove the lens contribution
to transferred templates to obtain signed source-only S. Each template
has its own energy normalization. The switch includes that normalization.
No brightness change, new fit, selection, training or access to the holdout.

For each injected map let j be the nearest trial. Include a zero
competitor. Let k be a strongest J rival and l a strongest S rival,
both excluding j. The change in the target margin is

    (Sⱼ − Jⱼ) − (Sₖ − Jₖ) − (Sₗ − Sₖ).

Show all tied leaders with the inherited comparator. Average over
tied k for the fixed decomposition and use actual maxima for the
reported free gaps. Check closure to numerical tolerance. Show
the switching penalty in the reverse direction too. It cannot be
negative beyond rounding. Separate the direct and smooth terms
at j and k. The zero rival has zero components. Compare the absolute
target movement, fixed rival movement and switching penalty as well
as signed changes. Absolute contributions need not add.

Report every disk and exposure pair. Average pairs within each disk
then disks within galaxies and galaxies equally. Show the nearby
subset and omit each galaxy in turn. Retain D-409 angular offsets,
nearest wins, original control maximum and the matched no-halo
movement at the same target and fixed rival. Compare control peaks
over the whole grid including zero. No physical position is assigned
to the control. Treat sign changes across galaxies as instability.
A positive margin change alone cannot promote a method.

## [What changed](../generated/P6_arc_lens_rivals.md)

Averaged over the nearby galaxies, removing the lens term lowers the
original rival more than it lowers the target. The apparent gain against
that rival is nearly repeated at the same positions in no-halo images.
When all positions and zero compete, switching costs more than the
original advantage. The nearby margin declines even after omitting
each galaxy in turn. The full roster has the opposite mean direction.
Some distant grids cannot reach the injection, so that average is a
poor guide to recovering a close location.

At both fixed positions the change in the projection of smooth
reconstruction error is larger on average than the change in direct
halo response. This persists under galaxy omission. It need not be
true of every trial. At 135499/114 the wider regional win disappears
on both exposure pairs. Preserve the joint transfer. A true lens
geometry error would need its own controlled intervention.

The rival can switch to zero if every other score falls below zero.
The report separates that case from switches between positions.
The control comparison at the same fixed positions uses knowledge
of the paired injection. It cannot serve as a correction for a new
observation without an image-only predictor.

Replay with the pinned [D-411 archives](P6_arc_positive_response.md)
using `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python scripts/s3_arc_lens_rivals_report.py`.
