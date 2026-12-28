# D-455 · When can spectra distinguish overlapping galaxies?

**Decision · Keep the independent sample closed.** A spectrum can
challenge the idea that two bright patches belong to the same galaxy.
The reviewed work shows examples of genuine neighbours, unrelated
projections and bright knots within a single object. It does not establish
which of the required [cases outside strict repeat support](../generated/P6_field_capacity.md)
have independently attributed spectra. No physical identities were assigned.

[Method implementation](../../src/lenser/spectral_overlap.py) ·
[Tests](../../tests/test_s3_field_spectral_overlap.py) ·
[Independent review](../audits/P6_field_spectral_overlap_review.md)

## What is new here?

[D-450](P6_field_spectroscopy.md) asked whether a spectral map fixes a
galaxy's light centre. Here the question is narrower. Can the spectra
rule out a **single host** for two patches, even when the correct
ownership of the light is uncertain? This is a conditional exclusion
test. It cannot accept a galaxy into the study.

[D-454](P6_field_capacity.md) counted rows with opportunities for a
specific later Hubble visit pair. Outside that support does not mean
unobserved. Nor does a pair count from another survey certify any
intersection. To count even potential evidence, we would need the same
field, footprint, optical roster, deblending version, component links and
the complement of the D-444 paired mask at the stated margin. There is
no such validated crosswalk in the evidence reviewed. The repeat mask
would define a validation stratum, never the truth labels.

## Direct checks of published pair evidence

