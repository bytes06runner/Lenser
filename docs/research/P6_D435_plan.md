# D-435 · Establish a genuinely independent development cohort

**Proposed metadata review only.** The [prior-use audit](../generated/P6_arc_source_inventory.md)
found no verified unused galaxy in the current packed development
pool. The original location inventory was an upper bound for a
narrower question. The [D-434 scenes](../generated/P6_arc_correspondence.md)
are retired from selection. Use them only for exact regression checks.
Do not adjust a mask, score, prior, threshold or model on their outputs.
Do not access holdout data, borrow reserved sources or treat failed
pack entries as unused eligible galaxies.

## Before any image experiment

- Audit available, licensed source catalogue metadata, preferably
  from a distinct sky field. Record the release, field, rights,
  resolution, sampling, noise, native blur, morphology selection
  and compatibility with the current forward model. A change of
  survey may introduce a domain shift. Record it as a separate test.
  No downloads, image reads or runs in this step.
- Establish a versioned ledger against all prior training,
  tuning, evaluation, pilot, calibration and smoke manifests.
  Resolve catalogue aliases and repeat observations by sky footprint,
  coordinates and identifiers. Define a matching radius from the
  catalogue uncertainties before matching. Quarantine uncertain
  matches. Keep all cutouts, twins, views, injections and exposures
  from each physical source in one group. Require content and
  duplicate checks at approved ingest before any images can qualify.
- Before seeing predictions, specify the population, exclusions,
  source-level effect size of interest, target precision and a
  sample-size justification allowing for failures. Allocate disjoint
  groups by a reproducible rule to development and a single independent
  evaluation. Pin the membership, method, analysis and stopping rules.
  Different noise draws cannot increase the galaxy count.
- **Stop if eligibility, rights or sample size are unresolved.**
  Report the shortfall. Do not shrink the required sample, revisit
  these scenes to design new methods or open the final holdout.

## Conditional follow-up after the gate

First isolate geometry on independent development controls. Hold
the exterior split, source basis, regularization and optical operator
fixed. Compare the fitted mapping with the smooth simulator mapping
in a diagnostic refit. Keep supplied rays out of deployable scores.
Report coverage, matched donor distances, clean prediction error,
Q, log score and failed fits by galaxy. If the mean improves while
Q remains excessive, check conditional covariance separately. If
geometry does not improve prediction, investigate the source mean
before expanding its flexibility. Predefine decision margins before
replay. Never select on the independent evaluation.

For a frozen image-only method require a separate, single-pass
comparison with the unchanged detector, including no-halo alarms,
signed signal transfer and blind localization with group-level
uncertainty. Report failures and unsupported regions. Retire the
evaluation cohort after reporting. No Phase 7 or holdout authorization.
