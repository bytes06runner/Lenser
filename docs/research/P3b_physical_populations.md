# U4 design note: physically normalised dark-matter populations (P3b, D-036)

Date: 2026-11-16 (Account B). Status: design + implementation with tests; no model is evaluated on it (P4/P5).

## Why

DeepLenseSim's CDM class (and our `deeplensesim_model_I` preset) puts exactly 25 point masses with a shallow
mass function near the ring (P2 findings H3, `docs/research/P2_findings.md`). Claim C2 of the centrepiece asks
whether the benchmark's cold-dark-matter class is easy only because of these unphysical clumps. That can only
be tested with a population whose number, masses, profiles and positions follow cold dark matter. pyHalo is the
standard tool for this in the lensing literature (it is what DeepLenseSim's Model IV and the cited population
studies use).

## What pyHalo gives

`pyHalo.PresetModels.cdm.CDM(z_lens, z_source, ...)` returns a *realization*: a list of truncated NFW
(`TNFW`) haloes inside a double cone around the line of sight. Two populations:

- **subhaloes** of the lens galaxy (at the lens redshift), with abundance set by `sigma_sub` (projected number
  density normalisation) and a mass function slope `shmf_log_slope` (default −1.9), masses between
  10^`log_mlow` and 10^`log_mhigh` solar masses, concentrations and tidal truncation from published models;
- **line-of-sight haloes** (field haloes between observer and source), scaled by `LOS_normalization`
  (0 switches them off). pyHalo adds negative convergence sheets that keep the mean density right, for the
  subhaloes as well as for the line-of-sight haloes (audit P3 L2).

`realization.lensing_quantities()` returns lenstronomy lens-model names, keyword arguments and redshifts.
Haloes at different redshifts need **multi-plane** ray tracing (lenstronomy `LensModel(..., multi_plane=True)`).

## Compatibility (checked 2026-11-16 on this Mac)

- pyHalo 1.5.3 (latest) and 1.4.7-1.5.2 import lenstronomy profiles that lenstronomy 1.14.3 (our pin, D-020)
  does not have. pyHalo **1.4.6** works with lenstronomy 1.14.3 and needs `colossus` and `mcfit`.
  Decision: pin `pyHalo==1.4.6` in a new extra `halo` (moving the lenstronomy pin would change every image and
  break the golden-value test).

## Seeding (our rule 7)

pyHalo draws from numpy's global random state and has no seed argument. Each image therefore seeds that global
state from its own substructure stream (`component_rng(seed, "substructure")`) inside a context manager that
saves and restores the global state. The same image seed always gives the same realization (tested), and the
lens, source, exposure and noise streams are untouched (pairing still holds for those ingredients).

## Settings added to the simulator (all default to the DeepLenseSim recipe, so nothing existing changes)

| Field | Meaning | Default |
|---|---|---|
| `substructure_model` | `deeplensesim_point_masses` (recipe) or `pyhalo_cdm` | `deeplensesim_point_masses` |
| `pyhalo_sigma_sub` | subhalo normalisation (pyHalo's `sigma_sub`) | pyHalo default 0.025 |
| `pyhalo_log_mlow`, `pyhalo_log_mhigh` | halo mass range (log10 solar masses) | 7.0, 10.0 (7.0 chosen for cost; D-039) |
| `pyhalo_los_normalization` | line-of-sight haloes (0 = subhaloes only) | 0.0 |
| `pyhalo_cone_arcsec` | rendering cone opening angle | set from the field of view |
| `pyhalo_log_m_host`, `pyhalo_c_host` | host halo mass and concentration (audit P3 H1) | the image's own lens mass; concentration derived by pyHalo |

Only the `cdm` class changes; `no_sub` stays smooth; `axion` keeps the DeepLenseSim vortex (pyHalo's ULDM model
is a separate, later option and would need its own note).

## Checks (tests)

1. Same seed → identical realization and image; different seeds → different realizations.
2. The global numpy random state is the same before and after drawing a realization.
3. With `pyhalo_los_normalization = 0` every halo sits at the lens redshift.
4. A larger `pyhalo_sigma_sub` gives more subhaloes on average (sanity of the normalisation).
5. The default preset is unchanged (golden-value test still passes).

## Open questions for P4

- Which `sigma_sub` and mass range define the "physical CDM" rung, and whether line-of-sight haloes are a
  separate rung (U7 dose-response: `sigma_sub` and `LOS_normalization` are natural severity axes).
- Whether the three-class task stays meaningful if the physical CDM signal falls below the information limit
  for most images (master plan risk). That would itself be a finding, measured with `lenser.information`.