| Evidence | What it adds | Why no groups can be credited |
|---|---|---|
| **Both fields** · [Shah et al., Table 1](https://arxiv.org/pdf/2010.02710#page=9) and [sections 2.4–2.5](https://arxiv.org/pdf/2010.02710#page=6) | The compilation includes spectroscopic pairs in EGS and UDS. In the separate UDS and COSMOS observations reported jointly, secondary slit detections included companions and projected sources. | Close separations are underrepresented. The compilation includes Hubble grism measurements. In the UDS and COSMOS subsample, photometric estimates helped identify some single lines. Neither the merger selection nor the total count measures recovery of difficult optical blends. |
| **Both fields** · [Silva et al., sections 2.2–2.4](https://arxiv.org/pdf/1809.09796#page=4) | Searching for peaks in Hubble images recovered candidate pairs that were a single 3D-HST entry. The team re-extracted photometry for unresolved components. | A useful way to flag missed alternatives, but the same imagery and partitioned fluxes inform the new photometric redshifts. Peak selection and cuts against clumps do not create an independent truth roster. |
| **AEGIS** · [DEEP2, sections 11–13](https://arxiv.org/abs/1203.3192) and [redshift comment definitions](https://vizier.cfa.harvard.edu/vizier/ftp/cats/2/301/fits/comments.html) | A superimposed spectrum can contain different redshifts while the recorded value can be either one. An offset secondary need not have a recorded redshift. | Treat `supser` and `offser` as ambiguity indicators. A secure primary or missing secondary entry cannot establish that every patch has a distinct spectrum. The survey-wide warnings are not rates for AEGIS. |
| **UDS** · [VANDELS final release, Table 1](https://arxiv.org/pdf/2101.07645#page=4) and [secondary objects](https://arxiv.org/pdf/2101.07645#page=7) | The release includes secondary targets detected by chance, some with secure redshifts. | The analysis excludes these objects. A secure secondary count does not specify pairs with both traces securely tied to the optical components. |
| **UDS** · [Wardlow et al., section 4.1](https://arxiv.org/pdf/1806.05193#page=9) | Resolved CO observations in a blended submillimetre system give a concrete example of separate emitting components. | The inferred velocities depend on line identification. Molecular gas traces different light and the separation and selection differ from the close Hubble cases. No optical assignment or position bound follows. |

A useful negative control comes from [Wilson et al., pair vetting](https://arxiv.org/pdf/1808.09978#page=5).
The MOSDEF team removed an apparent pair after finding a bright knot
in extended light and a tilted spectral feature without a clear split.
This is a survey example, without a claim about a particular Lenser
field. Conversely, [KMOS3D, section 5.1.2](https://arxiv.org/pdf/1909.11096#page=12)
found extra emitters, often with only one line or partial spatial coverage.
Neither failure mode is captured by counting catalogue redshifts.

## A conservative test for future measurements

Work with a dimensionless wavelength factor, `1 + z`. Successive shifts
multiply ([Davis et al., equations 17–18](https://arxiv.org/pdf/1907.12639#page=4)).
For each admissible joint identification of spectral lines and sky
components, let a line have the following simultaneous intervals.

- `[l,h]` bounds observed wavelength divided by the proposed rest
  wavelength. Include measurement, frame and calibration uncertainty.
- `[a,b]` bounds the line's local factor relative to its host systemic
  factor X. Include tracer offsets and internal motion. A [study of
  clump kinematics](https://arxiv.org/abs/1011.5360) motivates these
  terms but provides no universal envelope.

All endpoints are positive. The prediction `X × [a,b]` intersects
`[l,h]` exactly for `l/b ≤ X ≤ h/a`. Intersect across lines assigned
to the same patch. Call the two resulting intervals `[L₁,H₁]` and
`[L₂,H₂]`. The smallest ratio of the larger systemic factor to the
smaller one in this relaxed box is

    R = max(1, L₁/H₂, L₂/H₁).

Overlapping intervals admit equal factors. Disjoint intervals attain
the minimum at the closest endpoints. Minimize R across *joint*
assignments. Do not combine incompatible alternatives or keep only
the most convincing line interpretation. A strictly common wavelength
multiplier cancels. Differential calibration, trace overlap, slit
illumination and shared extraction errors still need bounds. A box
that contains the true joint set can weaken an exclusion safely.
Unvalidated pointwise intervals do not provide simultaneous coverage.

| Return from `minimum_ratio` | Meaning |
|---|---|
| `None` | Incomplete alternatives, an unresolved counterpart, no lines, or even one internally inconsistent component. Revisit the assumptions. Never turn a failed fit into an exclusion. |
| Unity | Some relaxed assignment permits a shared factor. Distinct galaxies at similar redshift remain possible too. |
| Above unity | Conditional on the supplied coverage and assignments, no shared factor fits both patches. The ratio is neither a probability nor a velocity. |

The function accepts exact positive rational inputs, with no catalogue
reader, motion threshold or default completeness assumption. Future
measured intervals would need conservative outward rounding. The caller
must substantiate completeness externally. No galaxy spectra were scored.

## Why even incompatible spectra cannot clear a catalogue split

Consider two projected emitters. A catalogue may split the nearer
galaxy into knots while the farther emitter supplies a spectral line
through the same aperture. The spectra can disagree even when both
catalogue rows belong to the nearer galaxy. That alternative must be
retained as unresolved. The [3D-HST extraction](https://arxiv.org/html/1510.02106#S3.SS6)
uses the photometric segmentation. Reusing that assignment to certify
itself would hide exactly this failure.

Even distinct components can share pixels, calibration or a third
ambiguous neighbour. Preserve the [connected-group and quarantine
rules](P6_D437_plan.md). No spectral exclusion splits a group, recovers
a missing neighbour, proves isolation or determines the [Hubble light
centre](P6_field_centroid.md). The original [capacity bounds](../generated/P6_field_capacity.md)
remain unchanged.

### Evidence required to reopen

Require a new, rights-cleared recovery record with the following
information before considering any intake. No repeat survey or
acquisition is authorized here.

- Freeze independent trace-to-light associations, exposure and reduction
  ancestry, signed position errors, calibration coverage, plausible
  line identities and tracer-specific motion bounds. Preserve raw
  alternatives for untargeted, unresolved and line-free neighbours.
- Validate against a truth roster defined without the disputed masks.
  Include known same-host knots, projected doubles, near-redshift pairs
  and missing components. Test both fields separately inside and outside
  repeat support. Report unsafe exclusions, missed neighbours, swaps,
  quarantines and usable coverage over all attempts. Do not borrow
  performance from an easier stratum without a validated transfer.
- Retain [D-454's simultaneous risk requirements](P6_field_capacity.md#what-evidence-would-change-the-decision)
  and the [D-453 comparison safeguards](P6_D453_comparison.md).
  Only a positive evidence review can precede an approved crosswalk.
  If no qualifying reference is available, stop. Keep the detector,
  retired scenes and sealed holdout untouched.

### Verification

```sh
.venv/bin/python -m pytest -q tests/test_s3_field_spectral_overlap.py
```

The fixtures exercise algebra only. No field statistics, acceptance
thresholds or detector performance were estimated.
