# D-463 · Independent review

**Decision · BLOCKED for geometry.** The capacity arithmetic passes
review. The study has no admitted cohort. The
[generated table](../generated/P6_muse_fields.md) contains the counts
and margins. This review covers metadata only.

| Claim | Evidence | Status | Check |
|---|---|---|---|
| The roster covers the published parent directions | [Field table](https://academic.oup.com/mnras/article/528/2/3745/7577625) and [manifest](../../data/manifests/d463_fields_v1.yaml) | PASS | Independent reviewer checked the directions and parent definition. Related samples contribute no extra representatives. |
| The prior screen removes the COSMOS direction | [Pinned result](../../results/p6/s3_muse_fields_v1.json) and [method](../research/P6_field.md#prior-use-ledger) | PASS | Independent recomputation of the field margins agreed to floating-point precision. No individual host clearance follows. |
| Distinct exposures and shared stacks reconcile | [Observation IDs](../../results/p6/s3_muse_fields_v1.json) and [visit design](https://www.stsci.edu/hst/phase2-public/14660.pro) | PASS | Reviewer reconciled the count responses, raw and calibrated pairs, pointing intersections and common IDs. The common pair also fails mutual cap clearance. |
| The study cannot reach its independent group minimum from this parent | [Capacity](../generated/P6_muse_fields.md) and [planning rule](../generated/P6_D459_geometry.md) | PASS | The reviewer reproduced both ceilings. Intact discovery fields suffice for the stop, independently of whether entire Hubble stacks are used. |
| A cached response is valid for the requested field | [Reader](../../scripts/s3_muse_fields.py) and [regressions](../../tests/test_s3_muse_fields.py) | PASS after repair | A broad footprint check alone accepted an altered centre. Reuse now checks the pinned endpoint, parameters, field, query, length and digest. The reviewer repeated the displaced-centre case and payload mutation. Both reject. The original archive stays unchanged. |
| Licensed independent component truth, physical identities and actual usable yield | [Review](../research/P6_D463.md#bound-and-interpretation) | UNCLEAR | No image-level validation or independently selected labelled denominator. Unresolved hosts stay out. |
| Blind detector improvement | No detector experiment authorized | UNTESTED | No model or paper claim. |

The producer at `f510bc2` wrote the [snapshot](../../results/p6/s3_muse_fields_v1.json)
committed at `499a9b9`. Query strings were reconstructed from the original
field order, radius and settings at archive time. Receipts use local
file write times. These are local records, without server attestation.
The independent source and polygon checks support this snapshot.
The follow-up at `75a5c35` binds future reuse to it. The offline report
replays normalized exposure lists and stored nearest separations. Local
cache verification additionally rechecks response bytes, products and
the prior-use ledger. No result was overwritten.
