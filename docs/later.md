# Later list (scope control)

Ideas that are interesting but outside the one question of this paper. Parked here so
they do not creep into the code. Revisit after P7.

- Diffusion or foundation models for lensing images.
- Agent-based experiment planning.
- New architectures (the contribution is the test method and honesty metrics, not a model).
- Regression or an "unsure" class instead of three fixed classes (overview lists it as a stretch goal).
- Real-data validation (Euclid DR1 expected around mid-2027; needs verification in P1).
- NASA ADS API check in `verify_bib.py` (needs a personal token).
- Near-duplicate (perceptual hash) leakage check, if P2 data needs it.
- Conformal prediction sets (APS/RAPS) as an alternative abstention rule, and weighted conformal under shift (P2 research §7); only if not pre-registered in P4.
- Predicting accuracy under shift from unlabelled data (thresholded-confidence or agreement-based estimators) as a survey-facing diagnostic (P2 research §7).
- Offer upstream a short data note on DeepLenseSim (sizes, noise statistics, checksums), only after ML4SCI agrees (EMAIL-002).

- **Fainter sources on the instrument rungs** (D-055): F7/R4 use the DeepLense Model II source magnitude (20). A variant with source magnitudes drawn from a lensed-source population would make the instrument rungs closer to survey depth. Not in the pre-registered ladder.
- **Original DeepLense Model I/II/III files** (2026-11-17, `docs/research/P4_research_public_datasets.md`): the official links are dead; the best surviving copies are Kaggle datasets uploaded in 2022 by a DeepLense contributor (licence unknown; vortex files need a pickle loader, so they may only be opened in a sandbox after inspecting the pickle). Model I could only partly test the unexplained P3 ViT comparison (the published runs used an unseeded random split); Model II/III could give an external replication. Needs: terms (EMAIL-002), Srijeet's approval, a sandboxed loader. Not in the pre-registered scope.

- **Real-noise and empirical-PSF realism rung** (D-068): CANDELS blank-sky HST mosaics (DOI 10.17909/T94S3X, CC BY 4.0) for real correlated noise; STScI empirical ACS/WFC3 PSFs and Euclid Q1 VIS PSFs (terms to check). Would strengthen F7/R4; a new rung (compute and scope); candidate for a ladder v2 or the journal version.
- **JWST COWLS lenses** (D-068): high-resolution NIRCam lenses; image terms unknown; exploratory at most.

- **Stage-2 items dropped before `prereg-v2`** (D-148; second review `docs/audits/P6_prereg_v2_review.md`): they had no code and would otherwise have been open forks. M3, the guarded condition temperature (descriptive only, no unseen-shift evidence by construction). The plain class-Mahalanobis comparator for M1. Selective risk at matched coverage, entropy and mutual-information comparators. Split-conformal APS sets at 90% under shift. The lensing-blind floor on v2 (it needs an information run). A non-saturating M1 ensemble score (for example the mean of member z-scores), which would rank images within a rung that lies wholly outside the reference. Each would be exploratory if done after the stage-2 results.

## From stage-3 research round 2 (D-160, 2026-12-05)
- Physics residual channel: classify the residual after a per-image smooth-lens and source fit. Its distribution without substructure does not depend on the source. A large build (macro regressor, pixelated source inversion); an oracle-residual ceiling run on development data is allowed only if budget remains.
- A coverage-checked Sigma_sub regression head next to the 3-class output.
- A prior-diverse ensemble (members trained on different source and dark-matter sub-priors) as an uncertainty signal for unverifiable assumptions.
- Vortex-mass matching (rescale the macro lens so that the enclosed mass matches between classes); it changes the DeepLenseSim class definition.
