# D-471 · Independent design review

**GO to request the fixture check. BLOCKED for execution.** The reviewers
examined a design and deterministic arithmetic only. No empirical parity,
new data, realized false-alarm rate or performance has been verified.

[Protocol](../research/P6_D471.md) · [Proposed parameters](../../configs/p6_s3_d471_proposal_v1.yaml) ·
[Derived gates](../generated/P6_D471_design.md)

| Check | Evidence | Disposition |
|---|---|---|
| Astrophysics | Source harmonics, normalization, parent mass, shot covariance, [optics](../../src/lenser/source_grid.py) and [null fit](../../src/lenser/positive_refit.py) | PASS for design. Explicit fixture overrides, observed weights, first solution, continued-fit check and deliberate convolution order and lens-model mismatch. Optical convergence and deflection parity still required. |
| ML identification | [D-262](../../src/lenser/arc_choice.py), [D-310](../generated/P6_arc_partner_transfer.md), [D-412](../research/P6_arc_lens_rivals.md) and proposed loss | PASS for an internal distinction. An additive paired loss can cancel under permutation. A control index that selects an injected logit can change the gradient. Freeze the active-rival term and compare both nominations at identical weights along both trajectories. No literature-wide novelty claim. |
| Baseline | [D-267 kernel](../../src/lenser/arc_null.py) and [bank](../../src/lenser/arc_scale.py) | PASS for the specification and archived settings. Prior runner depends on old material. Carry only reviewed numerical constants to a new adapter. Guarded scores are unchanged by design. Ties and calibration are common pilot rules. D-429 uses privileged inputs. No adapter, independent spatial implementation or parity result yet. |
| Statistical independence | [Arithmetic](../../scripts/s3_d471_design.py) and [tests](../../tests/test_s3_d471_design.py) | PASS for a conditional screen. Independent SciPy inversion verified all ranks and adjacent count boundaries and checked joint attainability. Calibration and screen smooth marginals must match. The lift guard can fail even with equal marginal lift rates. Passing probabilities are unknown. |
| Prior use and rights | [Inventory](../generated/P6_arc_source_inventory.md), [data cards](../data_cards.md#d-471--read-only-method-inspection) and [D-453](../research/P6_D453_comparison.md) | PASS for exclusions and source inspection. Stage 3 streams extend beyond the split registry. Prior clump-count ranges can overlap. Require a manifest review, within-role checks and transitive grouping before any release. No completed lineage reconciliation or external implementation clearance claimed. |

## What was checked

The review used separate readers for physics, statistics, model design
and provenance. The model review rejected inferring blind performance
from selected disks. It also prompted a separate static ancestry check
and rejection tests for guard score, sampling and null-vector drift.
The [ancestry test](../../tests/test_s3_d471_ancestry.py) hashes only
the named development record and parses its provenance header. The
proposal calculator needs only the YAML file. A final separate reader
confirmed this separation and the score, initial-vector and sampling
guards. The ancestry test now requires the exact solver and source-fit
key sets so dropping a field also fails. No historical map feeds it.

The DeepLense and PyAutoLens source files linked in the protocol were
checked against pinned Git tree entries as raw bytes. Newline conversion
initially changed a local comparison of the study scripts. Comparing the
original bytes resolved it. The installed lenstronomy distribution supplied
the third implementation and its licence. The cited bibliography entries
passed the repository's online verifier in scope. No paper changes.

## Offline replay

From the repository root with the project environment, run

```sh
.venv/bin/python scripts/s3_d471_design.py | diff -u docs/generated/P6_D471_design.md -
.venv/bin/python -m pytest -q tests/test_s3_d471_design.py tests/test_s3_d471_ancestry.py tests/test_arc_null.py tests/test_arc_scale*.py tests/test_localization_pilot.py tests/test_repo_hygiene.py
.venv/bin/python scripts/verify_bib.py docs/research/P6_D471.bib
make verify-bib PY=.venv/bin/python
```

For online title checks, append `--online` to the verifier and use the
D-471 bibliography plus entries `ostdiek2020`, `tsang2024`,
`nightingale2022` and `birrer2018` from the existing paper bibliography.
No run command for a detector is provided. Approval, provenance clearance,
registration and a separate implementation audit are outstanding.
