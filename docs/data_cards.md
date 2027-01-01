# Data cards

One card per dataset, simulator or reused code. Filled in **P2**, verified by hand
(never assumed from a README). Rule 11: record license/terms and attribution for each.

## Template

```
### <name>
- Source URL / DOI:
- Version or commit:
- License / terms of use (quote the line and link it):
- How to cite (verified reference ID):
- Downloaded on (IST) / by script:
- Files: <path> | size (bytes) | SHA-256
- Classes and counts:
- Image shape, dtype, value range:
- Simulation settings that matter (PSF, noise, source model, substructure model):
- Split used here and the seeds / source IDs per split:
- Known issues:
```

## Status (2026-11-15, P2 in progress)

Numbers and statuses below come from `docs/generated/P2_evidence.md` (E1-E5), generated from
`results/p2/source_check.json`. Cards marked **INCOMPLETE** block the P2 gate.

### DeepLense Model I, II, III datasets — INCOMPLETE (official files unavailable)
- Source URL / DOI: Google Drive links in DeepLenseSim `Model_I/README.md`, `Model_II/README.md`, `Model_III/README.md` (commit `a0c0191`). **All return HTTP 404** (E1, checked 2026-11-15). Already reported upstream (DeepLenseSim issue #5).
- Version or commit: unknown. The generating code for Model III is not in the repository (E2 `hst_branch_missing_in_set_instrument`).
- License / terms of use: none stated for the data. The DeepLenseSim repository is MIT (E3); whether that covers the data files is not stated. Asked in EMAIL-002 (draft).
- How to cite: the DeepLenseSim README links three papers (`alexander2019`, `alexander2020`, `alexander2021`) but does not say which one describes Models I-III; cite the repository URL + commit, and ask in EMAIL-002.
- Downloaded on / by script: not downloaded.
- Files / checksums: none.
- Classes and counts: README claims only (not verifiable without files): three classes (no substructure, axion vortex, CDM point-mass subhalos), per-class train and test counts as stated in the READMEs.
- Image shape, dtype, value range: README claims only: 150×150 (Model I), 64×64 (Models II, III); dtype and range unknown.
- Simulation settings that matter: see `docs/research/P2_findings.md` §2 (noise not added in Models II/III as coded; fixed lens shape; fixed subhalo count; mass-function slope; Einstein-radius formula; no seed).
- Split used here: none yet (D-021).
- Known issues: the above; no seeds, so disjointness is checkable only by content hash.

### DeepLense Model IV dataset — INCOMPLETE (no links published)
- Source URL: `Model_IV/README.md` has empty links.
- Simulation settings: real Galaxy10-DECaLS spiral galaxies as sources from a hand-picked list (count in E2), Euclid-VIS settings in three identical bands, pyHalo CDM and ULDM realisations, train/val split by loop index (same galaxies in both; E2 `model_IV_train_val_split_by_index`).
- License: source images come from Galaxy10 DECaLS; **its terms are not checked yet**.
- Known issues: README says *single channel*, code saves 3 channels (E2).

### GSoC Common Test I data, Kaggle copy `lumijek/deeplense` — CHECKSUMMED (third-party; provenance unverified)
- Source: Kaggle dataset `lumijek/deeplense` (uploaded 2024-02-29 by a third party). Download and extract commands in `configs/p2_inventory_kaggle_lumijek.yaml`. **Not an ML4SCI release**: the uploader states no source and the Kaggle licence field is *unknown*.
- License / terms of use: unknown. Use limited to comparing our P3 baseline with published numbers; not redistributed; not part of any sealed test set. Ask ML4SCI about terms (EMAIL-002) before publishing anything that depends on it.
- How to cite: cite DeepLense (`alexander2019`) and the Kaggle URL with the archive SHA-256; state that it is a third-party copy.
- Downloaded on (IST): 2026-11-15, by `kaggle datasets download` (Srijeet's approval in chat, D-024); inventoried by `scripts/p2_inventory.py`.
- Files: archive size and SHA-256 in `docs/generated/P2_evidence.md` E7; per-file SHA-256 for every `.npy` in `data/manifests/kaggle_lumijek_deeplense.sha256` (committed). Data files themselves are gitignored (`data/raw/`).
- Classes and counts: folders `no`, `sphere`, `vort`; counts per split and class in E7. The mapping `sphere` → CDM-like subhalos and `vort` → vortex (axion-like) is **inferred from the folder names only**; no document from the uploader states it.
- Image shape, dtype, value range: E7 (one channel-first image per file; each image scaled to the range [0, 1]). Exploratory look (not a committed result): far fewer distinct values per image than pixels, consistent with integer photon counts that were min-max normalised, as in a Model-I-style recipe.
- Simulation settings that matter: not documented by the uploader. Image size matches DeepLenseSim Model I, but the copy also **differs** from the Model I files described in the DeepLenseSim README: fewer images per class than the README's train/test counts (E7 vs README), per-image [0, 1] normalisation and float64 instead of raw counts, a leading channel axis, and no axion-mass entry stored with the vortex images. So it is *Model-I-like*, not *Model I*; what made it is unknown.
- Split used here: as provided (train / val). No duplicate images within or across splits (E7).
- Known issues: provenance unverified. A second mirror with the same archive size exists (`dmitriizagorulia/gsoc-deeplense-common`); comparing a sample of its files with our manifest needs a small second download (open question for Srijeet).
- **Provenance lead (2026-11-17, agent-assisted, NOT yet evidence):** an exploratory check (`docs/research/P4_research_public_datasets.md`) compared the listing of the official GSoC Common Test I archive linked from the ML4SCI GSoC test documents with this copy and found every `.npy` entry equal by name, size and CRC32; it also reports an older Kaggle mirror (`amankumar2002/ml4sci-test-1`, 2023). To become evidence it must be reproduced by a committed script (open item). Terms of use are still unknown (EMAIL-002).

### DeepLenseSim (code)
- Source: https://github.com/mwt5345/DeepLenseSim, commit `a0c01910820a1c30593c56e728c7fdb3ac3701b4` (latest on 2026-11-15).
- License: MIT (E3). Reuse with the copyright notice; attribute in the paper.
- Files we inspected, with SHA-256: E2 table.
- How we use it: read-only reference. Our simulator re-implements its Model I recipe and documents every difference.

### lenstronomy
- Source: https://github.com/lenstronomy/lenstronomy; PyPI `lenstronomy==1.14.3` (pinned in the `sim` extra, D-020).
- License: BSD-3-Clause (E3).
- How to cite: lenstronomy papers (Birrer & Amara 2018; Birrer et al. 2021, JOSS) — **enter via scripted search before citing** (rule 5).

### pyHalo
- Source: https://github.com/dangilman/pyHalo. Superseded by the entry *pyHalo CDM populations* below: pyHalo 1.4.6 is installed through the `halo` extra (D-039).
- License: MIT (E3).
- How to cite: to find via scripted search when rung R3 is built.

### Colossus
- License: MIT (PyPI metadata, 2026-11-15). Installed as a pyHalo dependency through the `halo` extra (D-039).

### ML4SCI/DeepLense (code)
- Source: https://github.com/ML4SCI/DeepLense at `0f17e80` (latest on 2026-11-15).
- License: **none detected** (E3). Default copyright applies: read, run and cite only; **no code copied into this repository**.

### lenser.sim DeepLense-like simulations (our own data; primary, D-024)
- Source: `src/lenser/sim/deeplense_like.py` + a committed generation config (`configs/p2_generate_*.yaml`) run by `scripts/p2_generate.py`.
- Version: the git commit and package versions in each generator results file (`results/p2/generate_*.json`); dataset version string `lenser.sim:<preset>:<name>:<image-hash digest>`.
- License: ours (MIT, repository licence). Recipe derived from DeepLenseSim (MIT): attribute DeepLenseSim and its papers.
- Files / checksums: every file's SHA-256 in the generator results file; generated images are gitignored (`data/generated/`).
- Classes: `no_sub`, `cdm`, `axion` (DeepLenseSim's three Model I classes).
- Image shape, dtype: `num_pix` × `num_pix` float32 counts (150 × 150 for the Model I presets).
- Split used here and seeds: each split has its own `split_id`; image seed = `SeedSequence(base_seed, (split_id, class_id, index))`. Disjointness is guaranteed by construction and checked by content hash in every run.
- Runs so far: `timing_v1` (E6): a small sanity and timing run, not a training set. `p3_baselines_sim_v1` (P3 training data, generated inside the Kaggle job, recipe `deeplensesim_model_I`, base seed 20261116, split ids 0/1/2; image-hash digest and disjointness in `results/kaggle/p3_baselines_sim/20261116-0235_18ba9ca/p3_baselines_sim_v1/results.json`; the images themselves are not stored, they are re-made from the seeds).
- Known issues: point-mass subhalos only; Model II/III (Euclid/HST-like) presets not written yet; pixel values do not match DeepLenseSim's files bit for bit (different lenstronomy version, different random numbers).

### lenser.sim instrument-derived settings (U5, D-038; not yet used for any dataset)
- Source: `lenser.sim.deeplense_like.instrument_settings(instrument, ...)`, instruments `euclid_vis` (lenstronomy `Euclid(band="VIS", psf_type="GAUSSIAN", coadd_years=6)`) and `hst_wfc3_f160w` (lenstronomy `HST(band="WFC3_F160W", psf_type="GAUSSIAN")`).
- Every derived value (pixel scale, PSF FWHM, background noise, exposure time, source amplitude for the chosen magnitude) is computed by lenstronomy 1.14.3 at run time and returned in a provenance record; generation configs that use it must store that record in their results file.
- License: lenstronomy BSD-3-Clause (its instrument descriptions are part of the package).
- Known simplifications: Gaussian PSF (not the instruments' real PSF shapes); no lens-galaxy light; smooth Sérsic source; single band.

### pyHalo CDM populations (U4, D-039, host mass fixed in D-044; used only for descriptive information-limit runs so far)
- Source: pyHalo 1.4.6 (`pip install pyHalo==1.4.6`, extra `halo`), https://github.com/dangilman/pyHalo; License: MIT. Dependencies colossus (MIT) and mcfit.
- Used through `substructure_model: pyhalo_cdm` in `lenser.sim.deeplense_like.SimSettings`; settings `pyhalo_sigma_sub`, `pyhalo_log_mlow`, `pyhalo_log_mhigh`, `pyhalo_shmf_log_slope`, `pyhalo_los_normalization`, `pyhalo_cone_arcsec`.
- How to cite: pyHalo's papers must enter through the scripted search before citing (rule 5).
- Known issues: pyHalo has no seed argument (handled, D-039); multi-plane rendering with line-of-sight haloes is slower than single-plane.

### Real-galaxy source candidates (U6; licences recorded by `scripts/p3b_source_licences.py` → `results/p3b/source_licences_v1.json`)
- **GalSim COSMOS real galaxy dataset** (Zenodo, DOI 10.5281/zenodo.3242143): licence as recorded in the results file (CC-BY-4.0 on 2026-11-16); HST ACS F814W postage stamps in two depth cuts (23.5 and 25.2 mag samples, file sizes and checksums in the results file). Preferred U6 source sample: space-based resolution, standard in lensing simulations. Cite the dataset DOI plus the GalSim and COSMOS papers once they enter through the scripted search (rule 5). **Downloaded 2026-11-16** into `data/raw/cosmos_real_galaxy/` (gitignored); the archive's MD5 equals the one Zenodo records; archive SHA-256, per-file manifest (`data/manifests/cosmos_23.5.sha256`) and galaxy-pool counts in `results/p3b/cosmos_inventory_v1.json` and `docs/generated/P3b_evidence.md`. The v1 inventory's stamp sizes predate the neighbour-removal fix (audit L1); the v2 inventory supersedes them.
  - **Private Kaggle copy (2026-11-24, D-139):** the extracted 23.5 sample folder was uploaded as the private dataset `srijeetbanerjee/lenser-cosmos-23-5` (licence field CC-BY-4.0), so Kaggle CPU jobs can render real-galaxy images. Every job checks each file against `data/manifests/cosmos_23.5.sha256` before use. The CC-BY-4.0 attribution (dataset DOI, GalSim and COSMOS papers) applies as for the local copy.
- **Galaxy10 DECaLS** (Zenodo, DOI 10.5281/zenodo.10845026): licence recorded in the same file (CC-BY-4.0 on 2026-11-16); ground-based images, the source sample of DeepLense Model IV. For comparison only. The Legacy Surveys acknowledgement text applies if used.
- **Split rule for U6 (binding):** sources are split by galaxy ID before any image is made; train, validation and every test set use disjoint galaxies (rule 4). Model IV's shared-galaxy split (P2 finding H4) must not be repeated.

### Euclid Q1 Strong Lensing Discovery Engine (U11 real images, secondary set; D-098 to D-104)
- Source URL / DOI: Zenodo record 15025832, DOI 10.5281/zenodo.15025832 (version 0.0.3; concept DOI 10.5281/zenodo.15003116). Underlying data: ESA Euclid Quick Data Release Q1 (DOI 10.57780/esa-2853f3b).
- Version or commit: Zenodo version 0.0.3, as recorded by `scripts/u11_fetch_zenodo.py` in `results/u11/fetch_euclid_q1_v1.json`.
- License / terms of use: the Zenodo record's licence field says CC-BY-4.0 (recorded in the results file), but ESA's Q1 data-credits page (cosmos.esa.int/web/euclid/q1-data-credits) gives CC BY-NC 3.0 IGO with a required credit sentence and the DOI above (`docs/research/P5_real_data_options_2026-11-21.md`). **The stricter terms govern: non-commercial use, credit sentence and DOI in the paper.** Re-check the exact credit sentence by hand before the paper (open).
- How to cite: the dataset DOI and the five Q1 discovery-engine papers listed in the research note; they enter the bibliography only through `scripts/lit_search.py` and `make verify-bib-online` (rule 5). Not cited yet.
- Downloaded on (IST) / by script: 2026-11-21, `scripts/u11_fetch_zenodo.py configs/u11_fetch_euclid_q1_v1.yaml` (resumable, MD5 checked against Zenodo).
- Files: `data/raw/euclid_q1_sled/` (gitignored): `lens.zip` 3,051,362,622 bytes, SHA-256 `bea4734a0f3d74cb68b7fdb17b67456682cf969b7af225dc6e46f59ef370a1b8`; the catalogue and modelling CSVs with sizes, MD5 and SHA-256 in `results/u11/fetch_euclid_q1_v1.json`.
- Classes and counts: no substructure labels exist (real lenses). Prepared (`results/u11/prepared_v1.json`): E1 = 185 grade-A lenses, E0 = 193 empty-sky control patches, E1m = the 59 grade-A lenses with Einstein radius in [1.0", 1.6"].
- Image shape, dtype, value range: VIS 0.1"/pixel cutouts; lens light removed with the published MGE model, cut to 7.5", resampled to the 150 x 150 training grid at 0.05", min-max scaled to [0, 1] (variants: light kept; clipped). Prepared arrays SHA-256 in `results/u11/prepared_v1.json`.
- Split used here: evaluation only (label-free protocol, amendment A3); never used for training or fitting.
- Known issues: pixels 2x coarser than training; the lens-light model is the catalogue's, not ours; only about a third of grade-A radii fall in the training range.

### SLACS lenses and non-lens controls, HST ACS F814W via MAST HAPcut (U11 real images, primary set; D-098 to D-104)
- Source URL / DOI: target list and SIE Einstein radii from VizieR catalogue J/ApJ/682/964 (SLACS, tables 4 and 5; fetched from the CfA mirror); images from the MAST HAPcut service (`https://mast.stsci.edu/hapcut/api/v0.1/astrocut`, 188 x 188 pixels at 0.04"), Hubble Advanced Products sky-cell mosaics.
- Version or commit: HAP products as served on 2026-11-21; per-target zip members and their SHA-256 in `results/u11/fetch_hst_slacs_v1.json`.
- License / terms of use: MAST data are public domain (CC0) with an acknowledgement of HST and STScI requested (archive.stsci.edu/publishing/data-use); VizieR tables carry the CDS acknowledgement (`docs/research/P5_real_data_options_2026-11-21.md`). Re-check both acknowledgement texts by hand before the paper (open).
- How to cite: the SLACS catalogue paper (arXiv:0805.1931 per the research note) and the MAST/HAP acknowledgement; they enter the bibliography only through the scripted search (rule 5). Not cited yet.
- Downloaded on (IST) / by script: 2026-11-21, `scripts/u11_fetch_hst.py configs/u11_fetch_hst_slacs_v1.yaml` (`data/raw/hst_slacs/`, gitignored).
- Files: one zip per target (112 targets: 70 lens status A, 42 non-lens X; all have ACS F814W); every zip member's name, size and SHA-256 in `results/u11/fetch_hst_slacs_v1.json`. Where several F814W sky-cell members exist, the rule of D-104 picks one.
- Classes and counts: no substructure labels. Prepared: H1 = 70 lenses (F814W), H0 = 41 non-lens controls (one excluded automatically), H1n = 19 lenses also in WFC3 F160W.
- Image shape, dtype, value range: 0.04"/pixel e-/s; lens light removed with our own Sersic fit (`lenser.u11.fit_sersic_light`, annulus around the Einstein radius masked), cut to 7.5", resampled to 150 x 150 at 0.05", min-max scaled (variants: light kept; clipped).
- Split used here: evaluation only (amendment A3).
- Known issues: no PSF in the cutouts (a 0.1" FWHM Gaussian is assumed for the light fit); sky-cell overlaps give several candidate members per target (D-104); lens-light subtraction residuals remain.

### Stage-2 K1 real-galaxy check sets (F4 and R4a conditions; D-156)
- Source: rendered on the Mac from COSMOS galaxies (buckets 0-7) with the registered configs; records `results/p6/stage2_data_k1_real_v1.json`; uploaded only as the private Kaggle dataset `lenser-p6-stage2-k1-real` (training and validation files).
- Known issue (P6 audit row 4.4): the training and validation splits of each K1 real-galaxy set share almost all their source galaxies (registered that way; image content hashes are disjoint). This affects only K1's checkpoint choice (best validation NLL), which may be optimistic. K1's test images use held-out galaxies (COSMOS bucket 8, the v2 test bucket), so K1's reported test numbers are on unseen galaxies. K1 is descriptive.

### Hubble Legacy Field GOODS-South · metadata review only, D-435

The [release description](https://archive.stsci.edu/prepds/hlf/)
separates the southern v2.0 mosaics from the v2.1 catalogue.
Credit the HLF team, Illingworth et al. and [Whitaker et al.](https://arxiv.org/abs/1908.05682).
Check product-specific rights under [MAST terms](https://archive.stsci.edu/publishing/data-use)
before use. No product ingested or redistributed. Excluded on sky
overlap before rights clearance. Use of multiband detections and
PSF-matched photometry would change selection. The native ACS
F814W science mosaic has a fine sampling option. Matching pixel
size alone cannot match blur. Resampling correlates noise and
a weight image does not provide its full covariance. See
[STScI guidance](https://hst-docs.stsci.edu/drizzpac). The
[screen](generated/P6_field.md) uses the published field centre,
the all-COSMOS veto and existing U11 target metadata only.

### 3D-HST photometric release v4.1 · candidate fields only, D-436

[MAST release](https://archive.stsci.edu/hlsp/3dhst) ·
[Collection DOI](https://doi.org/10.17909/T9JW9Z) ·
[Skelton et al.](https://arxiv.org/abs/1403.3689) ·
[Release documentation](https://irsa.ipac.caltech.edu/data/COSMOS/images/3D-HST/3dhst_readme_v4.1.pdf).
The MAST high-level science products carry CC BY 4.0. Credit the
3D-HST team and MAST, cite the collection and appropriate survey
papers, preserve attribution and indicate modifications. No
photometric tables or pixels ingested in D-436. Only AEGIS,
GOODS-N and UDS within the [screened caps](generated/P6_fields.md)
are considered. Do not pool aliases from other releases.

The imaging for future consideration is native ACS F814W with
its field-specific PSF, weight map, scale and astrometric solution.
The [CANDELS reduction](https://arxiv.org/abs/1105.3754) describes
the ACS sampling. Verify each product against its header. Do not
assume the photometry grid is the original ACS grid. Account for
drizzle correlations and native blur before applying a second
optical operator. Require separate clearance for any image products.

### 3D-HST optical photometry · catalogue-only check, D-437

Public [MAST 3D-HST products](https://doi.org/10.17909/T9JW9Z),
3D-HST team and MAST, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Skelton et al.](https://arxiv.org/abs/1403.3689) and
[field-specific documentation](https://irsa.ipac.caltech.edu/data/COSMOS/images/3D-HST/3dhst_readme_v4.1.pdf).
Approved catalogue transfer only. The [manifest](../data/manifests/3dhst_v4_1_photometry.json)
records date, exact file URLs, versions, sizes, header and file
hashes. Original ASCII files retained locally without alteration.
The [derived counts](generated/P6_field_photometry.md) apply the
documented optical cuts. AEGIS uses v4.1, UDS uses the v4.2 correction.
GOODS-N lacks the required optical band in this release. No images,
labels, official holdout sources, training or selection assignments.
The near-infrared detection and optical coverage cuts limit the
population. Morphology, aliases and source-level eligibility remain open.

### D-439 · Original detection lists

[3D-HST team via MAST](https://doi.org/10.17909/T9JW9Z),
[Skelton et al.](https://arxiv.org/abs/1403.3689), CC BY 4.0.
The [manifest](../data/manifests/3dhst_detection_v4_0.json)
records the original field-specific ASCII files, lengths,
URLs and digests. Local unmodified copies only. See the
[derived comparisons and transfer totals](generated/P6_field_positions.md).
These near-infrared detection lists cannot independently
calibrate the associated photometric positions. Flag differences
remain unresolved. No masks, science images or model inputs.

### D-441 · HST exposure and visit metadata

The [CADC HST archive](https://www4.cadc.hia.nrc.gc.ca/en/hst/)
provides public observation metadata from STScI, ESAC and CADC.
This research used Canadian Astronomy Data Centre facilities operated
by the National Research Council of Canada with Canadian Space Agency
support. See [archive credits](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/hst/credits.html).
STScI published the visit status reports. Metadata-only use under
the respective public archive access terms. No redistribution of
raw tables or status pages and no additional licence assumed.

[CADC query log](../data/manifests/cadc_hst_d441.json) ·
[STScI visit sources](../data/manifests/stsci_visits_d441.json) ·
[Derived records and transfer size](generated/P6_field_exposures.md).
The local inputs retain the original response bytes. This was a
bounded metadata retrieval. No new object catalogue, masks, pixels,
credentials, holdout data or galaxy IDs are included in these outputs.

### D-442 · Reuse of the frozen Hubble inventory

Same [CADC snapshot](../data/manifests/cadc_hst_d441.json) and
photometric release as D-441. The [schedule](research/P6_field_epochs.md)
documents the visit exclusions and links to STScI. No additional
tables or pixels acquired. Exposure geometry only.

### D-443 · Exposure times

Reuses the D-442 roster and CADC exposure records. Durations are
sums of individual exposure times at candidate centres. No new
data acquired. No pixel-quality or noise estimate.

### D-444 · Position overlap

The D-441 and D-443 input snapshots are unchanged. Coverage is
joined on existing catalogue centres and filter identity. No
additional data or measurements.

### D-445 · Design calculation only

The contrast matrices describe possible measurement designs.
No galaxy measurements or external records were acquired.

### D-459 · Documentary leads only

[BUFFALO at MAST](https://archive.stsci.edu/hlsp/buffalo) lists
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for its Hubble
release, [DOI](https://doi.org/10.17909/t9-w6tj-wp63). If approved,
pin the exact products, credit the team and the Steinhardt and Pagul
release papers as applicable, identify changes, retain licence and
[MAST data attribution](https://archive.stsci.edu/publishing/data-attributions)
and [mission acknowledgements](https://archive.stsci.edu/publishing/mission-acknowledgements).
Check all dependencies separately. The [evidence review](research/P6_D459_director.md)
also discusses EGS and UDS studies. No rights to reuse their underlying
component annotations were established. No data acquired or admitted.

### D-459 · Additional release documentation only

[MUSE Lensing Clusters](https://doi.org/10.26093/cds/vizier.36460083)
and [CLASH](https://archive.stsci.edu/prepds/clash/) are leads only.
No independent component labels, rights for the underlying inspection
history or eligible source lists have been verified. The
[source review](research/P6_D459_source_check.md) links the comparison
records. No catalogue, image, annotation, spectrum or model was acquired.

### D-460 · Public MACS1206 positions

Richard et al. (2021), [VizieR catalogue](https://doi.org/10.26093/cds/vizier.36460083),
[paper](https://doi.org/10.1051/0004-6361/202039462), CDS VizieR via
the Harvard mirror. [Input, URL and hashes](../data/manifests/d460_macs1206.json).
Local scholarly use under the [VizieR terms linked in the response](https://cds.unistra.fr/vizier-org/licences_vizier.html).
No redistribution of the catalogue or claimed rights to inspection
annotations. The initial default-column query was insufficient. Analysis
uses only the complete-column response. The European endpoints returned
errors, and MAST images were unavailable. No pixels or masks used.
The [source limitations](research/P6_D459_source_check.md) remain.
Reserve this cluster and associated families from any later independent
selection or evaluation. Trace any overlapping products before intake.

### D-462 · Public documentation only

[Manifest](../data/manifests/d462_literature_v1.yaml) · [Decision](research/P6_D462.md).
Reviewed published aggregate facts and an STScI program target. No
science arrays, object lists, spectra, masks, labels or models ingested.

- [MAST terms](https://stdatu.stsci.edu/publishing/data-use) describe
  CC0 for most mission data after exclusive access, with exceptions.
  Preserve HST program and [mission attribution](https://archive.stsci.edu/publishing/data-attributions).
  Community products can carry CC BY 4.0 with provider and archive
  credit and terms passed on redistribution. The collection records for
  [FRONTIER](https://doi.org/10.17909/t9kk5n) and [GLASS](https://doi.org/10.17909/t9kg60)
  did not specify item-level rights in the DataCite rights lists checked.
  Confirm the exact release and file terms before reuse. These Hubble
  products differ from the later Webb program.
- [ESO policy](https://www.eso.org/cms/eso-data-access-policy.html)
  retains ESO copyright and gives CC BY 4.0 terms for archive data.
  Check proprietary status, preserve headers and provenance, follow
  program, request and DOI acknowledgement rules as applicable.
- Neither archive policy establishes rights over separately published
  researcher annotations or third-party products. No end-to-end
  rights clearance, physical identity adjudication or allocation.

### D-463 · Public field and exposure metadata

- [MUSEQuBES roster sources](../data/manifests/d463_fields_v1.yaml)
  provide published pointing directions and a population count. Factual
  metadata only. No release rights assumed for spectra, object lists,
  annotations or source images.
- Public HST ACS/WFC exposure metadata from the [CADC HST archive](https://www4.cadc.hia.nrc.gc.ca/en/hst/)
  via [TAP](https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync).
  This research used Canadian Astronomy Data Centre facilities operated by
  the National Research Council of Canada with Canadian Space Agency support.
  [Credits](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/hst/credits.html).
  Public metadata access only. Raw responses remain local in
  `data/raw/d463_tap/`. The [snapshot](../results/p6/s3_muse_fields_v1.json)
  records the queries, retrieval times from local file timestamps,
  payload sizes, hashes, normalized exposure and program IDs, and prior
  metadata digests. [Size](generated/P6_muse_fields.md) counts retained
  CSV payloads only, excluding probes, retries and transport overhead.
- [MAST](https://stdatu.stsci.edu/publishing/data-use) and
  [ESO](https://www.eso.org/cms/eso-data-access-policy.html) rules in
  D-462 still apply to any future ingest. Verify each item, proprietary
  status, required acknowledgement, derivative permissions and reference
  labels separately. No permission to redistribute underlying products
  is inferred. No science files acquired.

### D-464 · Fixed observation inventory

[Predicates](../configs/p6_s3_frame_v1.yaml) ·
[Request receipts and matched product IDs](../results/p6/s3_frame_v1.json) ·
[Payload and exclusions](generated/P6_frame.md)

- HST ACS/WFC F814W calibrated exposure metadata via the
  [CADC HST archive](https://www4.cadc.hia.nrc.gc.ca/en/hst/) and
  [TAP](https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync).
  This research used the Canadian Astronomy Data Centre operated by
  the National Research Council of Canada with support from the
  Canadian Space Agency. [Credits](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/hst/credits.html).
  The [MAST use policy](https://archive.stsci.edu/publishing/data-use)
  covers most released mission data under CC0, with exceptions and
  acknowledgement requirements. Verify individual releases separately.
- MUSE reduced product metadata from the [ESO Science Archive Facility](https://archive.eso.org/programmatic/),
  table [ivoa.ObsCore](https://archive.eso.org/tap_obs/tables).
  [ESO policy](https://www.eso.org/cms/eso-data-access-policy.html)
  retains copyright and provides CC BY 4.0 terms. Preserve headers and
  provenance and follow programme, archive request and DOI credit rules
  for any future authorized use. Public metadata can precede data release.
- The [Frontier Fields table](https://arxiv.org/pdf/1605.06567#page=7)
  supplies exclusion directions only. Earlier inputs retain the D-463
  credits. Raw public CSV files and receipts stay under
  `data/raw/d464_frame/`. Only the derived nominal overlap graph,
  screening counts, exact queries, receipt times and hashes are archived.
  There is no additional licence claim over the tables. Rights for
  independently adjudicated components, including rejects, remain open.
  No image, spectrum or object catalogue was acquired.

The [ID audit](../results/p6/s3_frame_links_v1.json) uses only ESO
observation tokens attached to the existing graph. Same receipt and
terms, no new transfer. No source positions or labels in the graph.

## D-465 · Observation identifiers

The [key inventory](../data/manifests/d465_references_v1.yaml) and
[derived matches](../results/p6/s3_identity_reference_v1.json) reuse
the D-464 CADC Hubble and ESO metadata under the credits and terms
above. Only endpoints of the closed graph enter the derived proposal
maps. No new archive data request, object list, image or spectrum.
Programme IDs are factual links, with primary sources recorded per
lead. The [source review](research/P6_D465.md) records their limits.

- MAGNUS cube IDs, field designations and ACS programme keys come from
  [Mozumdar et al., v1](https://arxiv.org/html/2510.23863v1#S2.T1).
  The manifest records the HTML digest. [Crossref](https://api.crossref.org/works/10.3847/1538-4357/ae993a)
  lists CC BY 4.0 for the [version of record](https://doi.org/10.3847/1538-4357/ae993a).
  No assumption about identical preprint tables or rights to additional annotations.
- [SKYSURF](https://archive.stsci.edu/hlsp/skysurf) identifies CC BY 4.0
  for its high-level products. The [MUSE-Wide DR1 main table](https://musewide.aip.de/metadata/musewide_dr1/mw_44fields_main_table/)
  is CC0. [PHANGS-MUSE](https://www.eso.org/qi/catalog/show/436) has
  product-specific acknowledgement instructions under the ESO archive
  terms. These were documentation checks only.
- No rights inferred from a paper, public programme or image licence for
  a separate record containing failed or rejected identifications. The
  latter record would need its own provenance and reuse check.

## D-466 · Refsdal documentation

Only the pinned [D-464 observation graph](../results/p6/s3_frame_v1.json),
[ESO links](../results/p6/s3_frame_links_v1.json), [D-465 programme map](../results/p6/s3_identity_reference_v1.json)
and their existing configuration and provenance checks enter the
[ancestry report](generated/P6_refsdal_ancestry.md). The D-464 CADC,
Hubble and ESO credits and terms remain applicable. No new acquisition,
observing archive query, image read or catalogue ingest.

The [observing programme](https://www.stsci.edu/hst/phase2-public/13790.pro)
and [visit report](https://www.stsci.edu/hst-program-info/visits/?program=13790)
were consulted as documentation. [MAST's policy](https://archive.stsci.edu/publishing/data-use)
describes public-domain availability for most mission data with
exceptions and acknowledgement requirements. Verify specific product
terms before any intake. [Schuldt et al., arXiv:2602.12329](https://arxiv.org/abs/2602.12329v1)
links to [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/).
No figure, reconstructed map or labels were copied or adapted. Neither
the preprint nor archive policy establishes rights to a complete
adjudication record. Require explicit terms for annotation, processing,
reproduction and sharing of decisions, disagreements and rejects.

## D-467 · Refsdal spectroscopy literature

[Sources and scope](research/P6_D467.md#what-the-published-measurements-establish).
Literature review and original algebra only. No external code, image,
spectrum, figure, table or annotation ingested. No archive query.
Publication establishes neither product availability nor permission
to redistribute derived records. Before any intake, check the particular
ESO science, acquisition and calibration products and any ancillary
templates for release status, acknowledgement requirements and rights
to process, reproduce and share derivatives, including failed attempts.
The same checks apply to any proposed independent comparison.

## D-468 · ESO Refsdal observing metadata

Based on observations collected at the European Southern Observatory
under ESO programme 295.D-5014(A), with associated calibration programme
60.A-9022(C). Source © ESO, [Science Archive Facility](https://archive.eso.org/),
[Data Access Policy](https://archive.eso.org/cms/eso-data-access-policy.html),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The changes
here select metadata fields, group links, transform coordinates and
summarize measurement limits. No endorsement implied. No raw or processed
science file is redistributed. Preserve original file headers and ESO
credits in any future authorized distribution. Apply applicable programme,
request and product acknowledgement rules before publication.

The [manifest](../data/manifests/d468_ob2_v1.yaml) and [archive](../results/p6/s3_refsdal_ob2_v1.json)
identify the observation, TAP queries, HTML header requests, CalSelector
association requests and response hashes. The [inventory](generated/P6_refsdal_ob2.md)
counts only the responses used for the analysis. [Audit](audits/P6_D468_review.md)
describes discovery and exclusions. No images, preview files, spectra,
FITS files, external catalogue rows or annotations acquired. ESO release
dates and general rights leave actual retrieval untested. Verify any
third-party templates, star references, Hubble material and independent
reviewer records, including rejected cases, under their own terms.

## D-469 · Gaia reference geometry

**ESA/Gaia/DPAC.** This analysis uses European Space Agency
[Gaia](https://www.cosmos.esa.int/gaia) mission data processed by the
[Data Processing and Analysis Consortium](https://www.cosmos.esa.int/web/gaia/dpac/consortium).
National institutions fund DPAC, especially participants in the Gaia
Multilateral Agreement. [ESA terms and credit](https://gea.esac.esa.int/archive/documentation/GDR3/Miscellaneous/sec_credit_and_citation_instructions/)
permit free use with credit. Preserve the prescribed acknowledgement
and cite [mission](https://arxiv.org/abs/1609.04153),
[release](https://arxiv.org/abs/2208.00211) and
[astrometry](https://arxiv.org/abs/2012.03380) in any publication.
No ESA endorsement implied.

[Archived subset](../results/p6/s3_refsdal_registration_v1.json) includes
the bounded ESA Gaia DR3 cone and count and the same selection from
[GAVO's DR3 mirror](https://dc.g-vo.org/browse/gaia/q3). Same astrometry,
no independent replication by the mirror. The archive preserves request
parameters, receipt times, CSV bytes as ASCII strings and hashes.
[Footprint and payload size](generated/P6_refsdal_registration.md).
Only positions, source keys, solution flags, epoch, motions and parallax
were used. No training labels or new galaxy samples. The
[D-468 ESO records](#d-468--eso-refsdal-observing-metadata) supply the
acquisition header cards under the same credit and reuse conditions.
No pixel files or spectra retrieved. No new redistribution permission
is inferred for any other dataset.

## D-470 · Refsdal calibration and archive lineage

Based on observations collected at the European Southern Observatory
under programme 295.D-5014(A) and associated calibration programme
60.A-9022(C). Source © ESO, [Science Archive Facility](https://archive.eso.org/),
[access policy](https://archive.eso.org/cms/eso-data-access-policy.html),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Preserve the
[earlier credit and limits](#d-468--eso-refsdal-observing-metadata).
Changes include selection of public metadata, joins by exposure,
projection of angles and summaries of QC fields. No endorsement implied.

The [archive](../results/p6/s3_refsdal_calibration_v1.json) contains
instrument and product table answers, selected primary header cards,
QC fields, facts from text attachments and night logs, request records
and checksums. Headers shared with D-468 use its receipts. Documentation
and the previously checked Kelly paper are cited in the [decision](research/P6_D470.md).
The Coma programme and visit pages inform an unsent question only.
No new science arrays, spectra, preview images, catalogue rows or
annotations. No claim of rights to future imagery or derived labels.

## D-471 · Read-only method inspection

- [DeepLense adaptation subtree](https://github.com/ML4SCI/DeepLense/tree/e2eaf8d5cb2a9d690bfb8c1525ef0fa4e426b10b/Domain_Adaptation_for_DeepLense_Marcos_Tidball)
  — MIT, Marcos Tidball (2021). ResNet, equivariant model and supervised loop.
  No blanket right inferred for the repository, training images or weights.
- [PyAutoLens study workspace](https://github.com/Jammy2211/autolens_subhalo/tree/6537736571db428e01a7b04a6dfe682e3886d628)
  — MIT, James Nightingale (2022). Examined the detection and grid/refined
  export scripts under `subhalo/paper`. No result databases or lens images.
  Check submodules and dependencies separately.
- [lenstronomy](https://pypi.org/project/lenstronomy/1.14.3/) — BSD-3-Clause,
  lenstronomy developers. Installed package inspection of lens normalization,
  TNFW, linear light fitting and HST-like parameters. Preserve notices on
  redistribution. An instrument recipe supplies no observational validation.

[Design](research/P6_D471.md) only. No upstream code copied into Lenser.
No Tsang model licence, training release or pretrained weights assumed.
The prospective model would be an independent implementation. Check
licences again at the final revision before execution. No external
source images, trained generators, Kaggle upload or acquired science data.

### D-471 · Private fixture inputs

Only Lenser procedural draws and hand-built algebra checks. No observed
galaxies, bank images, catalogues, external models or copied training
examples. The projected code retains the repository licence. The renderer
uses the lenstronomy release above. NumPy, SciPy, scikit-learn and PyTorch
use BSD-style licences, Astropy and Numba use BSD licences and PyYAML
uses MIT. These are installed dependencies. Their distributions and CUDA
libraries are excluded from the projection. Keep their original notices.
The [scope](research/P6_D471_fixture.md) grants no real-source credit.

### D-471 · Readiness

Original Lenser algebra and MIT code only. Include LICENSE in the
private projection. No upstream source, data, weights, binaries or
external identity records are bundled. Use the pinned private Kaggle
image and its installed Torch (BSD-style) and CUDA under platform terms.
The Kaggle client is Apache-2.0. Internet access is for installation of
[locked PyPI artifacts](../configs/p6_s3_d471_readiness_v1.yaml)
only. Install to temporary storage with hashes, no dependency resolution
or index and the image's own build tools for lenstronomy. Keep notices.
Alongside the previously listed dependencies, Coverage uses Apache-2.0,
llvmlite BSD-2-Clause and Apache-2.0 with LLVM exception, PyXDG LGPLv2,
packaging Apache-2.0 or BSD-2-Clause, and threadpoolctl, pyerfa,
astropy-iers-data and joblib BSD-style terms. No software redistribution
or rights inference for future galaxy work.

### D-471 · Isolated transparent filter derivative

The [dW protocol](research/P6_D471_dw.md) uses original project code
and deterministic artificial operands only. No data or model imports.
Keep the repository licence in the private code projection. NumPy,
PyYAML and installed Torch retain the terms described above. Private
Kaggle setup uses the image's system compiler and the hash-locked
[NVRTC](https://pypi.org/project/nvidia-cuda-nvrtc/13.0.88/) and
[nvdisasm](https://pypi.org/project/nvidia-cuda-nvdisasm/13.2.51/)
wheels under NVIDIA's [toolkit terms](https://docs.nvidia.com/cuda/archive/13.0.2/eula/index.html)
and [utility terms](https://docs.nvidia.com/cuda/archive/13.2.0/eula/index.html).
Use only on NVIDIA hardware. Inspect only the project's own standalone
device code. No redistribution of tools, installed libraries or private
service logs. Keep full listings private.

### D-474 · Excluded procedural calibration of the pipeline

Local use only. The [split reservation](../configs/split_registry.yaml)
covers the fixture role. No download, observation, source stamp, model,
bank pixel or external code enters it. The scorer projection contains
Lenser code under the repository licence, frozen numerical settings and
the original proposal. No dependency distribution or binary is bundled.
See the [notice digests](../configs/p6_s3_d474_manifest_v1.json)
for this installed environment. Retain those notices in situ.

The installed numerical stack includes the BSD-family packages listed
under D-471, PyERFA, the Astropy time tables, joblib, threadpoolctl,
psutil and cloudpickle. NumPy also carries component notices. llvmlite
includes the LLVM exception to Apache terms alongside BSD terms.
Packaging offers a BSD or Apache choice. PyXDG includes the GNU Library
General Public License. Narwhals and setuptools carry MIT notices.
Python and system Accelerate are used on the licensed host only.
No proprietary dynamics packages enter the worker projection. This
assessment grants no redistribution or observational data rights.

### D-475 · Isolated physical check

The [new excluded reservation](../configs/p6_s3_d475_split_v1.yaml)
uses the original procedural fixture law. Same local-use terms as D-474.
The [manifest](../configs/p6_s3_d475_manifest_v1.json) pins installed
versions and notice hashes. Verify them in the controller and worker
environments. No third-party assets, model weights, surveys or
redistribution. The software and source restrictions above still apply.

### D-476 · Classification and localization design review only

[New official card links, pinned releases, schemas and licence links](research/P6_D476_classification.md).
The historical inventory describes what was accessible then. On this review
the ML4SCI index links Model I–IV cards. Their documentation names splits
and filename stems. It does not provide a verified physical source/lens
partition or establish permission to use the image archives. Check Galaxy10
DECaLS parent rights separately for Model IV. Exclude all four releases
and all external checkpoints pending a rights and independence record.

Code review only. ML4SCI DeepLense domain adaptation and Transformer
subprojects and the DLens companion project provide separate MIT notices
at the linked revisions. Keep the respective notices with any permitted
derivative. No presumption of checkpoint, input, dependency or distribution
rights. The [physical workspace and dependency notices](research/P6_D474_evidence.md#reproducibility-limits)
remain the review pins. No verified licence for an author segmentation
detector or weights. The [proposed adaptations](research/P6_D476_localization.md)
are specified from published methods. No software, weights or datasets
were imported into the project. See the U6 attribution record above for
observed source light. Recheck all grants before release.
