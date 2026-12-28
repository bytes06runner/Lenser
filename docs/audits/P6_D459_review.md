# D-459 · Independent review of the proposed geometry test

**Decision · BLOCKED for intake and detector work.** Accept the
[research report](../research/P6_D459_director.md) as a design review.
No independent cohort, performance comparison or novel detection is
certified. The [request](../upstream/D459_reference_request.md) is a draft.

## What was checked

The review began at `4f0cc02`. Separate reviewers examined physics,
statistical assumptions, adversarial ML methodology and each sky field.
The reviews used existing development summaries and public documentation.
They did not inspect the reserved sample, repeat field selection, fit
models or acquire data. This was a targeted search. Absence of a usable
reference in these records says nothing about unpublished adjudications.

| Challenge | Resolution |
|---|---|
| Physics. A change in donor assignment says little about prediction. Supplied rays can lose coverage. | Refit both sources under fixed choices. Use only smooth scenes for loss. Keep the matched twin solely for the inherited support check. Score the full fixed strips. Coverage or solver failures count against success and can make attribution inconclusive. Use matching noisy covariance for predictive diagnostics. |
| Statistics. Heterogeneous groups can be independent without a common success probability. | Retain the bounded-group planning rule. Limit the binomial figures to the stated common-probability case. No sample reduction or adoption of the easier boundary. Block on shared errors until the effective independent units are justified. |
| ML. An isolated response can survive while another position wins. Selection by reconstruction quality can reward halo removal. | Require masks for every candidate, common independently calibrated score units, separate direct and refitted responses, moving rivals, a useful absolute floor and unconditional detection with position. Include segmentation and likelihood rivals. Claims about better blind detection remain untested. |
| EGS. Reviewing disagreements misses errors the pipelines share. | Identify the common CEERS cohort and distinguish interaction labels from separation sensitivity. Require real pairs, shared-host knots, blind annotations and agreement cases. The UDS reviewer cross-checked these final EGS edits after the EGS review was interrupted on its last pass. |
| UDS. An apparent companion and an artificial clump do not label all real hosts. | Separate UDS-inclusive experiments from pooled results. Require signed transfer and registration errors, annotation rights and all attempts in both repeat strata. |

The physics, statistical and ML reviewers accepted these revisions.
The field checks establish no transfer between EGS and UDS. The
[alternative release](../data_cards.md#d-459--documentary-leads-only)
has documented licence terms. Its simulation checks cannot qualify
the identity or ancestry of a real source.

## Reproducibility

The statistical reviewer independently obtained the same strict
Hoeffding and exact binomial boundaries and inverse probabilities as
the [generated table](../generated/P6_D459_geometry.md). The producer
at `b45a09c` checks the D-435 results against the pinned Git blob,
rejects a dirty input and verifies the stored design. It sums integer
binomial coefficients at the null and inverts a beta integral for
the illustrative power column. Tests check the boundary below each
cutoff, survival probabilities and design drift. Only the geometry
column of the original design is studied. This calculation does not
determine the joint cost of a detector comparison.

```sh
.venv/bin/python scripts/s3_geometry_power.py | diff -u docs/generated/P6_D459_geometry.md -
.venv/bin/python -m pytest -q tests/test_s3_geometry_power.py
```

The historical [blind summary](../generated/P6_arc_scale.md#guarded)
was reproduced from archived development records. This checks the
reporting chain only. No simulated image was regenerated. No claim
was promoted in the [register](../claims.md).


## Source follow-up from ac121b4

[Evidence check](../research/P6_D459_source_check.md) and
[owner draft](../upstream/D459_atlas_request.md). Separate physics,
selection-bias and statistics reviewers agreed on BLOCKED for the
experiment. Each checked the revisions. Physics required bounds on
tracer motion, local shear, magnification and their uncertainties.
The selection review separated spectral confirmation of surviving
candidates from verification of rejected fragments. The statistics
review required validation blocks independent of both methods and
simultaneous risk bounds. The paper supports storage before consensus.
Preservation of records before merges remains an open question.
No object counts were used to assign sources.
