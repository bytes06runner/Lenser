# D-407 · Do misleading peaks persist after independent exterior refits?

## Plan before any new draws

[Tagore and Keeton](https://arxiv.org/abs/1408.6297) describe how
measurement realizations change fitted lens parameters. A change in
the mass model can alter candidate selection in [Hubble lens searches](https://arxiv.org/abs/2209.10566).
[Ephremidze et al.](https://arxiv.org/abs/2502.18571) found a candidate
sensitive to the representation of the lensed source. Those studies
motivate refitting both the galaxy and the lens. They do not calibrate
our finite templates, position grid or alarm threshold.

[D-371](P6_arc_directional_risk.md) used the original opposite draw.
[D-403](P6_arc_shared_residual.md) showed shared errors under fixed
weights. [D-406](P6_arc_shared_repeat.md) varied only direct held noise.
Now keep held light clean and vary the visible counts entering the fits.

The parent roster comes from the D-307 development disks and D-404
archive. Use each original image identity once per noise draw. Reuse
the same underlying shot and sky deviates for paired control and
injection, and across disks on the same image. Their absolute noise
can differ because shot variance depends on the image. Never seed on
class or candidate. Audit configs, split registry and observation
callers. The original D-371 draws append stream offsets to the parent
identity. D-406 draws projected noise. Reserve a distinct entropy
and key layout for development only in the [noise registry](../../configs/p6_s3_arc_exterior_repeat_v1.yaml).
Draw independent standard Gaussian shot and sky arrays across the
whole frame before cropping and masking. Only exterior counts enter the solver.
Verify compact inputs under poisoning and archive key and vector hashes.

O denotes the original exposure pair. A and B are independent new
pairs. Fit every exposure from scratch with the D-402 routine, fixed
optics, masks, geometry family, prior and finite trial grid. Verify
the original masks, digests, paired light, fits and D-404 endpoints.
Do not tune, replace or omit a failed exposure. Abort on failed checks.
Run sequential short local batches by alternating matched disks in
parent order, four workers, one thread each, sleep inhibition, roughly
three minutes per batch based on D-406 work. No training or GPU needed.

## Measures

For both Native and Cubic, cross each positive prediction set P
with each full filter set F. Pair exposure indices in fixed order.
A filter includes the fitted finite pattern, transfer and covariance.
Project clean held light minus µ_P using the filter from F. Normalize
after averaging the numerators and energies as in D-404. Independently
check the direct and whitened solves, fit reversal and term closure.
Archive the held smooth residual and injected signal separately.
Require agreement of OO with D-404 after removing direct held noise.

Primary comparison is AA versus BB, including every control and
injection. Record pure positive leader persistence, lost or newly
positive peaks, exact location changes, signed order concordance and
both winner sets. Count tied leaders separately from unique matches.
Contrast each fresh run against OO. Check both frozen filters with
new predictions and frozen predictions with new filters. Use D-404
all-pair signed RMS decomposition for O to A, O to B and A to B.
Report per-disk results, equal-galaxy aggregation and omission checks.
Changing F changes the entire fitted filter, not just covariance.

For controls follow each original positive OO peak. For injections
use the nearest grid trial only after projection. Compare signed
positivity, gap to the original competitor and the strongest other
point, unique positive nearest wins, paired changes, and the direct
versus refit split. Separate nearby from all injections. On injections
also compare the fixed OO filters across fresh predictions so the
direct signal term must remain identical. No probability or independent
galaxy claims. These positions were selected previously. Keep the
localization holdout sealed and the original detector unchanged.

## What the [paired results](../generated/P6_arc_exterior_repeat.md) show

The broad ordering survives the fresh noise. The exact winning location
often moves. A positive peak can also disappear. A no-halo peak is
a false feature in a simulation. Its sign alone does not establish a
false alarm at a calibrated detection threshold.

For injected light the fitted filter moves the signed grid contrasts
more than the positive prediction in the fresh comparison. This holds
at both endpoints even after dropping each galaxy in turn. Nearby
controls are sensitive to the endpoint. The filter includes both
the pattern and the weight matrix, so this comparison cannot assign
the difference to either ingredient alone.

For every nearby disk the injection lifts the nearest signed value
above its paired control in each matched fresh refit. Stronger
competitors or a nonpositive value still prevent a nearest win.
The exceptional native BA win on 38709/210 uses a prediction and
a filter fitted to different exposures. Reversing their roles
loses it. Selecting that combination after seeing the answer would
bias an evaluation.

## Replay

For new refits use a clean checkout of producer 7ec0f1d with the
same local development inputs and dependencies, before the new files
exist. Never rerun over archived results. To review results at the
current revision skip the first loop. The report checks archive
fa05fd9 and emits the [trial table](../generated/P6_arc_exterior_repeat.csv).

```bash
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
for part in 0 1
do
  caffeinate -i .venv/bin/python scripts/s3_arc_exterior_repeat.py "$part" || exit 1
done
```

```bash
.venv/bin/python scripts/s3_arc_exterior_repeat_report.py
.venv/bin/python scripts/s3_arc_exterior_repeat_report.py --maps
```
