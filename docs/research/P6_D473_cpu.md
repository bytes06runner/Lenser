# D-473 · Concurrent exposure scheduling registration

Engineering only. Parent `fca58c8`. Register [configuration](../../configs/p6_s3_d473_cpu_v1.yaml),
[operator and evidence checks](../../src/lenser/d473.py), [watchdog](../../scripts/s3_d473_cpu.py)
and [accounting](../../scripts/s3_d473_account.py) at `d473-cpu-schedule-v1`.
Verify the clean tag on the remote before consumption. One attempt.
The [D-472 evidence](../generated/P6_D472.md) and original failure stand.
No change to the estimator, optimizer, numerical rules or any experiment.
No model training, galaxy images, astronomy simulation, source draws,
GPU, external inputs, v3 access or scientific release.

## Question and controls

Can the frozen comparison run within the post-debit allowance by assigning
independent exposures to separate processes? A slow fit delays its entire
batch. Test the worst batch, never the best or average. This tests
scheduling on a small panel with a fixed order. It cannot estimate
scientific convergence, sustained performance or location accuracy.

- Generate only the four analytic textures defined by `panel` at the tag.
  The indices select distinct warped contours, carrier frequencies, phases
  and byte streams. Each original batch has one narrower and one wider
  contour. Each worker receives both widths across the two passes.
  No bright-site selection, paired source, noise model or truth. Use
  fixed formulae without pilot selection, warmup, sampling or retries.
  The coordinator checks distinctness and archives raw and dtype/shape
  fingerprints. Compare to the previous algebra keys, readiness matrix
  and closed fixture manifest by hash only. No old inputs are loaded.
  Identities here do not establish scientific split independence.
- Launch a fresh serial interpreter for indices 0, 1, 2, 3. Shut it
  down before launching two fresh persistent interpreters L and R.
  Require simultaneous scoring intervals within each batch. The first
  pass assigns (0,1), (2,3) to (L,R). Replay assigns (1,0), (3,2).
  No cache sharing or scheduling by measured time. Preserve the first
  pass and replay separately. The controller transmits bytes by private
  file, releases a barrier by pipe, and compares the returned fingerprint
  with the assigned image. The coordinator consults earlier hash manifests only for exclusions. No worker reads another's state.
- Require a private directory, HOME, temporary storage and JIT cache
  per fresh worker. Use isolated Python, the exact prior macOS, CPU,
  package and Accelerate environment, the single-thread controls below,
  and the single-thread BLAS setting on each numerical main thread.
  Verify the setting and known thread pools before and after dispatch.
  No GPU. This is process separation on a trusted machine, without a
  claim of OS security isolation or cold OS filesystem caches.

## Identity and rejection

Use a fresh unchanged NumericalGuard per anonymous input. Require one
shared operator fit, both mass planes, joint history, all discarded
candidates and the continued fit. Verify valid stages and retention
by strict cost improvement and use of the initial null vector.
All raw and reduced maps must be finite FP64 values on the frozen
ordered grid. Rebuild the two decision banks and descriptive coarse
prefix. Preserve little-endian score bytes, digests, peak and runner-up,
exact leader sets, positive flag and unique positive location. Retain
the D-472 protected ambiguity tests against zero and the runner-up.
An exact tie has no placement. Zero is an engineering sign check only.

Compare complete canonical records to serial by image identity, including
all optimizer attempts, signed zero and warnings. Require byte equality.
Keep the original guarded matmul warning exception only with finite
materialized checks. Reject every other warning or diagnostic. Stop on
an invalid fit, missing output, identity, byte or provenance discrepancy,
resource breach or nonzero exit. Preserve failed evidence and close.
No fallback bank, discarded timing or second attempt.

## Clocks and cost rule

The sole invocation uses the repository environment. Only the owner of
the one-shot registration may invoke it. Workers inherit the same absolute hard expiry even on controller loss.
The persistent private directory
is an exclusive lock. Any missing acknowledgement blocks use.

```sh
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
caffeinate -i .venv/bin/python -I -B -W error scripts/s3_d473_cpu.py --once
```

- One watchdog, 300 wall seconds, with 15 reserved for evidence.
  Charge the full debit even on early exit. Require normal exits
  and the matching post-write hash and clock. Track aggregate sampled
  RSS and the maximum sum of process peaks for simultaneously resident
  processes, including the controller. Do not add the retired serial
  worker to the concurrent pair. Capture user plus system CPU, up to
  600 CPU seconds exclusive. RSS and scratch each strictly below
  4,000,000,000 bytes. Add prior crop, replay-map and buffer charges
  to measured scratch for the prospective disk check. Monitor the
  private tree including caches, transfer files, checkpoints and
  result. Sampling can miss short-lived allocations. No dependence
  on an estimate obtained by multiplying a single worker's memory.
- Start the monotonic clock before controller imports and preflight.
  Exclude only the contiguous serial-reference interval from concurrent
  throughput. Include that interval in the debit and safety limits.
  Charge all shared setup, input manufacture, verification, concurrent
  process launch, imports and cold worker compilation to the first
  concurrent batch. Subsequent batches start at the preceding checkpoint
  boundary. Include staging, synchronization, waiting, scoring, file
  transfers, validation and checkpointing. End the last batch only
  after teardown, final validation, result serialization and hash.
  No uncharged gaps. Keep the wall receipt and exit acknowledgement.
- Check each committed concurrent batch before further dispatch. On
  an overrun terminate both workers, record terminal usage and stop.
  An incomplete panel is NO-GO regardless of earlier agreement.
  Apply the final comparison through the flushed hash acknowledgement. Compute in integer
  nanoseconds. The [post-debit proposal](../generated/P6_D472.md#alternative-scheduling-hypothesis-only)
  retains the full learning allocation, reserve, replay and separate
  timing stress. For worst two-image batch duration B in nanoseconds,
  require B × 1,424 × 2 × 2 ≤ 2 × 20,400 × 10⁹. No display rounding.
  Report the ratio of the old slowest call to B/2 in common units as
  a planning reference. Report matched serial time separately.
  A failed batch or control may never count as a fast measurement.

A GO is conditional evidence for this schedule only. Require a separately
approved representative cost, physical and provenance check before
considering the [one-shot screen](P6_D472_screen.md). Preserve every
arm, decision threshold, independent review and observational gate.
On NO-GO stop here and propose one alternative for review.
