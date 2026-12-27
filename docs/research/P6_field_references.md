# D-446 · Check for an independent position reference

**Documentation review only.** Apply the [evidence requirements](P6_D446_plan.md)
to the published products below. We need an independently validated
position for the same extended source as measured by the original
[3D-HST detection procedure](https://doi.org/10.1088/0067-0049/214/2/24).
Reference-frame alignment, identification of a galaxy component and
calibration of the combined-image estimator are distinct questions.

| Product | What the documentation supports | Missing for Lenser |
|---|---|---|
| [CEERS HST HDR1](https://ceers.github.io/hdr1.html), EGS | Improved Gaia-frame HST mosaics. Input programmes include GO-12063 and GO-12177, also in the original inventory. | Programme overlap prevents certification under the existing exclusion rule. A new reduction does not establish independent photons. |
| [CEERS PR1.1 photometric catalogue](https://zenodo.org/records/11658282), EGS | Selection on JWST F277W, F356W and F444W. | Those bands can weight individual knots differently from the Hubble near-infrared detection stack. No validated transformation of extended centroids to the required definition established here. |
| [ASTRODEEP-JWST](https://arxiv.org/abs/2409.00169), CEERS and PRIMER-UDS | Sources detected on F356W and F444W stacks. The authors describe alignment of HST F160W to JWST F150W and then of other HST images to F160W. | Registration offsets do not calibrate errors on individual extended components. Reusing a fitted transformation for validation can couple errors. |
| [Gaia DR3](https://gea.esac.esa.int/archive/documentation/GDR3//Data_analysis/chap_cu4eo/sec_cu4eo_intro/), frame control | The pipeline is optimized for point sources and also processes some extended sources. | A frame reference alone does not identify which component supplied a blended near-infrared centroid. No candidate-level Gaia coverage or galaxy transfer is assumed. |

The JWST light in a separate exposure is physically distinct from
the HST light. That does not make a position in another filter a
measurement of the same quantity. Conversely, sharing a global frame
does not prove an error of any particular size. Its contribution
must be measured or conservatively bounded.

## Version and registration checks

The [published CEERS catalogue](https://doi.org/10.3847/1538-4357/ae6f13)
uses a detection combination of F150W, F200W, F277W and F356W.
It is distinct from the PR1.1 product above. Neither detection
definition is the noise-equalized HST F125W, F140W, F160W stack.
In UDS the [Dawn JWST Archive processing notes](https://dawn-cph.github.io/dja/imaging/v7/)
describe PRIMER visit registration against an F444W mosaic
tied to a Hyper Suprime-Cam optical catalogue. This alternative
alignment deserves consideration as a frame diagnostic. It does
not supply a calibrated positional error for a resolved HST
source or guarantee that the same knot was selected.

## Decision and evidence needed

No reviewed release demonstrated both an equivalent measurement
and independently validated uncertainty for our galaxies. This is
a limited review of documented products, not an assertion that
such a reference cannot exist. No source rows, coverage estimates
or images were acquired in the review. See the [independent
check](../audits/P6_field_references_review.md).

**Stop before fitting or assigning sources.** The missing evidence
is an uncertainty calibration for positions of extended sources
measured with the actual combined detection procedure. A candidate
reference must document its own errors, shared calibration and
exposure history, matching component and PSF treatment, selection,
blend behaviour, and tests on separate alignment and validation
populations. The [requirements](P6_D446_plan.md) remain in force.

## Reopen only with new evidence

The shortest useful next step is a documented calibration or
independently checked bound for the **relative positions used by
the identity screen**. Specify the relevant pairs and frames.
Within one common coordinate system a purely uniform translation
cancels in a separation. Across systems it need not cancel. Spatial
distortion, deblending and morphology errors need their own bounds
even within a frame. Do not substitute a nominal pixel scale,
source shape or global alignment residual.

Before any new data request, identify a specific reference with
the measurement definition above or a validated equivalent.
Show why any proposed mapping and error bound transfer to each
field. Record which separations would remain unresolved. If none
is evidenced, leave the screen closed. Do not repeat the same
coverage exercise, optimize a threshold to recover the group
target, or reopen retired galaxies.
