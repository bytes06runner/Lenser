> Research note (agent-assisted, 2026-11-17). Archive metadata and abstract pages only; no data downloaded. IDs looked up that day but NOT yet through scripts/lit_search.py (not citable until they are, rule 5). Some items are marked as inferences in the text and must be checked before use.

# Real-data sources for U11 and realism (research note, 2026-11-17)

Read-only research. No data downloaded; only abstract pages, Crossref and MAST metadata queried. IDs below were resolved this session but have NOT passed `scripts/lit_search.py` / `make verify-bib-online` (rule 5). "(instr.)" = handbook value not re-checked here. Verdicts: A usable now for U11; B new-rung realism; C citation; D not useful.

## 1. Real galaxy-scale lens images

| Sample | Paper (resolved) | Data, scale, band | N | Access (checked via MAST API) | Terms | Verdict |
|---|---|---|---|---|---|---|
| SLACS | Bolton+2008 arXiv:0805.1931, DOI 10.1086/589327 | HST ACS/WFC F814W, ~0.05"/px (ACS quick-ref guide) | 70 definite + 19 probable | HST programmes 10174, 10494, 10587, 10886 (also 10798, 11202 WFC3/IR F160W), PIs Bolton/Koopmans | MAST: no licence; acknowledgement + dataset DOI required (archive.stsci.edu/publishing/data-attributions) | **A** (primary) |
| BELLS | Brownstein+2012 arXiv:1112.3683, DOI 10.1088/0004-637X/744/1/41 | HST ACS, F814W | 44 imaged; 25 + 11 probable | Programme 12209 (PI Bolton, ACS/WFC F814W, 45 targets): match to BELLS is my inference, confirm in paper | as above | **A** |
| BELLS GALLERY | Shu+2016 arXiv:1608.08707, DOI 10.3847/1538-4357/833/2/264 | WFC3/UVIS F606W, ~0.04"/px (instr.) | 17 definite of 21 | GO-14189 (PI Bolton; 21 targets, F606W) | as above | **A** (also see §2) |
| SL2S | Sonnenfeld+2013 arXiv:1307.4759 (abstract gives no HST details) | HST, programmes not identified | 36 secure | not verified | as above | **C** |
| Euclid Q1 grade A | Walmsley+2025 arXiv:2503.15324 | VIS I_E, 0.1"/px (Cropper+ arXiv:2405.13492) | 497 candidates, 250 grade A | Zenodo 10.5281/zenodo.15003116 (paper) resolves to record 10.5281/zenodo.15025832 v0.0.3: FITS cutouts in lens.zip (3.1 GB), catalogue CSV 422 kB. Full mosaics: IRSA Euclid Data Explorer, astroquery IRSA SIA, irsa.ipac.caltech.edu/ibe/data/euclid/q1/ | Zenodo says CC BY 4.0, but Q1 imaging is CC BY-NC 3.0 IGO, credit "ESA Euclid/Euclid Consortium/NASA/Q1-2025", DOI 10.57780/esa-2853f3b. Record the stricter one | **A** (secondary; 2x coarser pixels = a resolution shift) |
| COWLS (JWST COSMOS-Web) | Nightingale+2025 arXiv:2503.08777, DOI 10.1093/mnras/staf1253 | NIRCam F115W/F150W/F277W/F444W; mosaics at 30 or 60 mas (COSMOS-Web DR pages) | >100 candidates, 17 confirmed (COWLS II, 2025MNRAS.544L...8M, not resolved) | github.com/Jammy2211/COWLS_COSMOS_Web_Lens_Survey (FITS + PyAutoLens models) | repo MIT; terms of underlying COSMOS-Web imaging: unknown | **A/C** (high-z sources, NIR; exploratory only) |

Retrieval route (HST): `astroquery.mast.Observations.query_criteria(obs_collection="HST", proposal_id=[...], filters="F814W")` then `get_product_list` filtered to calibrated drizzled (DRZ/DRC) products; or HAPcut (mast.stsci.edu/hapcut) cutouts from Hubble Advanced Products multi-visit mosaics (whether every lens is covered: not checked). Full ACS drizzles are hundreds of MB each, so cut out ~7.5" (150 x 0.05") stamps on the fly. No ready-made lens-cutout high-level product for SLACS/BELLS was found.

## 2. Lenses with published substructure analyses (closest to labels)

