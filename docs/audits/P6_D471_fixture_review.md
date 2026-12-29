# D-471 · Excluded fixture audit

**Pre-draw decision.** Independent static reviews of physics, provenance
and ML implementation agreed on GO for the excluded check only. The
permission covers neither model fitting for learning nor a pilot score.

| Area | Evidence | Check and limit |
|---|---|---|
| Optics | [render](../../src/lenser/d471_render.py) | Checked units, projected mass cross-check, crop convention and shared noise construction. Convergence requires the actual run. |
| Historical baseline | [adapter](../../src/lenser/d471_guard.py) | Review caught a wrong truncation key in the second pass. Corrected the mapping and added a configuration parity test. The numerical solver is shared intentionally. |
| Learning signal | [spatial](../../src/lenser/d471_spatial.py) | Corrected disk loss to use detector pixels. Checked masks, ties, switched control and independent derivatives. No fitted-model conclusion. |
| Reproducibility | [packing](../../scripts/s3_d471_package.py) | Enforced inventory and address checks, external compiler caches, input isolation and deadlines. Only declared identifiers can be checked. |
| Decision | [validator](../../scripts/s3_d471_receipt.py) | Reject missing stages, incomplete fingerprints, inconsistent outcomes and runtime drift. Require the receipt and a successful independent assessment. |

The reviewers did not draw a scene, run a solver or inspect any holdout.
The registration covers the [fixture policy](../../configs/p6_s3_d471_fixture_v1.yaml)
and the unchanged [proposal](../../configs/p6_s3_d471_proposal_v1.yaml).

## Mac preflight

Independent reviewers rechecked the revised platform boundary. The first
draft still required the Kaggle output folder. Corrected before freeze and
tested with a temporary local directory and a pre-existing receipt.
**GO for excluded Mac fixture only** after separate physics, provenance
and ML review. An additional local check binds the private ledger to the
receipt by digest, provenance, entry count and separation of fields.
Public replay cannot verify bytes that are kept private.
