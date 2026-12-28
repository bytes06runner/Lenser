# D-465 · Independent audit of published observation keys

**PASS for observation accounting. BLOCKED for galaxy admission.**
[Decision](../research/P6_D465.md) · [Calculated results](../generated/P6_identity_reference.md) · [Archive](../../results/p6/s3_identity_reference_v1.json)

| Check | Evidence and finding |
|---|---|
| Same parent | The producer at `8a948aa` checked the pinned D-464 graph and observation links. Both row payloads matched their requests and receipts. A reviewer independently rebuilt groups using shared Hubble exposures and ESO observation IDs. |
| Publication keys | A spectroscopy reviewer independently matched the exact MAGNUS cubes and identified a shared MACS0416 block. A separate HTML reader checked fields and proposals against the source tables. The extraction replay now rejects suspicious blank cube rows. The observed continuations include a wrapped programme list with a citation. The manifest was unchanged. |
| Hubble linkage | Independent reviewers reproduced the subset using direct cube-to-exposure edges. A global list of programmes would wrongly admit MACS1149. The listed F814W observation there used a different camera. |
| Broad programme matches | The numerical reviewer recomputed the programme reach, both distinct unions and complement from the saved metadata. A separate reviewer reproduced the sets from the committed archive at `6f59cd8`. These checks cover the [reported counts](../generated/P6_identity_reference.md), including shared fields and empty programme matches. |
| Meaning of the matches | The cluster programme screen includes pointings outside the published cluster list. It is deliberately broader than centre matching. It cannot be used as a sample membership count. A Hubble programme match alone never identifies the published input exposures. |
| Rights and validation | Separate Hubble and MUSE reviews checked release terms, independence and suitability for confusing neighbouring components. The licensed catalogues reviewed lack the required independent validation. No verified rights to the missing adjudication record. |
| Detector and holdout | Untested. No population intake, pixels, spectra, detector run, GPU job or v3 holdout access. |

The [tests](../../tests/test_s3_identity_reference.py) cover transitive
links, ID namespaces, proposal suffixes, ambiguous rows, same-component
but non-adjacent exposures, camera and band selection, and duplicate
programme credit. The [offline replay](../../scripts/s3_identity_reference_report.py)
matched the generated report both with and without the cached metadata.
It checks consistency of the archived manifest. It cannot certify
completeness of the literature or omitted observations.

The paper references and table layout are version-specific. The
arXiv HTML is identified by digest. No equivalence with a later
publication layout is assumed. This is a feasibility audit only.