| Lens / sample | Paper | Data | Result | Image data public? | Verdict |
|---|---|---|---|---|---|
| SDSS J0946+1006 | Vegetti+2010 arXiv:0910.0760 | HST ACS F814W | ~3.5e9 Msun subhalo at (-0.65", 1.04") | Yes: MAST 10886 (ACS F814W), 11202 (WFC3/IR F160W), 11701 (WFC3/UVIS), JWST 12088 (NIRCam) | **A** |
| J0946 re-analyses | Nightingale+ arXiv:2209.10566 (54 HST lenses: 5 candidates, 45 without); He+2025 arXiv:2506.07978 (luminous satellite alternative); Despali+ arXiv:2407.12910 (A&A 2025); Tajalli+2025 SHARP IX arXiv:2505.07944, DOI 10.1093/mnras/staf1357 | HST | candidate is model-dependent | same | **C** (shows "labels" are contested) |
| 11 SLACS | Vegetti+2014 arXiv:1405.3666, DOI 10.1093/mnras/stu943 | SLACS HST | no detections except a luminous satellite (J0956+5110) | Yes (MAST) | **A** as weak "no detection" tags, not labels |
| 17 BELLS GALLERY | Ritondale+2019 arXiv:1811.03627, DOI 10.1093/mnras/stz464 | HST (per sample) | no detections at 10 sigma; 1.17 +/- 1.08 expected | Yes (GO-14189) | **A** (same caveat) |
| JVAS B1938+666 | Vegetti+2012 arXiv:1201.3643, DOI 10.1038/nature10669 (1.9e8 Msun); Sengul+ arXiv:2112.00749 (line-of-sight halo); Powell+2025 DOI 10.1038/s41550-025-02651-2 (~1e6 Msun, VLBI) | Keck AO / radio VLBI / HST NICMOS | contested redshift | Keck and VLBI not in our domain | **C** |
| SDP.81 | Hezaveh+2016 arXiv:1601.01388, DOI 10.3847/0004-637X/823/1/37 | ALMA bands 6/7 | 10^8.96 Msun at 6.9 sigma | ALMA archive; interferometric | **C/D** |
| SPT2147-50 | Lange+ arXiv:2410.12987 | JWST NIRCam | 5 sigma, log M200 = 10.87, mass-model systematics possible | JWST 1355 NIRCam F200W-F444W, HST 17108 (ACS F814W) | **C** (lensed dusty galaxy, unlike our sources) |
| Sensitivity | Despali+ arXiv:2111.08718 (simulated: 1.5e8-3e9 Msun); O'Riordan+ arXiv:2211.15679 (Euclid, simulated) | sims | | | **C** |

Caution: with perhaps 3-4 contested detections, none of this is a label set. At most: report the frozen model's output on J0946 versus the 28 published non-detections (SLACS 11 + BELLS GALLERY 17), labelled exploratory, and never "validation".

## 3. Real PSFs and noise

| Product | Source | Terms | Verdict |
|---|---|---|---|
| ACS/WFC empirical STDPSF (F435W-F850LP; 9x10 grid, 4x supersampled) and focus-diverse STDPBF; webtool acspsf.stsci.edu | stsci.edu/hst/instrumentation/acs/data-analysis/psf; ACS ISR 2018-08 | STScI public; licence unknown | **B** |
| WFC3 STDPSF (IR F105W-F160W, UVIS 11 filters), PSF database (ISR 2021-12) | stsci.edu/hst/instrumentation/wfc3/data-analysis/psf | unknown | **B** (F160W PSF to replace lenstronomy's Gaussian/approx PSF in F7) |
| TinyTim | Krist+2011 DOI 10.1117/12.892762; github.com/spacetelescope/tinytim ("[UNMAINTAINED]", no licence file) | unknown | **D** (empirical PSFs are better) |
| Euclid Q1 VIS PSF | ships with VIS calibrated frames and MER mosaic bundle (IRSA overview, MER DOI 10.26131/IRSA601); file names unconfirmed | CC BY-NC 3.0 IGO | **B** |
| Blank sky: CANDELS mosaics | MAST HLSP DOI 10.17909/T94S3X; ACS + WFC3/IR, 30/60 mas | CC BY 4.0; cite Grogin+2011, Koekemoer+2011 | **B** (real correlated noise added to R0 renders, one rung "real background") |

## 4. Flux-ratio anomaly samples

Gilman+ arXiv:1908.06983 (8 quads, flux ratios), Nierenberg+ arXiv:1908.06344 (WFC3 grism narrow lines), Nierenberg+ arXiv:2309.10101 (JWST MIRI, 31 quads), Gilman+ arXiv:2511.07513 (28 quads, WDM limits). Point-source flux ratios, not extended-arc images: **D** for the classifier, **C** as independent dark-matter context.

## Bottom line

A: SLACS + BELLS + BELLS GALLERY HST (~120 lenses, closest pixel scale), Euclid Q1 grade A as a second, coarser set. B: empirical HST PSFs and CANDELS blank sky are the cheapest realism upgrade (one rung), at compute and scope cost before `prereg-v1`. Nothing here gives true substructure labels. Still to settle: lens light in real cutouts (training images' lens-light treatment must be matched or subtracted), and licences marked unknown.
