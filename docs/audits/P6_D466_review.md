# D-466 · Independent review of the Refsdal reference

**PASS for the recorded lineage and conditional pilot design. BLOCKED
for use as a reference, admission and geometry.** No empirical result.

[Decision and proposed pilot](../research/P6_D466.md) · [Trace](../generated/P6_refsdal_ancestry.md)

| Claim | Evidence | Result | Review |
|---|---|---|---|
| The named cube belongs to the printed connected block. | [Reader](../../scripts/s3_refsdal_ancestry_report.py) and [fixture](../../tests/test_s3_refsdal_ancestry.py) | PASS | The reproducibility reviewer independently traversed the archived graph and checked parent digests. Every printed Hubble ID, programme count, MUSE row and ESO ID matched. The reviewer regenerated the report byte for byte. The statistics reviewer independently confirmed direct exposure counts. |
| The published model or a second camera verifies galaxy identity. | [Observation chain](../research/P6_D466.md#the-specific-new-evidence-path) | BLOCKED | The astrophysics reviewer confirmed the documented UVIS visits, the colour difference used in the fit and the altered reconstruction mask. Exact published input roots, clean support and an independent component bound are unresolved. Visit multiplicity gives no new host. |
| Existing release terms cover the required annotations. | [Rights review](../data_cards.md#d-466--refsdal-documentation) | UNCLEAR | No licence covering a complete recovery record, including failures, was established. No adapted figure or catalogue was used. |
| A bounded methods pilot could expose ambiguous ownership. | [Proposed test](../research/P6_D466.md#smallest-decisive-experiment-proposed-only) | PASS as design only | Both science reviewers rechecked the revisions below. They kept execution blocked. Neither reviewer supplied expert labels or approved numerical tolerances. |
| This field supplies independent validation or better blind localization. | [D-454 risk rules](../research/P6_field_capacity.md#what-evidence-would-change-the-decision) and [D-459](../generated/P6_D459_geometry.md) | BLOCKED | A deliberately selected field cannot estimate population failure risk. No cohort assignment, geometry score, detector run or holdout access. |

## Review changes

- Astrophysics review separated single-image ambiguity from joint
  physical admissibility. Controls must be multiply imaged through
  the camera model. Independent constraints must rule out every
  admissible light transfer that moves the centre beyond tolerance.
  Total brightness agreement is insufficient.
- Statistical review required block retirement, isolated reciprocal
  predictions fixed before reveal, an independent constraint for each
  component, and a joint rule for controls and real data. Both reviews
  passed the revised proposal with execution still blocked.
- Reproducibility review distinguished a missing ACS programme key in
  the earlier publication lookup from a lack of ACS exposures. The
  reader keeps distinct namespaces for ESO and Hubble. It makes no
  inference about the UVIS input list from an ACS-only table.

## Offline check

Full Git history and the project simulation environment suffice. The
reader uses the existing pinned results. No local science cache, raw
metadata, archive call or new measurement is required.

```sh
.venv/bin/python scripts/s3_identity_reference_report.py | diff -u docs/generated/P6_identity_reference.md -
.venv/bin/python scripts/s3_refsdal_ancestry_report.py | diff -u docs/generated/P6_refsdal_ancestry.md -
.venv/bin/python -m pytest -q tests/test_s3_identity_reference.py tests/test_s3_refsdal_ancestry.py
```
