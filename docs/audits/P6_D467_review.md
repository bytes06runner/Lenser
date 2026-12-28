# D-467 · Review of the foreground light proposal

**PASS for the conditional calculation. BLOCKED for measurement and
geometry.** [Evidence and design](../research/P6_D467.md) ·
[Inputs still needed](../research/P6_D467.md#one-proposed-test-subject-to-approval) ·
[Rights](../data_cards.md#d-467--refsdal-spectroscopy-literature)

Independent reviewers read the draft in the working tree after
`bd023c5` added the [calculator](../../src/lenser/foreground_share.py)
and [fixtures](../../tests/test_foreground_share.py). The draft itself
is part of the subsequent documentation checkpoint. These were reviews
of published evidence and calculations. No reviewer examined telescope
data or supplied an independent galaxy label.

| Check | Finding | Decision |
|---|---|---|
| Astrophysics | The reviewer checked the G1 position in Grillo against the corresponding Granata entry. The latter uses F814W to weight stellar spectra. A velocity dispersion at this location cannot independently establish its brightness. | PASS for the documented dependency. No exposure-level match or flux calibration certified. |
| Observation history | A separate reviewer checked the X-shooter trace, sky and Hubble dependencies and the DEIMOS slits. The independent starting point would have to precede the Hubble-informed extraction and preserve the continuum in the offset frames. | BLOCKED until original coverage, registration, calibration, sky treatment and reuse rights are verified. |
| Mathematics | The reviewer independently projected a convex set of mixtures onto the foreground fraction and compared endpoints with the implementation. An odds-ratio calculation checked band conversion. Component exchange, common scaling, signed features, degenerate cases and invalid inputs were checked. | PASS for enclosing intervals with matched spatial response. The reviewer requested and verified the added zero-continuum condition. No statistical coverage inferred. |
| Interpretation | All reviewers accepted the proposal on its stated conditions and kept execution blocked. An allowed exchange of light within or outside the slit can preserve integrated counts and shift the centre. | A selected aperture cannot certify a component map or an independent population. Retain the full D-466 block and the D-465 admission rule. |

## Reproduce the checks

The network-free checks below use committed parents and exact mathematical
fixtures. The baseline suite passed in a separate checkout without local
science data. Focused checks also covered the parent reports, catalogue
gates and repository hygiene. The network test was disabled. The
research citations were checked separately against arXiv by identifier,
title and first author with the repository bibliography verifier. The
ACS response link is instrument documentation. No paper bibliography
or results archive changed.

```sh
.venv/bin/python scripts/s3_frame_report.py | diff -u docs/generated/P6_frame.md -
.venv/bin/python scripts/s3_frame_links_report.py | diff -u docs/generated/P6_frame_links.md -
.venv/bin/python scripts/s3_identity_reference_report.py | diff -u docs/generated/P6_identity_reference.md -
.venv/bin/python scripts/s3_refsdal_ancestry_report.py | diff -u docs/generated/P6_refsdal_ancestry.md -
.venv/bin/python -m pytest -q tests/test_foreground_share.py tests/test_s3_refsdal_ancestry.py tests/test_s3_identity_reference.py
```
