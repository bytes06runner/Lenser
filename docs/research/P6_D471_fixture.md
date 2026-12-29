# D-471 · Excluded fixture registration

**Fixture permission only.** Parent [D-471](P6_D471.md) at
`9b42d8c`. Approval changes the private fixture allocation to a Kaggle GPU
session. It does not authorize learning, calibration, screen blocks,
a detector estimate, a second attempt after a failed scientific check
or access to any real or reserved source. No change to D-435, D-453,
D-458, D-459, D-465/466 or the v3 seal. Refsdal stays closed.

[Approved scope](../../configs/p6_s3_d471_fixture_v1.yaml) ·
[Immutable proposal](../../configs/p6_s3_d471_proposal_v1.yaml) ·
[Entry point](../../scripts/s3_d471_fixture.py) ·
[Lineage](../../scripts/s3_d471_lineage.py) · [Deployment](../../scripts/s3_d471_package.py).

## Freeze before drawing

Use the lightweight tag `d471-fixture-v1` on the reviewed main revision.
Push the tag with its commit before packing. Never move it. Require the
registered proposal digest and unchanged D-267 kernel blobs. The packer
writes a deterministic parentless Git projection of the allowlisted
files using the registered author, time and main hash. Record both
commit IDs. The clean Git receipt refers to the deployed projection.
The parent main hash is in its configuration. Rebuild that exact
projection from the tag when verifying a receipt. Git pack compression
may differ. Check the contents and commit, not compression equality.

The job takes no datasets, checkpoints, earlier outputs or galaxy files.
Its only inputs are the allowlisted source, proposal and fixture settings.
Use the private kernel and a single visible CUDA device for the spatial
algebra. A host can allocate a T4 pair. Record the assigned count and
charge conservatively for the allocation even when only the first device
is used. Keep CPU numerical libraries at one thread. The measured check
has a 900-second ceiling with no extension. Allow installation separately
within a 1200-second session cap, thus at most two thirds of an allocated
GPU-hour for a two-device session. GPU time is a ceiling, not a prediction.
Use the specified Python minor and exact numerical package pins, native
CUDA PyTorch major version and deterministic settings. Record actual
versions, backend and hardware before scientific interpretation. No
automatic CPU fallback. On a setup error before fixtures document the
failure and require a reviewed, separately versioned correction. No
automatic resubmission or seed changes. No job restart after a draw.

## Lineage, rights and separation

The appended sanity entry reserves the master seed. The KDF uses the
literal role `fixture` and block indices in the policy. The registry
split ID is administrative. The pre-draw ledger checks deterministic
addresses without instantiating a generator. Pin the pre-proposal tree,
check configs including the old registry, both Stage 3 bank versions,
M7 paint, literals in scripts and job code, plus permitted development
JSON records for seed, namespace and fingerprint collisions. Recheck
available hashes against the receipt. Exclude reserved and sealed areas
entirely. This checks explicit identifiers in the specified inventory.
It cannot reconstruct records that were never logged. No prior file or
stochastic parent is an input. This fresh, domain-separated construction
is the independence argument for the excluded checks only. Familiar
exponential morphologies are intentional. No new independent galaxy credit.

Each source, lens and noise stream belongs to a single fixture pair.
Within each pair the two labels share one lens, source, detector and
background, with the shared Poisson component defined in D-471.
[Renderer](../../src/lenser/d471_render.py) documents per-stream order,
units and independent cylinder quadrature. Require unique domain addresses
and no repeated component, source, lens, clean or noisy fingerprints except
intended sharing. Save immutable draw descriptors and digests, no images.
The anonymous scorer receives one detached crop with no filenames or
partner metadata. Every method sees the same instrument conventions.

## Frozen checks and failure rule

1. [Spatial](../../src/lenser/d471_spatial.py). Fixed algebra, no
   simulated examples. Check positions including angular wrap, bilinear
   resampling, full pixel disk loss, positive and tied leaders, recipient
   masks, paired and swapped auxiliary derivatives against independent
   double precision calculations. The auxiliary check differentiates a
   hand-set linear head. It does not take a training step or test gradient
   transfer in fitted networks. Run an untrained U-Net on isolated fixed
   arrays with a separate initialization seed. Require exact repetition
   and independence from the order of the other input.
2. Compare unit flux, centred sampling and zero-mass identity. Check
   signed deflections against independent projected mass with the same
   physical constants. Check both marginal noise laws and paired covariance
   analytically. Require all registered optical tolerances on every pair.
   Stop at the first failed pair, before Guarded. Do not replace difficult pairs.
3. [Guarded](../../src/lenser/d471_guard.py). Check anonymous serialized
   crop hashes, fit each crop with the unchanged historical kernel,
   repeat in reverse order without companions, verify fields and coarse/fine bank order
   independently and recompute the decision reductions. Require the
   registered tolerances, identical winners, validity and deterministic
   same-path output hashes. Keep only engineering checks, timings and
   digests. No reported prediction coordinates, scores or accuracy.
4. A missing receipt, timeout, nonfinite value, guard failure, undeclared
   change or failed check blocks progression. Retain partial records.
   No alternative winner or parameter sweep. Even a full pass allows
   only a separate resource and training review. A training estimate
   needs a throughput basis for training itself. Parity alone cannot
   establish that the full screen will fit the budget.

## Replay without generating images

Run the local ancestry and unit checks. Build only at the registered
revision in a fresh output directory. Building does not submit a job.

```sh
.venv/bin/python scripts/s3_d471_lineage.py
.venv/bin/python -m pytest -q tests/test_d471*.py tests/test_s3_d471*.py
.venv/bin/python scripts/s3_d471_package.py logs/private/d471-new-package
```

## Mac execution amendment, before any draw

The owner requested a queue restart and then local execution if still
queued. Kaggle acknowledged cancellation of both queued versions. The
retrieved source and metadata matched each other. No run or scientific
output was observed. Keep the original tag. The new prospective tag
`d471-fixture-mac-v1` authorizes one excluded Mac check. There is no
automatic fallback. The same images may not be regenerated for CUDA.

[Amendment](../../configs/p6_s3_d471_mac_v1.yaml) ·
[Mac launcher](../../scripts/s3_d471_mac.py). Require the pushed clean
revision, the same policy and proposal, same registry, old solver,
renderer and spatial code, and an unchanged stream inventory. Only the
platform, launcher, provenance and output handling change. Use a private
isolated Python environment with the inherited pins and the Mac PyTorch
build. Run on one CPU thread with double precision available for the
algebra. Apple GPU and CUDA execution remain untested. No change to
sampling, optical tolerances, parity requirements or the original
elapsed-time limit. The owner's explicit local request applies only to
this check. Use scoped sleep prevention during execution.

The local launcher projects the committed allowlist plus the amendment
into a new temporary repository. The untracked local receipt directory
is created exclusively. Store the draw descriptors separately and keep
them private. Publish only the engineering receipt with its provenance,
stream and content hashes and the hash of the local ledger. Separate
hardware metadata and memory units for Darwin. Do not repeat a draw
or use the fixtures to estimate accuracy.

For audit after execution, use the Mac receipt reader with `--mac`.
It rechecks both frozen revisions. The older GPU receipt path has no
authority over this decision. The full training and observational
requirements remain unchanged.
