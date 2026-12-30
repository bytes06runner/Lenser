# D-471 · Independent review of the dW feasibility screen

[Protocol](../research/P6_D471_dw.md) · [Approved scope](../research/P6_D471_capture.md#one-feasibility-test-for-owner-approval-only)
· [Limits](../generated/P6_D471_budget.md)

## Before submission

**GO for one submission only, conditional on the matching public tag,
clean projection and available Active Events cancellation.** Runtime
and compiler support remain unmeasured. The following reviews apply
to the new code and disjoint toy controls.

| Review | Evidence | Finding |
|---|---|---|
| Numerical method | [CPU reference](../../src/lenser/d471_tree_cpu.cpp) and [index checks](../../tests/test_d471_tree_index.py) | Independent CPU implementation, toy rational comparisons and mode rejection. Reviewed tree, integer bounds, direct accumulation and inverse mapping. Local compiler differs from hosted GNU. |
| Indexing and order | [Kernel](../../src/lenser/d471_tree.cu) and [controls](../../configs/p6_s3_d471_dw_v1.yaml) | Dense inputs alone are insensitive to reduction order. Added discriminating sparse controls including a cross-tile case, native short depth, ties, underflow and separate multiplication. Independent reviewer verified the revised constant divisors for each allowed shape, channel and spatial indexing, pairing, synchronization, ABI and lifetimes. |
| Execution and rights | [Launcher](../../kaggle/jobs/p6_s3_d471_dw/launch.py), [runner](../../scripts/s3_d471_dw.py), [licences](../data_cards.md#d-471--isolated-transparent-filter-derivative) | Required pinned compiler wheels, system tool paths, builtins fingerprint, the native tree's own host instructions, retained GPU listings and setup from launcher start. Static re-review accepted the changes. No assumption of preinstalled compiler packages. |
| Safety and timing | [Packer](../../scripts/s3_d471_dw_pack.py), [supervisor](../../scripts/s3_d471_dw_supervise.py), [tests](../../tests/test_d471_dw.py) | Independent budget arithmetic and serial block boundary agree. A local submission lock prevents duplicate pushes in this workspace. The alert requires supervised cancellation on the site. No automatic second run. |
| Scientific validity | [Prior closure](P6_D471_capture_review.md) | Only a scheduling decision is possible. No attribution of prior errors, training release, accuracy improvement or real-galaxy claim. |

Review does not establish hosted compatibility. Check the service's
terminal record, build, returned source, all output digests, instructions
and both clocks before interpreting the time. Preserve failures.

## After submission

**INCONCLUSIVE for cost. PASS for cancellation and source integrity.**
[Operational record](../generated/P6_D471_dw.md) · [reader](../../scripts/s3_d471_dw_report.py)
· [closed receipt](../../results/p6/s3_d471_dw_v1.json).

Independent reviewers compared the returned private version with the
registered source at `652df3b`. They checked the digest of every
projected file, the launcher, image metadata, private setting and empty
attachments. The archive reader also verified the parentless Git tree.
The image field establishes the requested configuration only.

Each reviewer checked the recorded cancellation request and acknowledgement
against the issuance clock and the separate final status. The web panel
showed Cancelled with no active jobs. The status polls showed only queue
and cancellation states. Kaggle listed no output files. The registered
monitor lacked the SDK terminal spelling `CANCEL_ACKNOWLEDGED` and kept
polling. The operator stopped only the local poller after repeated
acknowledgements and a separate status query. Its termination signal
does not indicate an error in the remote computation. Keep this
limitation in the record and recognize the SDK spelling in any future
separately authorized supervisor.

The [verifier tests](../../tests/test_d471_dw_receipt.py) reject late
or ambiguous cancellation, conflicting output files, edited hashes,
and any numerical decision from this record. The public receipt stores
relative observations and digests. Raw logs and returned source remain
private. Actual GPU usage cannot be inferred. Apply the full registered
reservation. There is no basis for a throughput claim, numerical pass
or rejection of the arithmetic design. The attempt is closed.
