# D-454 · Independent review of the source requirement

**Accept the [bounds](../generated/P6_field_capacity.md) for planning.
Keep intake closed.** The [review](../research/P6_field_capacity.md)
adds a necessary condition for the existing optical roster. It does
not validate a catalogue entry or measure detector performance.

Independent reviewers examined the following questions and checked
the final method and generated report.

- **Could the two catalogues settle identity?** The [RUBIES comparison](https://arxiv.org/html/2409.05948#S2.SS3)
  documents different partitions of the same light. The [EGS pair
  simulations](https://arxiv.org/html/2609.16982#S6.SS2) and [visual
  classifications including UDS](https://arxiv.org/pdf/1610.03070#page=3)
  constrain failure modes. None supplies the required calibration across
  both populations. Neither a recovery cutoff nor the radial scatter of
  catalogue matches is an independently validated position uncertainty.
- **Could overlap or merging invalidate the arithmetic?** A separate
  derivation using the [design](../generated/P6_field.md), [optical
  totals](../generated/P6_field_photometry.md), [flag histogram](../generated/P6_field_ambiguity.md)
  and [visit union](../generated/P6_field_transfer.md) agreed at each
  margin. Count the deblending bit even in combination with other bits.
  Use the paired column, separate from backup frames. Optimistic overlap
  is attainable for the marginals alone. Merging aliases can only reduce
  the number of independent representatives available. No inference
  about the missing intersection is required.
- **What does the uncertainty formula establish?** The zero-failure
  limit assumes independent validation blocks with a common risk. The
  deployment union bound does not need independent deployment blocks.
  Neither sets a scientific tolerance. Repeating the same exposure or
  shifting a simulated pair around one mosaic cannot establish independent
  calibration of the field.
- **Can an inconsistent roster pass silently?** Static review flagged
  incomplete wording on metadata reads and missing integrity tests.
  The generator uses pinned summaries, archived observing records and
  manifest checks. It does not rescan the underlying tables. The
  [tests](../../tests/test_s3_field_capacity.py) now perturb parent pins,
  hashes, counts, warning totals, margins and assignment state. A separate
  enumeration on small integer sets checks every placement of repeat
  support and every representative subset against the closed form.
  Reviewers cleared the revisions.

The reviewers checked the reasoning and code. Local execution is
separate. To reproduce the report from generator `cf8027f`, use the
[commands](../research/P6_field_capacity.md#reproduction) with full
Git history. No new observations, images, model results or holdout
material entered this review.
