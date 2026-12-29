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

## Mac receipt review

**GO for Mac engineering parity only. BLOCKED for training or a detector
claim.** The owner directed local execution after the queue stalled.
Kaggle acknowledged cancellation of both queued versions. The Mac
registration at `1521704` precedes [the receipt](../../results/p6/s3_d471_mac_fixture_v1.json)
in `9821885`. The separate control at `3d9f5b3` precedes its
[record](../../results/p6/s3_d471_mac_arithmetic_v1.json) in `ec1ed4c`.

| Question | Independent finding | Limit |
|---|---|---|
| Did the tested source match registration? | PASS. Reconstructed projection `f766e0c`, entry and config digests, pinned kernel blobs, addresses and distinct content hashes. | Comparison only against the declared inventory. |
| Did rendered signals meet the optical tolerances? | PASS. Independent arithmetic on the [recorded discrepancies](../generated/P6_D471_fixture.md) agrees with the gates. | Reviewers used recorded differences. The raw images were not regenerated. |
| Did companion order or the second implementation change the recorded answers? | PASS. Same winners, complete reversed order and matched field, output and map fingerprints. Algebra and derivative controls passed. | The replays share a solver and backend. This is no blind performance result. |
| Were warnings resolved? | UNCLEAR for intermediate numerical correctness. See the [warning and latency audit](../generated/P6_D471_mac_audit.md). | Finite checks on recorded quantities passed. Optimizer trials and all intermediate matrix products were not archived. |

The local validator also matched the private draw ledger digest,
provenance, omitted fields and count. Independent reviewers received
only the engineering receipt and run log. Public reproduction excludes
the private ledger and uses no images. No extra galaxy draw is permitted.

The [audit script](../../scripts/s3_d471_mac_audit.py) binds the log to
the run markers, retains warning sites without user paths and checks
simple products against integer sums on the same environment. Both
products gave exact answers despite warning messages. This supports a
possible backend explanation without ruling out numerical errors during
a fit. No warning was silently discarded. Neither a matching replay nor
a toy product tests agreement with a different linear algebra library.

Before relying on this CPU implementation for a scientific comparison,
check selected linear algebra operations against a second implementation
on fixed algebra inputs, trap nonfinite intermediates and verify fit
status propagation. Any confirmed invalid value requires a stop. Keep
the original fixture closed. Resource checks must include the actual
training path. The slowest observed fixture is only a planning scenario.
