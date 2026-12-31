# D-471 · Full graph decision after the isolated timing

**NO-GO. Close the transparent U-Net within the current budget.**
The archived failures have a plausible arithmetic explanation at the
saved locations. The archive cannot settle all of them. There is also
no supported schedule for the entire comparison. Either issue prevents
registration of a full-graph readiness run.

[Measurements and scenarios](../generated/P6_D471_close.md) ·
[Independent checks](../audits/P6_D471_close_review.md) ·
[Separate detector proposal](P6_D472_proposal.md)

## What the optimizer comparison measures

The [backward control](../../src/lenser/d471_backward.py) supplied the
same CPU gradient to fresh AdamW states on both devices. The compared
update was the difference between the stored new and old weights.
A change may be small relative to the weight. An error of one spacing
between adjacent weights can therefore be large relative to the change.
The stored weight itself can pass its separate tolerance.

The [Kaggle record](../../results/kaggle/p6_s3_d471_backward/v1/results.json)
stores counts per tensor and the worst mismatch per comparison.
Equal counts alone would leave open whether the same coordinates failed.
In each affected array the device updates differ at most at a single
index. All other membership decisions must match because both devices
face the same reference. Equal counts force that remaining decision to
match as well. The [table](../generated/P6_D471_close.md#identical-supplied-gradients)
separates reference misses from CPU versus GPU misses. The older
[readiness test](../generated/P6_D471_readiness.md) used a different
comparison and stays failed.

### Recover the saved scalar witnesses

Work from the recorded numbers using exact fractions. For an initial
parameter p, gradient g, learning rate η, weight decay λ and stabilizer ε,
the first ideal change is

    s = −η [λp + g/(|g| + ε)].

The [reader](../../scripts/s3_d471_close.py) requires the saved weight
and update extrema to refer to the same element. It recovers p from the
initial lattice, checks the rounded FP64 sum and excludes both adjacent
lattice points. With z = −s/η − λp, invert using g = εz/(1−|z|).
Use the archived FP64 change with an outward error allowance in both
directions. Require the inverse interval to contain its rounded FP32
candidate and to round to this same value at both ends. Reconstruct the
archived FP64 reference exactly, including each intermediate rounding.
These inferred operands are conditional on the recorded initialization
and formulas. No replay, parameter regeneration or optimizer execution.

For the bound let u denote binary64 unit roundoff. Under normal
round-to-nearest arithmetic with exact FP32 inputs, the positive
denominator contributes at most two rounding factors including
conversion of ε. The quotient is bounded above in magnitude by its
ideal magnitude times (1+u)/(1−u)², with the reverse bound obtained by
interchanging signs. The decay product has at most two factors.
The addition, rate conversion and outer multiplication add at most
three. Bounding the absolute error by the sum of magnitudes avoids a
relative-error assumption under cancellation. This lies inside the
[configured envelope](../../configs/p6_s3_d471_close_v1.yaml) times
η(1+|λp|). The inverse must remain strictly inside its domain.

### Separate representation from operation order

* Round the exact new weight once, subtract the old weight and round
  the difference. Check the two adjacent weights and the subtraction.
  Monotonic subtraction excludes any better distant weight for these
  witnesses. A change rounded on its own would answer a different question.
* Model the [pinned AdamW](https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/torch/optim/adamw.py)
  [single-tensor path](https://github.com/pytorch/pytorch/blob/70d99e998b4955e0049d13a98d77ae1b14db1f45/torch/optim/adam.py#L416-L547)
  with separately rounded decay, moments, bias correction, division,
  addition and subtraction. The square root uses an exact squared
  midpoint comparison. The decay factor rounds downward before
  multiplication. For a negative parameter this pushes the decayed
  weight upward. The table separates this contribution from total error.
  The rounding order is a candidate explanation. The archive has no
  instruction trace for each element.

Every retained failing Kaggle example admits a passing FP32 weight.
The staged calculation instead lands one weight spacing away and
reproduces the recorded failure. **Staged rounding suffices to explain
these examples.** This supplies no evidence of an implementation bug
there. The other failing elements lack individual records. The scalar
order also misses some passing GPU extrema. Assigning a cause to the
whole array would go beyond the evidence.

The [Mac control](../../results/p6/s3_d471_backward_mac_v1.json)
is a separate batch. Its saved failing encoder bias has no admissible
FP32 stored weight under the original update check. This demonstrates
an actual representability limit in that batch only. Keep the gate and
all failed evidence, including the unresolved convolution attribution.

## Full cost under the remaining ledger

Use the [isolated block](../generated/P6_D471_dw2.md) as the only
measured throughput anchor. The [transparent plan](P6_D471_transparent_plan.md)
specifies separate FP32 products and a fixed padded tree. For batch N,
area A, input and output channels I and O and kernel area K, a direct
forward or filter derivative uses NAIOK products including borders.
The input derivative has the same count except at the unneeded image
input. Count bias reductions separately. For each destination round
the reduction length up to a power of two. These lengths are IK for
forward, OK for input derivatives and NA for filter and bias derivatives.
Include the extra reverse passes for the paired and swapped arms.

The [work table](../generated/P6_D471_close.md#workload-and-timing)
checks each layer against archived activation and parameter dimensions.
Transferring direct-product throughput ignores different reduction
lengths. Transferring padded-leaf throughput also charges idle tree
leaves. Neither captures cache, launch geometry, occupancy or device
contention. Some layers exceed the measured launcher's indexing limit
and need independently verified changes. The slower synchronized calls
illustrate sensitivity to dispatch. They do not establish a sustained rate.

The [joint schedule](../generated/P6_D471_close.md#joint-scheduling)
charges all allocated cards with one active. It retains the previous
nontraining and CPU reserves. Price verification and learned inference
inside the GPU reserve, charge any excess, and debit GPU wall time to
the CPU ledger too. Include generation, transfers, startup and checks
in the reserves. Additional excess would worsen the result. The logical
optimizer traffic counts reads and writes of the explicit stages before
caching. Per-step optimizer and other costs are sensitivity assumptions.
Include nonlinear operations, losses, accumulation, movement, finite
checks and synchronization. The protected time covers the shared fit,
all attempts, numerical guard and both mass banks per blind image.
Full replay repeats learning and evaluation. No overlap credit.

**Even with all overhead free**, the measured allocation needs the
remaining direct work to run faster than the already optimistic
acceleration scenario. One hypothetical single-card schedule fits
only with unmeasured speedups, inexpensive protected fits and no full
replay. We cannot guarantee that allocation, those timings or the
verification reserve. These scenarios show why committing to the
complete method is unjustified. They do not establish a hardware
impossibility or a confidence interval for elapsed time.

## Stop and preserve the scientific question

No new cloud work, readiness registration, training, scientific data,
real-image access or holdout access. No localization improvement has
been measured. The [D-472 proposal](P6_D472_proposal.md) changes the
estimator and tests an injection-dependent spatial contrast directly.
Seek separate authorization for fixed algebra and cost checks first.
Preserve the [decision](P6_D471.md#one-shot-decision), the mandatory
[observational work](P6_D471.md#interpretation-and-mandatory-observational-path)
and sealed v3.
