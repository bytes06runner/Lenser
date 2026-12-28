# D-453 · Independent review of the comparison specification

**Verdict · Accept the [specification](../research/P6_D453_comparison.md).
Stop before compute.** The [assignment](../research/P6_D453_plan.md)
requires that outcome when source independence is unresolved. The parent
is `e10ff6e`. This was a review of public methods, code and tracked
records. It did not independently reproduce training or establish model
performance. No new cohort was assembled. No retired predictions,
reserved samples or holdout images were examined.

## Checks and changes

Separate reviewers examined the following questions independently,
then checked the draft and rechecked the corrections.

| Question | Cross-check | Resolution |
|---|---|---|
| Which classifiers should challenge Lenser? | [Upstream index](https://github.com/ML4SCI/DeepLense/tree/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b), project subtrees, licences, training settings and [local producer records](../generated/P3_evidence.md). | Preserve the original and revised recipes. Control both head and selection differences. Retain the source-only equivariant challenge, CvT and LeViT. Distinguish standard and Ray batch settings and the physics-informed papers from their project runs. No unlicensed code reuse or assertion of historical split equivalence. |
| What indicates a blind location win? | [Tsang method and conditional reporting](https://arxiv.org/html/2401.16624v1#S3), [grid-fit source snapshot](https://github.com/Jammy2211/autolens_subhalo/tree/6537736571db428e01a7b04a6dfe682e3886d628), [Lenser search](../research/P6_arc_scale.md). | The snapshot does not guarantee an installable reproduction. A probability above zero cannot stand in for a signed score beating a no-halo option. Preserve the original signed endpoint and compare external methods on unconditional alarm plus position. |
| Is Native available and is inference justified? | [D-429 measurement](../../scripts/s3_arc_lens_pool.py), [scoring](../../scripts/s3_arc_lens_pool_report.py), [group requirements](../generated/P6_field.md) and [identity checks](../research/P6_D437_plan.md). | The fitted exterior was noisy but the scored hidden signal was clean. Require a reviewed blind adaptation. Separate fixed-filter direct response from refitted lift. Restrict the bounded-mean calculation to its assumptions. Address class maxima, repeated fits, calibration and common fields separately. |

The reviewers cleared these corrections. No sign-off on scientific
superiority, final power, model eligibility or registration is implied.
A matched implementation must still pass the prospective checks in
the specification. The [position uncertainty](../research/P6_field_outskirts.md)
remains unresolved. The [conference timing](../research/P6_D453_plan.md)
was checked again against [ICLR](https://iclr.cc/Conferences/2027/Dates),
[ICML](https://icml.cc/Conferences/2027/Dates) and the IAU
[dates](https://iaurome2027.org/important-dates/) and
[eligibility rules](https://iaurome2027.org/call-for-contributions/).
Individual eligibility is unverified. No submission decision was made.

## Repository checks

From the project root, use the existing environment. The local language,
generated README and focused checks passed with the network test disabled.
These check repository integrity only.

```sh
.venv/bin/python scripts/check_language.py
.venv/bin/python scripts/make_readme.py --check
.venv/bin/python -m pytest -q tests/test_s3_field*.py tests/test_scripts.py tests/test_repo_hygiene.py tests/test_readme.py
```
