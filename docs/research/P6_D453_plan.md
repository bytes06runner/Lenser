# D-453 · Plan a comparison that can change the verdict

**Start here after [D-452](P6_D452_scope.md).** The target is a useful
improvement in finding small haloes in complex sources while keeping
smooth-image alarms and clean-image errors controlled. Success is a
result on a locked comparison. A deadline is never a reason to relax it.

## Next account · first deliverable

Write a comparison specification and a feasibility decision from public
methods and tracked records only. Record the exact upstream implementation,
revision, licence, label definitions, source provenance, required inputs,
training budget, operating point and available uncertainty for each
baseline. Mark every row reproducible, adaptation needed, or blocked,
with its reason. Resolve mismatches before proposing compute. Do not
import upstream code without rights or contact anyone.

| Question | Minimum comparator and control | Required decision |
|---|---|---|
| Does the classifier improve? | Original and revised Lenser recipes, matched [DeepLense ResNet](https://arxiv.org/abs/2112.12121), and the strongest reproducible relevant current classifier from the [project index](https://github.com/ML4SCI/DeepLense). | Same labelled images, split, budget, seed plan and checkpoint selection. Report clean accuracy and worst-class probability error under unseen shifts, including per-class coverage. |
| Does it find the halo? | Frozen Native and a reproducible spatial method such as [Tsang et al.](https://arxiv.org/abs/2401.16624). | Compare blind locations at matched false-alarm budgets. Preserve the original nearest-location endpoint separately. Report misses, failed fits and unsupported regions. A system-level score cannot substitute for a coordinate. |
| Is any gain physical? | Paired smooth controls, realistic galaxy texture, lens multipoles, nearby masses and telescope changes. | Require signed injection response, stable smooth alarms and a result that survives train/test separation. Report sensitivity by mass, concentration, arc brightness and source complexity with predeclared subgroup rules. |

Use a comparison on the same images with the same physical meaning for
mass before truncation, lens plane, positions, optics, noise and search
area. Separate end-to-end comparisons from equal-budget architecture
tests. If a reference needs a different simulator or training recipe,
record which choices can be matched. Label a reimplementation. An
unmatched published number remains context.

## Hard dependency before development

[D-435](P6_D435_plan.md) and the [design calculation](../generated/P6_field.md)
remain binding. The [screened rows](../generated/P6_field_photometry.md)
are unqualified. A new route must provide independent, licensed source
identities, calibrated errors and physical groups meeting the prior-use,
alias, overlap and assignment checks. Verify rights and independent
support before any image work. No further instrument survey unless
there is new calibration evidence. New noise draws, rotations, failed
packing entries or synthetic replacements cannot clear this requirement.

If still blocked, deliver the specification, missing evidence and a
stop decision. Do not start a model run. No threshold changes, retired
scene tuning, candidate selection, downloads or holdout access.

## Conditional sequence if the dependency clears later

1. **Geometry before a new architecture.** On the separate geometry
   groups compare fitted and supplied smooth rays with the same source
   basis, masks, regularization and optics. Use the [existing geometry
   rule](P6_field.md). Count failures against success. Simulator truth
   stays confined to this diagnostic.
2. **Change one component.** If geometry passes, test a constrained
   correction to the foreground deflection estimated from exterior
   views. Otherwise examine the predicted source mean. If the mean
   improves while errors are still misweighted, test covariance
   separately. Choose the branch only on permitted development data.
   Never train the deployed predictor on a hidden answer from its test
   image. Any learning needs additional disjoint training material.
3. **Protect a genuine signal.** Compare a candidate with the same
   pipeline minus that change. A fine-detail bypass inspired by
   [HF-Skip](https://deeplense.org/news) is a later hypothesis only.
   It might preserve a halo, noise or a bright source knot. Test it
   against matched smooth images and a no-bypass control only if the
   approved branch warrants it. No architecture sweep on evaluation data.
4. **Freeze before comparing.** Define exact mass bins, tolerances,
   alarm and signal-transfer margins, false-alarm calibration data,
   seeds, failures, primary outcomes, trial count and multiplicity
   correction in advance. The [existing planning targets](../generated/P6_field.md)
   apply per contrast. Recheck precision and power for added baselines,
   shared field errors and joint claims. Keep complete physical groups
   disjoint across training, calibration, selection and evaluation.
5. **One independent evaluation.** Use the original paired location
   gain target versus Native and require its lower confidence limit
   above zero. This does not guarantee that the true gain exceeds the
   target. For a claim against a spatial baseline also require its own
   predeclared paired win. Reject promotion if alarms or signal-transfer
   limits fail. Count the galaxy as the sampling unit, retain all
   attempts, account for repeated training and shared observations,
   and report adjusted uncertainty. Retire that cohort afterwards.
6. **Separate confirmation.** A classifier claim still requires the
   [amended Stage 3 plan](P6_stage3_plan.md), its own reviewed registration,
   frozen candidates and ablations, clean non-inferiority and unseen-family
   verdict. Reconcile the amended training recipe with the proposed
   ablations before registration. Neither track unlocks the other.
   Keep v3 sealed. No phase promotion without review and owner approval.

## Venue decision · checked 27 December 2026

Dates below are official scheduling information. Recheck the calls
before any commitment. No account actions, payments or submissions
are part of this plan.

| Venue | Timing and decision |
|---|---|
| [ICLR 2027 main track](https://iclr.cc/Conferences/2027/Dates) | Closed. Final decisions were in December 2026. Only consider an independently verified, relevant [workshop call](https://iclr.cc/Conferences/2027/WorkshopGuidelines). Workshop participation is separate from main-track acceptance. |
| [ICML 2027](https://icml.cc/Conferences/2027/Dates) | Suggested OpenReview signup by 31 December 2026. Abstract 14 January and full paper 22 January 2027, Anywhere on Earth. Skip a superior-model submission unless the evidence and full draft are ready for internal review before the abstract. No placeholder. |
| [IAU General Assembly symposium S415](https://www.iau.org/Iau/Science/Scientific-Meetings/IAUM2027/IAUGA2027.aspx) | Strong fit for computational astrophysics. [Talk and poster abstracts and grant applications](https://iaurome2027.org/important-dates/) close 15 January 2027. Late posters have a separate June deadline. [Eligibility](https://iaurome2027.org/call-for-contributions/) requires age 18 or older for registration and abstract submission. Check proceedings obligations separately. |
| Later ML and astronomy venues | Monitor [NeurIPS](https://neurips.cc/) and a future ICLR cycle for a locked model comparison. Consider [RASTI](https://academic.oup.com/rasti/pages/About) for a methods journal article. Do not assume future dates or workshop availability. |

The [ICML call](https://icml.cc/Conferences/2027/CallForPapers)
allows evaluation, benchmark and negative-result contributions. An
audited reliability study would need a general lesson for machine
learning, novelty review and owner approval. It is a distinct choice
from the requested performance paper. Verify author eligibility,
review obligations, anonymization, substantive generative-tool disclosure,
fees or waiver and publication overlap before proceeding. Avoid
simultaneous substantially overlapping archival submissions.

**Handoff after D-453.** Save the comparison matrix, unresolved
dependencies, claim-specific pass criteria and a go or stop verdict.
Update both handoff files and push only to the Lenser repository.
