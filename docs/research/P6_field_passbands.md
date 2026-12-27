# D-449 · Can Webb predict a Hubble centre?

## Scope fixed before the calculation

Use the [D-449 plan](P6_D449_plan.md) and [D-448 estimator](P6_field_centroid.md).
This is a published-specification sensitivity calculation. Do not acquire
curves, images, source catalogues or new exposures. Do not fit spectra,
measure positions, assign sources or change the detector.

- Use the common F115W, F150W and F200W short-wave sequence listed by
  [CEERS](https://ceers.github.io/dr06.html) and [PRIMER](https://primer-jwst.github.io/observations.html).
  Form the union of their published detector-average
  [NIRCam half-power intervals](https://jwst-docs.stsci.edu/jwst-near-infrared-camera/nircam-instrumentation/nircam-filters).
  Calculate only the internal intervals between these nominal bands.
  This selection probes the wavelengths around the Hubble stack. It
  does not describe every programme, filter, pointing or detector.
- Locate line centres for the Balmer lines H-alpha and H-beta and the
  stronger optical [O III] doublet member using the [SDSS vacuum line
  table](https://classic.sdss.org/dr7/algorithms/linestable.php). These
  are stress cases. Use $z=\lambda_{obs}/\lambda_{rest}-1$ and preserve
  rational arithmetic on the printed endpoints. No redshift or line
  strength is assigned to any object.
- Check sensitivity to uncertain response with algebra fixtures only.
  Distinguish a possible spectral ambiguity from a demonstrated position
  error. No binary pass or fail for individual galaxies is available
  from an interval between nominal filter edges.
