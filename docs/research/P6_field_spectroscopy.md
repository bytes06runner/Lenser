# D-450 · Does spatial spectroscopy settle the galaxy positions?

## Scope before calculation

Use the [D-450 question](P6_D450_plan.md) and the shorter wavelength
interval already stored by [D-449](../generated/P6_field_passbands.md).
Do not repeat the filter calculation. Read published methods and
instrument specifications only. No observation files, archive queries,
object matching, empirical fitting, detector work or holdout access.

- Check whether each published instrument setting spans that interval.
  Use [MSA-3D](https://arxiv.org/html/2408.08350) for EGS slit stepping, [GO-7014](https://arxiv.org/html/2612.24664)
  for EGS integral-field observations
  and [ESO KMOS manual, spectral bands](https://www.eso.org/sci/facilities/paranal/instruments/kmos/doc/KMOS_User_Manual_P97.pdf#page=18)
  for the common YJ range relevant to UDS. Use endpoint margins only.
  These do not measure sensitivity or certify usable wavelength samples.
- For illustration take distinct printed redshifts near unity with
  H-alpha coverage in the MSA-3D target table. Report the wavelength
  implied by each printed value. Check sensitivity to rounding at half
  a last printed digit. This is an illustrative convention, with no
  claim of a spectroscopic confidence interval. No survey yield or
  per-object match is inferred.
- Separately test what an exact spatial measurement must preserve
  to identify a fixed component's centre. Use algebraic tests only.
  Distinguish a property of a proposed linear operator from an
  observed galaxy, a multi-component assignment or a noise guarantee.
