# D-472 · Independent review of the CPU check

**Engineering PASS. Full scientific screen NO-GO.** [Outcome](../research/P6_D472.md)
and [measurements](../generated/P6_D472.md). This audit covers the fixed
engineering check only. No scientific performance verdict.

## Before execution

The astronomy, numerical and statistics/resource reviewers challenged
the [design](../research/P6_D472_cpu.md) before the single run.
They cleared the corrected scope only after the following changes.

- The initial exact solve was vacuous. A zero answer would have passed.
  The revised rational problem has a nonzero intercept and slope.
  A separate direct residual derivative and central differences of the
  quadratic check the fit equations at an off-solution point.
- Check the polar ordering, angular wrap, disk closure, sky and PSF
  conversions independently. Check both singular ratios before ridge.
  Verify block content on each pass, exact reverse-order inference
  fingerprints and the summed uncertainty of the two peak scores.
- Check smooth marginals under different masks and separate the
  shared-mask algebra. Keep the threat of intensity-dependent noise,
  lens multipoles and off-centre perturbations visible.
- The first launcher risked leaving an orphan on abnormal exit.
  The watchdog tears down its private process group, also on failure.
  Require successful exit plus a post-write acknowledgement with an
  elapsed time within the cap. Sudden host loss during launch or before
  acknowledgement cannot guarantee a receipt. Missing evidence blocks.
- A pre-run statistical unit test incorrectly expected a high-discordance
  example to fail. Independent binomial inversion showed its lower
  confidence bound fell but remained positive. The test now compares the
  bounds and checks a separate failure case. No threshold changed.

The tagged implementation `e0a1df1` preceded the [worker record](../../results/p6/s3_d472_cpu_v1.json)
and [wall record](../../results/p6/s3_d472_wall_v1.json) at `ceeb09d`.
The [reader](../../scripts/s3_d472_report.py) at `c510e4d` binds the
registration, source files, pinned receipts, environment and combined
ledger to the [analysis record](../../results/p6/s3_d472_review_v1.json)
at `47f5719`. The assessment used saved evidence only.

## After execution

| Scope | Evidence | Result | Limits |
|---|---|---|---|
| Physics and provenance | [Policy](../../configs/p6_s3_d472_cpu_v1.yaml), [checks](../../src/lenser/d472_checks.py), [clock](../../results/p6/s3_d472_wall_v1.json) | PASS | The astronomy reviewer verified ancestry, scale conventions, receipts, class and mask counts and replay. The image derivatives are proxies. No measured galaxy sensitivity follows. |
| Mathematics | [Moment implementation](../../src/lenser/d472.py), [independent reference](../../src/lenser/d472_reference.py), [errors](../generated/P6_D472.md#mathematical-checks) | PASS | An independent reviewer authored the QR reference and examined the primary solution. The numerical review reproduced the rational checks, swap terms, residual and separation summaries from receipts. The guards and direct objective check passed. |
| Replay and leakage | [Launch](../../scripts/s3_d472_cpu.py), [attempts](../generated/P6_D472.md#runtime-uncertainty) | PASS for this scope | The statistics reviewer checked distinct hashes, reverse replays and status histories. Receipts preserve fingerprints and summaries. Individual feature, score and gradient arrays cannot be independently reconstructed from these receipts. No scientific split has been verified. |
| Statistical design | [Bounds](../../src/lenser/d472_decision.py), [tests](../../tests/test_d472.py) | PASS for arithmetic | Independent tail inversion verifies ranks and necessary counts. The operating rule still needs simultaneous lower bounds. No power or observed rates. |
| Full budget | [Budget](../../scripts/s3_d472_budget.py), [joint forecast](../generated/P6_D472.md#frozen-budget-forecast) | FAIL | Reviewers independently agreed on the debit, both forward cycles, largest protected call, replay and total cost. The time reserve is an assumption. Repeats do not increase the number of distinct inputs. |
| Scientific eligibility | [Future screen](../research/P6_D472_screen.md) | BLOCKED | No new data, full lineage audit, real sources, training, GPU, holdout or external comparison. |

The numerical and resource reviews resumed after the interruption.
All reviewers agreed on the decision. The alternative concurrent
schedule is an unverified hypothesis. Do not treat a lower estimated
per-image time as existing authorization or as evidence for recovery.

## Reproduce the decision from the archive

Use a full Git clone with tags and the project analysis environment.
Do not invoke either single-use launcher.

```sh
.venv/bin/python scripts/s3_d472_report.py | diff -u docs/generated/P6_D472.md -
.venv/bin/python -m pytest -q tests/test_d472.py tests/test_d472_archive.py
.venv/bin/python scripts/verify_bib.py docs/research/P6_D472.bib --online
```

The [arXiv manifest](../../configs/p6_d472_literature_20261231.yaml)
uses targeted identifiers. The archive preserves the
[metadata](../../results/p6/d472_literature_20261231.json).
The research bibliography uses the existing bibliography renderer
with these identifiers as method entries, omitting the paper header.
The online verifier accepted each entry. No expansion of the paper's
claims or bibliography.

The astrophysics, numerical and statistics reviewers checked the final
report and analysis receipt and cleared the NO-GO package. The
alternative's timing comparison must use the unrounded ceiling.
No additional run or scientific release was approved.
