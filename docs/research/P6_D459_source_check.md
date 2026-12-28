# D-459 follow-up · A real test of galaxy identity

**BLOCKED at the reference stage.** The strongest new lead is the
MUSE Lensing Clusters inspection database. The public redshift list
alone cannot establish whether two bright patches belong to one galaxy.
No independent cohort has qualified. The next useful input is the
validation record below. No detector experiment follows from this review.

[Parent decision](P6_D459_director.md) · [Eligibility](P6_D435_plan.md) · [Identity requirements](P6_field_spectral_overlap.md#evidence-required-to-reopen)

## Best lead for a curator to check

Use **MACS J1206.2−0847** as a concrete example for the curators of
the [MUSE cluster atlas](https://doi.org/10.1051/0004-6361/202039462).
It has [CLASH Hubble imaging](https://archive.stsci.edu/prepds/clash/)
including [ACS F814W](https://arxiv.org/html/2012.03959#S2.SS1),
a [catalogue DOI](https://doi.org/10.26093/cds/vizier.36460083)
and a [field-specific schema](https://vizier.cds.unistra.fr/viz-bin/w/VizieR-3?-source=J%2FA%2BA%2F646%2FA83%2Fmc1206).
The counts in [Richard et al., table 4](https://arxiv.org/html/2009.09784#S3.SS9)
are redshift measurements. Even the total for this field falls below
the [full combined minimum](../generated/P6_field.md#fixed-planning-targets)
if every admitted source needs its own listed spectrum. Use this field
to ask about atlas-wide validation. Do not infer geometry yield or pool
clusters on the assumption that their errors are interchangeable.

**Why this lead is useful.** The [extraction and inspection procedure](https://arxiv.org/html/2009.09784#S3.SS3)
includes a search for emission peaks directly in the spectroscopic cube.
The team also reviewed clumpy galaxies that Hubble split into several
entries. They [stored inspection decisions before reaching consensus](https://arxiv.org/html/2009.09784#S3.SS5).
The inspection cut for Hubble candidates depends on exposure time.
The interface shows both Hubble and spectroscopic views. Merging occurs
during inspection. We cannot infer that the database retained the
original component list or that reviewers were blind to either method.

**Why the final catalogue fails the independence test.**

- Hubble positions help define apertures for prior-based spectra. Reviewers
  normally keep the prior source on a clear match, and can merge regions
  and re-extract spectra. Thus the catalogue's origin and redshift flags
  cannot reconstruct all attempts or a blinded reference. Restricting to
  line-only detections would omit real galaxies without strong lines.
  The [earlier MACS1206 analysis](https://arxiv.org/html/2009.09784#S3.SS7.SSS4)
  used the same MUSE observations.
- In [Chen et al., sections 2.1–2.2](https://arxiv.org/html/2012.03959#S2.SS1),
  the authors could not determine whether B1 and B2 were separate
  galaxies or star-forming regions in one host. [A single blended spectrum](https://arxiv.org/html/2012.03959#S4.SS3)
  covered both. The authors registered
  MUSE to Hubble. This illustrates both ownership ambiguity and a
  shared coordinate frame. It says nothing about the prevalence of
  this error. [CLASH-VLT](https://arxiv.org/pdf/1307.5867#page=3)
  checked redshift reliability with duplicate observations. That
  checks velocity measurements, leaving broadband light assignment open.
- The [published products](https://arxiv.org/html/2009.09784#S3.SS9)
  and release description do not establish a complete independently
  labelled record of misses, splits and swaps. A pre-consensus log
  would recover the history of the decisions only if complete.
  Even then, an independent reference is still needed.

## Cross-checks that change the choice

| Candidate | Empirical evidence | Why it cannot replace the reference |
|---|---|---|
| [Abell 370 outskirts](https://doi.org/10.1093/mnras/stac418) | [Pilot-WINGS, section 3](https://academic.oup.com/mnras/article/514/1/497/6596879) uses a spectral search as well as Hubble priors and merges duplicate detections. | Prior extraction uses Hubble masks. [CANUCS](https://arxiv.org/html/2506.21685v1#S4.SS7) combines new spectra with literature measurements including MUSE. A second catalogue entry does not certify another exposure. Trace individual origins before claiming independence. |
| [Coma ACS DR2.2](https://archive.stsci.edu/prepds/coma/datalist2.2.html) | F814W profiles are available. The [image catalogue](https://arxiv.org/pdf/1005.3300#page=6) documents residual fragments around large galaxies after subtraction. | [Spectroscopic completeness](https://arxiv.org/pdf/2504.05616#page=5) uses galaxy counts in magnitude bins. That denominator cannot certify missing companions or discarded fragments in the Hubble sample. |
| [MaNGAObj](https://doi.org/10.3847/2515-5172/ac9282) | Real resolved spectroscopy and explicit visual removal of duplicate targets. | The [selection order](https://arxiv.org/pdf/2212.02677#page=3) removes apparent fragments before spectral classification. This leaves the error rate among rejected components unknown. Independent verification of rejects, transfer to Hubble and [annotation rights](https://github.com/jlsteffen/MaNGAObj) remain unconfirmed. |
| [STAGES](https://arxiv.org/pdf/0811.3890#page=8) | Dedicated tests of galaxy splitting and merging. | The detection image uses F606W. It cannot satisfy our fixed F814W requirement on its own. |

## Single resource request for owner review

[Unsent draft](../upstream/D459_atlas_request.md). Ask whether an atlas-wide
independent validation exists **alongside** the inspection history. A
methods link, data dictionary and rights statement suffice for the
initial review. Positive evidence must cover all of the following.

1. Sample sky regions without conditioning on either extraction,
   including agreement cases and empty detections. Preserve independent
   identifiers and every original decision, including faint rejects,
   merges, splits, missing or line-free neighbours, competing matches and
   failures. Include known knots within a single galaxy and true projected
   pairs, including neighbours with similar redshifts. Keep every
   admissible joint line assignment and bound the motion of each
   tracer relative to its host. Require adjudication independent of the two pipelines. Model
   shared inputs explicitly.
2. Require signed F814W position and light-assignment errors, covariance
   between components and exposures, background and missing outskirts,
   tracer offsets and uncertainty in transformations. Check actual
   coverage by field, repeat support, depth, separation, contrast and
   morphology. Require independent real-light calibration and upstream
   recovery controls. Require simultaneous upper bounds on unsafe
   admissions across independent validation blocks under the [joint risk criteria](P6_field_capacity.md#what-evidence-would-change-the-decision).
3. Establish versioned rights separately for images, annotations, spectra
   and models. After review and approval, check prior footprints and
   ancestry. Bound spatially varying shear and magnification, their
   uncertainties and foreground subtraction errors before using any
   galaxy as an unlensed source. Group repeated images, aliases, twins and shared dependencies.
   Reject uncertain assignments. Check [photometry and shape limits](P6_field.md#population-and-precision),
   PSF, noise, content duplicates and twin fits at separately approved
   ingest. Preserve every exclusion.

**Decision rule.** If only the merged list, manual review log or
redshift confidence is available, stop. No new empirical work until the
reference, prior-use audit, qualified group minimum, approved allocation,
disjoint calibration and evaluation groups, registration and compute
budget all pass. The [D-459 test](P6_D459_director.md#4-single-next-empirical-question)
still compares fitted rays against supplied smooth rays after refitting
the source on identical visible pixels. Keep the [existing threshold](../generated/P6_D459_geometry.md)
and disjoint evaluation requirement. A pass would justify testing a
lens correction. A blind recovery gain at controlled false alarms
would still require the [matched experiment](P6_D453_comparison.md).

This targeted documentation review began at `ac121b4`. The release host
and CDS ReadMe could not be retrieved directly during this check. The assessment relies
on the paper and indexed catalogue documentation. No record-level data,
field screen, prior cohort, training or sealed material was used.
