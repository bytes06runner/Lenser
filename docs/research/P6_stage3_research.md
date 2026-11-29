# Stage 3 research: what could fix the remaining failures
> Research note for the stage-3 plan (`docs/research/P6_stage3_plan.md`, D-158), written by a research sub-agent on 2026-11-29 and reviewed before use. Sources were opened and checked by the agent, but NONE may be cited in `docs/related_work.md` or the paper until it enters through `scripts/lit_search.py`, `scripts/make_bib.py` and `make verify-bib-online` (rule 5). L4 and L5 have no arXiv ID or DOI and cannot be cited at all. The cost figures are projections, not results.


Literature survey only, no code. Written 29 Nov 2026 (IST) as input for a stage-3 decision.

## How the sources were checked

- I opened every arXiv source myself through the arXiv API (`export.arxiv.org/api/query?id_list=...`), which returns the title, authors, first-version date and abstract. Every quote is copied word for word from that abstract and is under 15 words.
- Three DeepLense workshop papers have **no arXiv ID or DOI** that I could find. For those I opened the NeurIPS virtual-site page (and the NSF PAR record). They are marked **[no ID]**. They cannot pass this repo's `make verify-bib-online` rule (hard rule 5), so they may inform planning but **must not be cited** unless an ID turns up.
- The year given is the year of the first arXiv version. Journal years can be later.
- Repo rule 5 still applies. Before any of these papers enters `docs/related_work.md` or the paper, it has to go through `scripts/lit_search.py` / `make_bib.py` and `make verify-bib-online`. Nothing here is citable yet.
- Each method carries an evidence label:
  - **[L]** direct evidence in strong-lensing work;
  - **[A]** evidence in other astronomy image work;
  - **[G]** evidence only in general ML (natural images or benchmarks).
  When I reason from mechanism with no paper behind it, I say so.

## Cost baseline used for every GPU estimate

The repo's committed result `results/kaggle/p6_m5_v1/v1/results.json` records the M5 domain-randomised ResNet-18 (pretrained) run: `train_seconds` about 4486 per seed, on a Tesla T4, with 90,000 training images (`configs/p6_m5_v1.yaml`: 30,000 per class), 50 epochs, batch size 128, AMP. That is **about 1.25 T4-hours per seed**. Every GPU figure below is scaled from this number. They are planning estimates, not results, and each should be checked with a 1-epoch smoke run.

Rendering images (lenstronomy, COSMOS sources, pyHalo with line-of-sight halos) runs on the CPU and is **not** counted in T4-hours. It can still be the bottleneck. pyHalo realisations with multi-plane ray tracing are much slower than the current single-plane Sersic renders, so render time needs its own measured timing job before anyone commits to dataset sizes.

One fact from the repo config matters for section (h). In M5, each of the three randomised factors (PSF, noise, source brightness) is kept at its clean value with probability 0.25, and the three draws are independent. So only about 0.25^3 ≈ 1.6% of M5 training images are fully clean. This is my arithmetic from `configs/p6_m5_v1.yaml`, not a stored result.

---

## (a) Training-set design: realistic sources, realistic halo populations, instrument realism

**Failure it targets.** The model breaks on real or lumpy sources, on realistic pyHalo CDM, on line-of-sight (LOS) halos and on real instrument pixel grids. Finding 2 shows the information is in the images. So the most direct fix is to make the training distribution cover these factors, and to keep a different "flavour" of each factor back for testing.

### What prior work did

**Realistic sources from real galaxy images [L]**
- Wagner-Carena et al. trained a neural posterior estimator (a network that outputs a probability distribution over the subhalo mass function) on HST-quality images. The sources were COSMOS galaxies and the populations included realistic low-mass halos. They tested on lenses made from a **different, held-out set of source galaxies**. This is the template for a held-out-source test.
- Tsang et al. built a UNet substructure detector on COSMOS sources, power-law lenses with multipoles and external shear, and realistic noise. They report that it misses low-concentration (ΛCDM-like) subhalos.
- O'Riordan et al. used Hubble Deep Field sources with the Euclid VIS noise and PSF.
- Pearson et al. and Schuldt et al. used Hubble Ultra Deep Field sources.
- Generative source models (Lanusse et al.; Smith et al.) produce many more distinct realistic morphologies than a fixed cutout catalogue. That makes it easier to keep a source family out of training.

**Realistic subhalo and LOS populations [L]**
- Gilman et al. forward-model both main-lens subhalos and LOS halos.
- Despali et al. find that LOS halos outnumber subhalos statistically.
- Şengül et al. show that LOS halos act like effective subhalos projected onto the lens plane. In one real lens, a "subhalo" turned out to be an LOS halo.
- Anau Montel et al. and Wagner-Carena et al. train SBI networks (simulation-based inference: networks trained on simulations to output posteriors) that marginalise over full populations of sub-threshold perturbers.
- Dhanasingham et al. report a degeneracy between LOS amplitude and subhalo normalisation.
- Practical implication: draw the population hyperparameters (subhalo normalisation, mass-function slope, minimum mass, concentration model, LOS normalisation) from broad ranges in training, not from one fiducial setting.

**Instrument realism [L]/[A]**
- HOLISMOKES (Cañameras et al.; Schuldt et al.) paint simulated lensed arcs onto **real survey cutouts**. This gives real noise, PSF, neighbours and lens light for free. Cañameras et al. report that performance depends far more on the simulation design than on the architecture.
- deeplenstronomy (Morgan et al.) draws observing conditions from survey-like distributions.
- Legin et al. learn a noise model from real HST/JWST noise realisations.
- Swierc et al. and Ćiprijanović et al. show that simulation-only training transfers poorly to more realistic noise or real data.

**Sequential or targeted training sets [L]**
- Wagner-Carena et al. (2024) refine the training distribution step by step towards the observed data with sequential NPE. Erickson et al. apply NPE to real HST lenses and account for out-of-distribution shift with a hierarchical model.
- These methods are built for parameter inference on one target sample. For our classifier they work as an idea ("put the simulation budget where the real data are"), not a drop-in method.

**How robustness was tested [L]**
- Filipp et al. are the closest analogue to this project. They tested NRE and NPE (neural ratio and neural posterior estimators) on shifts within and beyond the training ranges of nuisance parameters, including **source morphology**, and found significant biases even for slight deviations.
- Wagner-Carena et al. (2021) show that a training set that does not match the population biases a network's output (its "interim prior"), and that a hierarchical reweighting removes the bias.
- General SBI work agrees. Cannon et al. find that no mitigation tested prevents failure in every misspecified case. Ward et al. model the sim-to-real discrepancy explicitly.

### Why it addresses the cause

The failure is about coverage. When source morphology, halo population and pixel grid vary in training, the classifier cannot use simulator-specific shortcuts such as "smooth Sersic arc means no substructure".

### Evidence, cost and risks

- **Strength of evidence:** strong for "realistic training sets are necessary" [L]. Moderate for "they are sufficient". Filipp et al. and Tsang et al. still see failures with realistic sources, which is why held-out tests matter.
- **Cost:**
  - GPU: about 1.25 T4-h per seed at 90k images. About 2.1 T4-h per seed at 150k (linear scaling).
  - CPU: rendering is the main cost and must be measured (see the cost baseline).
- **Risks:**
  1. **Test contamination.** If COSMOS, pyHalo and the Euclid/HST grids all enter training, the current sealed v2 rungs are no longer "unseen shifts". Report them as covered shifts and build new held-out tests (see "What to hold out").
  2. **COSMOS cutouts carry their own noise and PSF.** This needs denoising or a minimum-size and S/N cut. Real galaxy IDs must be hash-disjoint between splits (`lenser.hashing.assert_disjoint`).
  3. **Label definition for LOS.** Physically, a "no substructure" dark-matter model also has no small LOS halos. Decide **before training** whether LOS halos belong to the CDM class only, or are a nuisance present in every class. The current LOS rung's labels must agree with that choice.
  4. **The vortex class comes from a single generator (DeepLense).** The network may learn vortex-simulator artefacts. Hold out a range of vortex parameters.

---

## (b) Source structure versus substructure (source clumps that mimic subhalos)

**Failure it targets.** The model fails on real and lumpy sources. In lens modelling, small-scale structure in the source, extra angular structure in the lens (multipoles), and subhalos are known to be partly degenerate: different combinations can produce nearly the same image.

### What prior work found

**Lens modelling [L]**
- Vernardos & Koopmans give a quantitative framework for source-versus-potential degeneracies. They find that physically motivated source priors matter.
- Ballard et al. note that detections depend on source-light and lens-mass degeneracies. Detection significance changed with the choice of source regularisation.
- Hezaveh et al. treat source priors as a systematic to marginalise over.
- Adam et al. learn a data-driven source prior with a score-based (diffusion) model.
- One counterpoint: Enzi et al. found no degeneracy between lens-potential complexity and inferred substructure in their simulated sample.

**Angular structure of the main lens mimics subhalos [L]**
- O'Riordan & Vegetti find that multipoles of the size seen in galaxy isophotes are very effective at producing false-positive subhalo detections.
- Nightingale et al. and He et al. find that false positives depend on how much freedom the lens mass model has.
- O'Riordan (2025) finds that multipoles are degenerate with the signal from the hidden population of low-mass halos.
- Ritondale et al. show that low detection thresholds produce spurious detections.

**ML studies [L]**
- Hughes et al. trained ResNet-50 on sources with 1 to 5 Sersic clumps. Beyond 3 clumps, extra source complexity had little effect on accuracy, and the network was more confident when the clumps were compact.
- Ostdiek et al. report about 3 false subhalos per 100 images.
- Lin et al. report that a network can learn to reject arc features in a smooth lens.
- Tsang et al. include multipoles in the training lenses.

### Methods that follow from this

1. Train with complex sources (real galaxies plus synthetic multi-clump sources with compact clumps) in **all three classes**, so that "source clump" can never be read as a class signal.
2. Add lens multipoles (m = 3 and 4) to the main lens in all classes.
3. Use **paired rendering**: the same lens and halo realisation rendered with a smooth source and with a clumpy source. Add a consistency loss between the two predictions (see (h)). This is my mechanism suggestion; I found no lensing paper that does it.

### Evidence, cost and risks

- **Strength of evidence:** strong that the degeneracy exists [L]. Moderate (one ResNet study) that training on clumpy sources keeps detection power.
- **Cost:** no extra GPU time beyond (a). Paired renders double the render cost for the paired fraction.
- **Risk:** some degeneracy is physical and cannot be removed. On some images the right output is low confidence, not a confident correct answer. The success metric should allow for that (abstention, section (g)).

---

## (c) Conditioning the network on known observing metadata (PSF, noise level, pixel scale)

**Failure it targets.** The model is overconfident under PSF, noise and grid shifts. Domain randomisation without conditioning loses clean accuracy because one set of weights has to serve every condition.

### Methods

- **FiLM** (Perez et al.) [G]: a small network maps the metadata to a per-channel scale and shift that is applied inside the backbone.
- **Noise-level map as an extra input channel** (FFDNet, Zhang et al.) [G]: one denoiser handles a wide range of noise levels and spatially varying noise.
- **Bias-free networks** (Mohan et al.) [G]: ordinary denoisers overfit the noise levels they were trained on. Removing every additive bias (including batch-norm means) makes them generalise across noise levels.
- **PSF-aware astronomy networks** [A]:
  - Forklens (Zhang et al.) gives the CNN a separate PSF branch.
  - Wang et al. note that most astronomy networks assume one fixed PSF, and build a non-blind deconvolution network that takes the known PSF as input.
  - Li & Alexander unroll a physics-based deconvolution algorithm (ADMM) into a network and test robustness to PSF errors.

### Why it addresses the cause

A survey knows its PSF, noise level and pixel scale. Given those values, the network can learn condition-specific features instead of an average over all conditions. That should reduce the loss of clean accuracy and remove the incentive to treat PSF or noise as class evidence.

### Evidence, cost and risks

- **Strength of evidence:** [G] and [A] only. **I found no strong-lensing substructure paper that conditions on PSF or noise metadata.** That makes it a plausible contribution, but there is no direct evidence that it works here.
- **Cost:** under 5% extra compute. Two inputs (PSF FWHM and noise σ) or three (plus pixel scale) feed a small MLP that produces FiLM parameters for each residual stage. No extra T4-hours beyond the run itself.
- **Risks:**
  1. Metadata can be wrong. Train with small random errors on the metadata.
  2. Conditioning does not help with **unknown** factors: source morphology, halo population, multipoles.
  3. Pretrained ImageNet batch norm and FiLM interact. Keep FiLM after the batch-norm layers, as in the standard design.

---

## (d) Input normalisation: per-image min-max versus noise-normalised or physical units

**Failure it targets.** Min-max scaling divides by the brightest pixel. That value depends on source brightness, clumps, the PSF peak and noise spikes, so it changes the input scale exactly when a shift occurs, and it throws away absolute signal-to-noise. This is my mechanism argument. I found **no lensing paper that ablates input normalisation**.

### Evidence

- [G] Mohan et al.: networks that contain bias terms fail outside their trained noise range, while scale-equivariant (bias-free) networks generalise. This supports giving the network inputs in units where noise has a fixed scale.
- [G] FFDNet: explicit noise information beats blind denoising across noise levels.
- [A] Wang et al.: astronomy networks usually ignore PSF variation.
- [A] Ćiprijanović et al. (2021): ResNet-18 is fragile to exposure-time (noise) changes on LSST mocks.
- No lensing-specific evidence.

### Concrete option

1. Subtract the background.
2. Divide by the known per-pixel noise σ, so the image is in signal-to-noise units ("noise-whitened").
3. Compress the dynamic range with a fixed transform, for example arcsinh(x / k) with one global k, never computed per image.
4. Resample every instrument to one **common angular pixel grid and field of view** before the network, and pass the native pixel scale as metadata.

Step 4 is the direct fix for the real-grid failure: a 0.1-arcsec Euclid pixel and an HST WFC3 pixel then reach the network at the same angular scale.

### Evidence, cost and risks

- **Strength of evidence:** weak and indirect.
- **Cost:** none on the GPU.
- **Risks:**
  1. A wrong σ estimate shifts the whole input.
  2. Resampling correlates the noise between pixels; include the resampling in training.
  3. This must be ablated against min-max, or any gain cannot be attributed.

---

## (e) Architectures and scale

### Evidence

**Equivariant CNNs [L]/[A]/[G]**
- DeepLense's equivariant-network workshop paper (Cheeramvelil et al., [no ID]) reports that equivariant networks beat CNNs on simulated lensing classification and regression. The tests are in-distribution.
- Pandya et al. [A] find E(2)-equivariant CNNs more robust to added Poisson noise for galaxy morphology.
- Weiler & Cesa [G] give the general E(2)-steerable library design.
- Brauer et al. [A] include an E(2)-steerable CNN in a sim-to-SDSS domain-adaptation study.

**ViT and transformer variants [L]**
- Huang et al. find ViT competitive with CNNs for lens parameters.
- DeepLense's Lensformer ([no ID]) builds the lens equation into a ViT. It was tested on a toy problem.
- The MAE paper (Prasha et al.) finds that masked-autoencoder pretraining on the DeepLense benchmark matches or beats a ViT trained from scratch. In-distribution only.
- GraViT (Parlange et al.) studies pretrained ViTs for lens finding.

**Do bigger or pretrained backbones help under shift? [G]**
- Mostly no.
  - Miller et al. find that out-of-distribution accuracy tracks in-distribution accuracy.
  - Taori et al. find that robustness rarely transfers from synthetic to natural shifts; training on more diverse data was the main exception.
  - Gulrajani & Lopez-Paz find that carefully tuned plain training (ERM) matches specialised domain-generalisation methods.
- Pretraining helps robustness and uncertainty more than clean accuracy (Hendrycks et al., 2019).
- Full fine-tuning can distort pretrained features. Linear probe then fine-tune (LP-FT, Kumar et al.) is better out of distribution.
- ViTs pretrained on enough data are at least as robust as ResNets (Bhojanapalli et al.). ConvNeXt (Liu et al.) and EfficientNet (Tan & Le) are stronger in-distribution backbones.

**Astronomy foundation models [A]**
- Walmsley et al. (2024): galaxy-domain pretraining beats ImageNet pretraining, but scaling model size gave only modest gains, and scaling alone did not close their domain gap.
- AstroCLIP (Parker et al.), AstroPT (Smith et al.) and Zoobot / GZ-Evo (Walmsley et al.) are survey-galaxy encoders. None is trained on lensing images or on simulated substructure.

### Verdict

Architecture is a **second-order** lever for these shifts. Sources, halo population and instrument are data-coverage problems that no backbone solves. An equivariant backbone is the best-motivated option for DeepLense data, because the images have no preferred orientation, so rotating them should not change the answer.

- **Cost (estimates to verify with a smoke run):**
  - ConvNeXt-T or ViT-S: about 2.5-3x the FLOPs of ResNet-18, so about 3-4 T4-h per seed at 90k images.
  - C8- or D8-equivariant ResNet: about 2-4x ResNet-18.
- **Risk:** the comparison is confounded unless data and recipe are held fixed. A single seed cannot support a claim (repo rule 6).

---

## (f) Test-time adaptation with unlabelled survey images

### Methods [G]

- Replace batch-norm statistics with statistics from target batches (Schneider et al.; Nado et al.).
- TENT: minimise prediction entropy on target data, updating only the normalisation parameters.
- Successors:
  - EATA selects reliable samples and adds a forgetting regulariser.
  - SAR uses sharpness-aware, reliable entropy minimisation.
  - LAME adapts only the outputs, not the weights.

### Reliability under shift [G]: poor in realistic settings

- Nado et al.: prediction-time batch norm does worse under natural shifts.
- SAR (Niu et al., 2023): TTA can harm accuracy under mixed shifts, small batches and imbalanced labels.
- EATA (Niu et al., 2022): accuracy drops on in-distribution data after adaptation.
- TTAB (Zhao et al.): hyperparameter selection is very hard, and no method handles every shift.
- RDumb (Press et al.): most continual-TTA methods eventually collapse below a non-adapting model.
- LAME (Boudiaf et al.): methods can fail catastrophically when their hyperparameters were tuned for another scenario.

### Lensing and astronomy evidence

I found **no lensing or astronomy paper that uses TTA in the TENT sense**. Astronomy uses training-time unsupervised domain adaptation instead (DeepMerge II, DeepAstroUDA, Brauer et al.; DeepLense DA, Alexander et al.). The project's own DANN attempt already failed on these shifts.

### Why it is risky here

The class mix of a real lens sample is unknown; that is the science question. Entropy minimisation pushes predictions towards a confident majority class. That is the same failure mode SAR reports for imbalanced label shift.

### Verdict

Worth at most a **pre-registered post-hoc diagnostic**: batch-norm-statistics adaptation within a single instrument or condition, with batches of 128 or more and a reset (RDumb-style). It is not a training change. GPU cost is about 0.

---

## (g) Calibration and abstention under shift

**Failure it targets.** Confidence is near-certain on far-OOD inputs. Hein et al. explain why: ReLU networks almost always give high confidence far from the training data. That is the observed failure.

### Methods

**Multi-domain or condition-dependent calibration [G]**
- Multi-domain temperature scaling (Yu et al.): fit temperatures across many domains.
- Calibration across several calibration domains for domain generalisation (Gong et al.).
- Perturbed-validation calibration (Tomani et al.): perturb validation images before fitting the post-hoc calibration.
- Wald et al. connect multi-domain calibration to better out-of-domain generalisation.
- Ovadia et al.: ordinary post-hoc calibration falls short under shift.
- All of these need **many training-side domains**. The randomised simulator in (a) provides them, so "domains" can be sampled without touching the test rungs.

**Conformal prediction under shift [G]**
- Conformal prediction outputs a set of classes that contains the true class with a chosen probability. RAPS (Angelopoulos et al.) is a standard version for image classifiers.
- Weighted conformal (Tibshirani et al.) needs the ratio between test and training input densities. That ratio is undefined when test images lie outside the training support, which is exactly the far-OOD case.
- Barber et al. use weighted quantiles that lose less coverage under drift.
- Cauchois et al. guarantee coverage over a bounded neighbourhood of shifted distributions.
- Gibbs, Cherian & Candès give **group-conditional** guarantees. Using groups such as instrument × S/N bin × PSF bin is the most usable form here.
- Guarantees hold only for groups that have calibration data. A leave-one-instrument-out test will show how coverage degrades on a new instrument.

**Scores for abstention (selective classification) that do not saturate [G]**
- Selective classification abstains on low-score inputs to keep risk below a set level (Geifman & El-Yaniv).
- Scores:
  - feature-space distance or density: DDU (Mukhoti et al.; Gaussian density on features of a spectrally normalised ResNet), deep k-NN (Sun et al.), Mahalanobis (Lee et al.);
  - SNGP (Liu et al.), a distance-aware output layer;
  - energy (Liu et al.);
  - SIRC (Xia & Bouganis).
- Counter-evidence: Jaeger et al. found the plain softmax baseline best overall for failure detection.
- Outlier exposure (Hendrycks et al.) trains with an auxiliary outlier set.

**SBI-side analogues [L]/[G]**
- Ensembles of posterior surrogates (Hermans et al.) and balanced NRE (Delaunoy et al.) make posteriors more conservative.
- In lensing, Perreault Levasseur et al. show that dropout-based uncertainty tracks input noise level in distribution.

### Why these address the cause

- A distance-aware or density score keeps growing with distance from the training data, so it does not saturate. It needs the feature space to keep that distance (spectral normalisation plus residual connections).
- Group-conditional calibration sets a different temperature per known condition.

### Evidence, cost and risks

- **Strength of evidence:** [G] only. I found no lensing paper on conformal prediction or abstention.
- **Cost:** spectral normalisation plus a density head adds under 10% to training. Calibration and conformal steps cost about 0 GPU.
- **Risks:**
  1. Abstention scores can look good on far-OOD and still fail on near-OOD (Jaeger et al.). Pre-register the score and its threshold.
  2. The project already tried Mahalanobis on a standard ResNet, and it did not fix the shifts. Without spectral normalisation the features can collapse, so distances are not preserved; DDU's result depends on it.
  3. Outlier sets must not come from held-out test families.

---

## (h) Keeping in-distribution accuracy while randomising

### Methods

**Curriculum and adaptive randomisation [G]**
- Automatic domain randomisation (Akkaya et al. 2019) widens the ranges gradually as training succeeds.
- Tobin et al. and Tremblay et al. show that randomisation transfers. Tremblay et al. gain further from fine-tuning on target-like data.

**Mixture with clean data [G]**
- Vasiljevic et al.: adding blurred images to the training set recovers most of the lost accuracy and generalises across blur types.
- Zhou et al.: fine-tuning on noisy images helps.
- Rusak et al.: properly tuned Gaussian-noise training generalises to unseen corruptions.

**Separate normalisation statistics [G]**
- AdvProp (Xie et al.) gives augmented examples their own auxiliary batch-norm layer. It improves both clean and shifted accuracy.

**Consistency losses [G]**
- AugMix (Hendrycks et al.) and stability training (Zheng et al.) penalise different outputs on clean and perturbed versions of the same image.

**Theory [G]**
- Raghunathan et al.: augmentation can raise clean error even when the perturbations are label-preserving. Robust self-training avoids this.

### Diagnosis for this project

- M5's independent keep-probability of 0.25 per factor gives only about 1.6% fully clean training images.
- **Mixture sampling:** a fixed **joint** clean fraction (for example 25-33% of every batch rendered with fiducial conditions) directly targets the clean-accuracy loss.
- **Metadata conditioning:** (c) removes the need to average over conditions.
- **Paired consistency:** the simulator can render the **same lens twice** (clean and shifted), so a consistency loss costs only render time.

### Evidence, cost and risks

- **Strength of evidence:** [G] only. I found no lensing paper on this.
- **Cost:** about 0 extra GPU for mixture sampling and auxiliary batch norm. Consistency needs two forward passes on the paired images, about 1.3-1.5x per epoch for the paired fraction.
- **Risks:**
  1. A curriculum adds hyperparameters, and tuning them on test rungs would leak test information.
  2. A strong consistency loss can push the network to ignore real signal; in the limit it over-regularises.

---

## Ranked list: 6 changes for one next training round (about 25 T4-hours)

The ranking puts first the changes that fix the cause (training coverage) and have the most direct lensing evidence. Changes 1-3 are data. Changes 4-6 are cheap recipe changes that should limit the clean-accuracy loss and the overconfidence.

1. **Realistic, diverse sources in every class [L, strong].**
   - Mix real galaxy cutouts (one COSMOS ID pool, hash-disjoint across splits) with synthetic multi-clump sources (1-5 compact clumps) and smooth Sersic sources.
   - Source type must never predict the class.
   - Evidence: Wagner-Carena 2022, Tsang 2024, Hughes 2024, Filipp 2024.
2. **Realistic substructure populations with randomised hyperparameters, plus LOS halos [L, strong].**
   - CDM class: pyHalo subhalos plus LOS halos, with subhalo normalisation, slope, minimum mass and LOS amplitude drawn from broad ranges.
   - All classes: main-lens multipoles (m = 3 and 4) and wider mass, ellipticity and shear ranges.
   - Fix the LOS label convention first.
   - Evidence: Gilman 2019, Despali 2017, Şengül 2020, O'Riordan & Vegetti 2023, Anau Montel 2022.
3. **Instrument bank plus a common angular grid [L/A, moderate].**
   - Render through a bank of empirical PSFs and pixel scales from several instruments, with real or empirical noise where possible (HOLISMOKES-style painting, or learned noise as in Legin 2023).
   - Resample everything to one angular grid and pass pixel scale as metadata.
   - **Keep at least one instrument entirely out of training.**
4. **Noise-whitened input with metadata conditioning [G/A, weak; novel for lensing].**
   - Replace per-image min-max with background-subtracted, σ-normalised input and a fixed arcsinh stretch.
   - Feed PSF FWHM, noise σ and pixel scale through FiLM in every ResNet stage.
   - Train with small errors added to the metadata.
5. **Clean-accuracy protection [G, moderate].**
   - Joint clean fraction of about 30% per batch.
   - Separate auxiliary batch norm for randomised images (AdvProp-style).
   - Paired clean/shifted renders of the same lens with a light consistency loss (KL or JSD).
   - Optional: widen the randomisation range over the first 10 epochs (ADR-like).
6. **Distance-aware abstention and condition-wise calibration [G, moderate].**
   - Spectral normalisation in the residual blocks, plus a DDU Gaussian density on the features (or an SNGP head) as the abstention score.
   - Multi-domain temperature scaling and group-conditional conformal sets (groups = instrument × S/N bin × PSF bin), fitted only on a **training-simulator** multi-condition validation split.
   - Pre-register a comparison against the plain softmax score (Jaeger 2022).

### Not in the top 6

- **Equivariant or larger backbone:** about 3-4 T4-h per seed, weak evidence under shift. Run it only if budget is left after the ablations below.
- **Test-time adaptation:** post-hoc diagnostic only (see (f)).

### Suggested budget, scaled from 1.25 T4-h per seed at 90k images and 50 epochs

| Run | What | Seeds | Est. T4-h |
|---|---|---|---|
| Main | changes 1-6 together, ResNet-18 pretrained | 5 | about 6.5 |
| Ablation A | main without change 4 (min-max input, no FiLM) | 3 | about 3.9 |
| Ablation B | main without change 5 (independent randomisation, no paired loss, no auxiliary BN) | 3 | about 3.9 |
| Ablation C | main with Sersic-only sources (no change 1) | 3 | about 3.9 |
| Optional | C8-equivariant or ConvNeXt-T backbone, same data | 1-2 | about 3.5-7 |
| Overhead | smoke runs, restarts (10-15%) | | about 2.5 |
| **Total** | | | **about 20-25** |

Rendering (CPU) is extra and must be timed first. If rendering forces a smaller dataset, cut images per class before cutting seeds.

## What to hold out at test time

The aim is to measure generalisation to unseen shifts, not to train on the test distribution.

1. **The sealed v2 ladder stays sealed and is evaluated once.** Every rung whose generator family enters training (COSMOS sources, pyHalo CDM, the LOS model, Euclid VIS or HST WFC3 grids) is reported as a **covered shift**, not as generalisation. Write this in a new pre-registration (`prereg-v3`) before any evaluation, and freeze models at a later tag (repo rules 2 and 3).
2. **Held-out sources.**
   - Test on source galaxy IDs disjoint from training (by hash and by ID).
   - Also test on at least one **source family never used in training**: a different real catalogue (for example HUDF if training used COSMOS), or sources from a generative model, with clump counts or sizes outside the training range.
3. **Held-out substructure physics.**
   - Test CDM populations with a concentration-mass relation, truncation model or minimum mass not used in training.
   - Test subhalo normalisation and LOS amplitude **outside** the training ranges.
   - Test vortex parameters outside the training range.
4. **Leave-one-instrument-out.** Keep at least one real instrument's PSF, pixel grid and noise entirely out of training (Euclid VIS or HST WFC3 F160W, whichever the paper treats as primary), and evaluate on it.
5. **Held-out main-lens complexity.** Test multipole amplitudes above the training range, and one lens profile family not in training.
6. **Calibration data come only from the training simulator.** Temperatures, conformal thresholds and abstention thresholds are fitted only on training-side validation splits. Never fit them on any rung, held-out or covered.
7. **Report the clean R0 test separately.** The success criterion should include an allowed drop in clean accuracy, set in advance. This tests whether changes 4 and 5 actually protected clean accuracy.

---

## Sources (all opened and checked; quote is verbatim from the abstract unless marked)

### Strong lensing (DeepLense / ML4SCI marked *)

| # | Title | First author, year | ID | Quote (<15 words) |
|---|---|---|---|---|
| L1* | Deep Learning the Morphology of Dark Matter Substructure | Alexander, 2019 | arXiv:1909.07346 | "differentiate WIMP dark matter from other well motivated models, including vortex substructure" |
| L2* | Domain Adaptation for Simulation-Based Dark Matter Searches Using Strong Gravitational Lensing | Alexander, 2021 | arXiv:2112.12121; published ApJ 954, 28, DOI 10.3847/1538-4357/acdfc7 (per NSF PAR record) | "domain adaptation can significantly mitigate the losses in the model performance" |
| L3* | Decoding Dark Matter Substructure without Supervision | Alexander, 2020 | arXiv:2008.12731 | "infer the presence of substructure in dark matter halos" |
| L4* | Equivariant Neural Networks for Signatures of Dark Matter Morphology in Strong Lensing Data | Cheeramvelil, 2023 | **[no ID]** NeurIPS 2023 workshop page neurips.cc/virtual/2023/76224; NSF PAR 10526941 | "equivariant neural networks outperform state-of-the-art CNNs in both classification and regression tasks" |
| L5* | Lensformer: A Physics-Informed Vision Transformer for Gravitational Lensing | Velôso de Souza, 2023 | **[no ID]** neurips.cc/virtual/2023/76245 | "a toy example of classifying between simulations of different models of dark matter" |
| L6* | Masked Autoencoder Pretraining on Strong-Lensing Images for Joint Dark-Matter Model Classification and Super-Resolution | Prasha, 2025 | arXiv:2512.06642 | "yields a shared encoder that matches or exceeds a ViT trained from scratch" |
| L7* | FlowLensing: Simulating Gravitational Lensing with Flow Matching | Sayed, 2025 | arXiv:2510.07878 | "a Diffusion Transformer-based compact and efficient flow-matching model for strong gravitational lensing simulation" |
| L8 | Mining for Dark Matter Substructure: Inferring subhalo population properties from strong lenses with machine learning | Brehmer, 2019 | arXiv:1909.02005 | "the likelihood function for realistic simulations of population-level parameters is intractable" |
| L9 | Direct Detection of Dark Matter Substructure in Strong Lens Images with Convolutional Neural Networks | Diaz Rivero, 2019 | arXiv:1910.00015 | "less massive foreground LOS halos can have the same effect as higher mass subhalos" |
| L10 | Targeted Likelihood-Free Inference of Dark Matter Substructure in Strongly-Lensed Galaxies | Coogan, 2020 | arXiv:2010.07032 | "marginalization over stochastic model components like the distribution of substructure" |
| L11 | Estimating the warm dark matter mass from strong lensing images with truncated marginal neural ratio estimation | Anau Montel, 2022 | arXiv:2205.09126 | "a large population of realistic perturbers that would be undetectable on their own" |
| L12 | From Images to Dark Matter: End-To-End Inference of Substructure From Hundreds of Strong Gravitational Lenses | Wagner-Carena, 2022 | arXiv:2203.00690 | "place constraints on populations of lenses generated using a separate set of galaxy sources" |
| L13 | Hierarchical Inference With Bayesian Neural Networks: An Application to Strong Gravitational Lensing | Wagner-Carena, 2020 | arXiv:2010.13787 | "any disconnect between training sets and the distribution of real-world objects can introduce bias" |
| L14 | A Strong Gravitational Lens Is Worth a Thousand Dark Matter Halos: Inference on Small-Scale Structure Using Sequential Methods | Wagner-Carena, 2024 | arXiv:2404.14487 | "refine the distribution of simulated training images to better align with the observed data" |
| L15 | Robustness of Neural Ratio and Posterior Estimators to Distributional Shifts for Population-Level Dark Matter Analysis in Strong Gravitational Lensing | Filipp, 2024 | arXiv:2411.05905 | "they exhibit significant biases when confronted with slight deviations from the examples seen" |
| L16 | Substructure Detection in Realistic Strong Lensing Systems with Machine Learning | Tsang, 2024 | arXiv:2401.16624 | "realistic sources (COSMOS galaxies), lenses (power-law elliptical profiles with multipoles and external shear)" |
| L17 | Extracting the Subhalo Mass Function from Strong Lens Images with Image Segmentation | Ostdiek, 2020 | arXiv:2009.06639 | "the false-positive rate is around three false subhalos per 100 images" |
| L18 | Impacts of source morphology on the detectability of subhalos in strong lenses | Hughes, 2024 | arXiv:2403.04349 | "source complexity has little impact on the accuracy beyond 3 clumps" |
| L19 | Hunting for Dark Matter Subhalos in Strong Gravitational Lensing with Neural Networks | Lin, 2020 | arXiv:2010.12960 | "learn to reject the subhalos on the lensing arc of a smooth lens" |
| L20 | Sensitivity of strong lensing observations to dark matter substructure: a case study with Euclid | O'Riordan, 2022 | arXiv:2211.15679 | "noise and PSF for the Euclid VIS instrument" |
| L21 | Angular complexity in strong lens substructure detection | O'Riordan, 2023 | arXiv:2310.10714 | "very effective at causing false positive substructure detections" |
| L22 | Detecting the hidden population of low-mass haloes in strong lenses | O'Riordan, 2025 | arXiv:2509.02660 | "these multipole perturbations are degenerate with the population signal" |
| L23 | Testing strong lensing subhalo detection with a cosmological simulation | He, 2022 | arXiv:2202.10191 | "for the latter we find false positives" |
| L24 | Scanning For Dark Matter Subhalos in Hubble Space Telescope Imaging of 54 Strong Lenses | Nightingale, 2022 | arXiv:2209.10566 | "depends upon the assumed parametric form for the lens galaxy's mass distribution" |
| L25 | Gravitational imaging through a triple source plane lens: revisiting the ΛCDM-defying dark subhalo in SDSSJ0946+1006 | Ballard, 2023 | arXiv:2309.04535 | "subject to degeneracies among the lens mass model and the source light profile" |
| L26 | The Very Knotty Lenser: exploring the role of regularization in source and potential reconstructions using Gaussian Process Regression | Vernardos, 2022 | arXiv:2202.09378 | "the first quantitative framework for measuring degeneracies between the source and the potential perturbations" |
| L27 | Systematic errors in strong gravitational lensing reconstructions, a numerical simulation perspective | Enzi, 2019 | arXiv:1911.02581 | "no degeneracy between complexity in the lensing potential and the inferred amount of substructures" |
| L28 | Using wavelets to capture deviations from smoothness in galaxy-scale strong lenses | Galan, 2022 | arXiv:2207.05763 | "a Gaussian random field (GRF) that mimics a nonlocalized population of subhalos" |
| L29 | Posterior samples of source galaxies in strong gravitational lenses with score-based priors | Adam, 2022 | arXiv:2211.03812 | "a score-based model to encode the prior for the inference of undistorted images" |
| L30 | Detection of lensing substructure using ALMA observations of the dusty galaxy SDP.81 | Hezaveh, 2016 | arXiv:1601.01388 | "we explore the effects of various systematics, including antenna phase errors and source priors" |
| L31 | Low-mass halo perturbations in strong gravitational lenses at redshift z~0.5 are consistent with CDM | Ritondale, 2018 | arXiv:1811.03627 | "such a low detection threshold leads to many spurious detections and non-detections" |
| L32 | Quantifying the Line-of-Sight Halo Contribution to the Dark Matter Convergence Power Spectrum from Strong Gravitational Lenses | Şengül, 2020 | arXiv:2006.07383 | "they can be projected onto the main-lens plane as effective subhalos" |
| L33 | Substructure Detection Reanalyzed: Dark Perturber shown to be a Line-of-Sight Halo | Şengül, 2021 | arXiv:2112.00749 | "first dark perturber shown to be a line-of-sight halo" |
| L34 | Modelling the line-of-sight contribution in substructure lensing | Despali, 2017 | arXiv:1710.05029 | "line-of-sight haloes statistically dominate with respect to substructures" |
| L35 | Warm dark matter chills out: constraints on the halo mass function and the free-streaming length of dark matter with 8 quadruple-image strong gravitational lenses | Gilman, 2019 | arXiv:1908.06983 | "We model both main deflector subhalos and halos along the line of sight" |
| L36 | Turbocharging constraints on dark matter substructure through a synthesis of strong lensing flux ratios and extended lensed arcs | Gilman, 2024 | arXiv:2403.03253 | "full populations of subhalos and line-of-sight halos" |
| L37 | Neural posterior estimation of the line-of-sight and subhalo populations in galaxy-scale strong lensing systems | Dhanasingham, 2025 | arXiv:2511.17732 | "an important degeneracy between the line-of-sight halo mass-function amplitude and the subhalo mass-function normalization" |
| L38 | Strong gravitational lensing as a probe of dark matter | Vegetti, 2023 | arXiv:2306.11781 | "challenges and advances in terms of data, treatment of systematic errors and theoretical predictions" |
| L39 | HOLISMOKES -- IV. Efficient mass modeling of strong lenses through deep learning | Schuldt, 2020 | arXiv:2010.00602 | "images based on real observations from the HSC Survey for the lens galaxies" |
| L40 | HOLISMOKES -- II. Identifying galaxy-scale strong gravitational lenses in Pan-STARRS using convolutional neural networks | Cañameras, 2020 | arXiv:2004.13048 | "CNN performances rely heavily on the design of lens simulations" |
| L41 | deeplenstronomy: A dataset simulation package for strong gravitational lensing | Morgan, 2021 | arXiv:2102.02830 | "efficient, large-scale, and reproducible simulation of images of astronomical systems" |
| L42 | Beyond Gaussian Noise: A Generalized Approach to Likelihood Analysis with non-Gaussian Noise | Legin, 2023 | arXiv:2302.03046 | "building a data-driven noise model using a set of noise realizations from observations" |
| L43 | Domain Adaptation for Measurements of Strong Gravitational Lenses | Swierc, 2023 | arXiv:2311.17238 | "training only on simulated data results in poor performance on real data" |
| L44 | Strong lens modelling: comparing and combining Bayesian neural networks and parametric profile fitting | Pearson, 2021 | arXiv:2103.03257 | "sources extracted from the Hubble Ultra Deep Field" |
| L45 | Lens Modeling of STRIDES Strongly Lensed Quasars using Neural Posterior Estimation | Erickson, 2024 | arXiv:2410.10123 | "accounting for out-of-distribution shift" |
| L46 | Strong Gravitational Lensing Parameter Estimation with Vision Transformer | Huang, 2022 | arXiv:2210.04143 | "ViT could reach competitive results compared with CNNs" |
| L47 | Uncertainties in Parameters Estimated with Neural Networks: Application to Strong Gravitational Lensing | Perreault Levasseur, 2017 | arXiv:1708.08843 | "capture the uncertainties due to different levels of noise in the input data" |
| L48 | GraViT: Transfer Learning with Vision Transformers and MLP-Mixer for Strong Gravitational Lens Discovery | Parlange, 2025 | arXiv:2509.00226 | "leverages extensive pretraining of state-of-the-art Vision Transformer (ViT) models and MLP-Mixer" |

### Simulation-based inference under misspecification (general or astro)

| # | Title | First author, year | ID | Quote |
|---|---|---|---|---|
| S1 | A Trust Crisis In Simulation-Based Inference? Your Posterior Approximations Can Be Unfaithful | Hermans, 2021 | arXiv:2110.06581 | "ensembling posterior surrogates provides more reliable approximations and mitigates the issue" |
| S2 | Towards Reliable Simulation-Based Inference with Balanced Neural Ratio Estimation | Delaunoy, 2022 | arXiv:2208.13624 | "produces conservative posterior surrogates on all tested benchmarks and simulation budgets" |
| S3 | Investigating the Impact of Model Misspecification in Neural Simulation-based Inference | Cannon, 2022 | arXiv:2209.01845 | "no approach tested prevents failure in all cases" |
| S4 | Robust Neural Posterior Estimation and Statistical Model Criticism | Ward, 2022 | arXiv:2210.06564 | "explicitly modelling the discrepancies between simulations and the observed data" |
| S5 | Learning Robust Statistics for Simulation-based Inference under Model Misspecification | Huang, 2023 | arXiv:2305.15871 | "penalises those statistics that increase the mismatch between the data and the model" |

### Other astronomy

| # | Title | First author, year | ID | Quote |
|---|---|---|---|---|
| A1 | Deep Generative Models for Galaxy Image Simulations | Lanusse, 2020 | arXiv:2008.03833 | "significantly more realistic morphologies using these deep generative models compared to conventional parametric models" |
| A2 | Realistic galaxy image simulation via score-based generative models | Smith, 2021 | arXiv:2111.01713 | "produce large samples of synthetic observations tailored to a specific imaging survey" |
| A3 | Robustness of deep learning algorithms in astronomy -- galaxy morphology studies | Ćiprijanović, 2021 | arXiv:2111.00961 | "the effect of observational noise from the exposure time" |
| A4 | DeepMerge II: Building Robust Deep Learning Algorithms for Merging Galaxy Identification Across Domains | Ćiprijanović, 2021 | arXiv:2103.01373 | quote with the abstract's LaTeX tilde rendered as "~": "an increase of target domain classification accuracy of up to ~20%" |
| A5 | DeepAstroUDA: Semi-Supervised Universal Domain Adaptation for Cross-Survey Galaxy Morphology Classification and Anomaly Detection | Ćiprijanović, 2023 | arXiv:2302.02005 | "the extraction of dataset-specific, non-robust features" |
| A6 | E(2) Equivariant Neural Networks for Robust Galaxy Morphology Classification | Pandya, 2023 | arXiv:2311.01500 | "GCNNs achieve higher classification accuracy and are consistently more robust than their non-equivariant counterparts" |
| A7 | From Simulations to Surveys: Domain Adaptation for Galaxy Observations | Brauer, 2025 | arXiv:2511.18590 | "domain shifts in PSF, noise, backgrounds, selection, and label priors degrade transfer" |
| A8 | Neural Network Based Point Spread Function Deconvolution For Astronomical Applications | Wang, 2022 | arXiv:2210.01666 | "ignored this problem by assuming a fixed PSF in training and validation" |
| A9 | Forklens: Accurate weak-lensing shear measurement with deep learning | Zhang, 2023 | arXiv:2301.02986 | "two branches for taking galaxy images and point spread function (PSF) simultaneously" |
| A10 | Galaxy Image Deconvolution for Weak Gravitational Lensing with Unrolled Plug-and-Play ADMM | Li, 2022 | arXiv:2211.01567 | "our method's robustness to systematic PSF errors and network ablations" |
| A11 | Scaling Laws for Galaxy Images | Walmsley, 2024 | arXiv:2404.02973 | "scaling alone is not sufficient to address our domain gap" |
| A12 | Towards Galaxy Foundation Models with Hybrid Contrastive Learning | Walmsley, 2022 | arXiv:2206.11927 | "GZ-Evo pretraining, with or without hybrid learning, improves on direct training" |
| A13 | AstroCLIP: A Cross-Modal Foundation Model for Galaxies | Parker, 2023 | arXiv:2310.03024 | "embed both galaxy images and spectra into a shared, physically meaningful latent space" |
| A14 | AstroPT: Scaling Large Observation Models for Astronomy | Smith, 2024 | arXiv:2405.14930 | "follows a similar saturating log-log scaling law to textual models" |

### General ML

| # | Title | First author, year | ID | Quote |
|---|---|---|---|---|
| G1 | FiLM: Visual Reasoning with a General Conditioning Layer | Perez, 2017 | arXiv:1709.07871 | "a simple, feature-wise affine transformation based on conditioning information" |
| G2 | FFDNet: Toward a Fast and Flexible Solution for CNN based Image Denoising | Zhang, 2017 | arXiv:1710.04026 | "with a tunable noise level map as the input" |
| G3 | Robust and interpretable blind image denoising via bias-free convolutional neural networks | Mohan, 2019 | arXiv:1906.05478 | "these networks systematically overfit the noise levels for which they are trained" |
| G4 | General E(2)-Equivariant Steerable CNNs | Weiler, 2019 | arXiv:1911.08251 | "remarkable gains on CIFAR-10, CIFAR-100 and STL-10 when used as a drop-in replacement" |
| G5 | A ConvNet for the 2020s | Liu, 2022 | arXiv:2201.03545 | "ConvNeXts compete favorably with Transformers in terms of accuracy and scalability" |
| G6 | EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks | Tan, 2019 | arXiv:1905.11946 | "carefully balancing network depth, width, and resolution can lead to better performance" |
| G7 | Understanding Robustness of Transformers for Image Classification | Bhojanapalli, 2021 | arXiv:2103.14586 | "ViT models are at least as robust as the ResNet counterparts" |
| G8 | Measuring Robustness to Natural Distribution Shifts in Image Classification | Taori, 2020 | arXiv:2007.00644 | "little to no transfer of robustness from current synthetic to natural distribution shift" |
| G9 | Accuracy on the Line: On the Strong Correlation Between Out-of-Distribution and In-Distribution Generalization | Miller, 2021 | arXiv:2107.04649 | "out-of-distribution performance is strongly correlated with in-distribution performance" |
| G10 | Fine-Tuning can Distort Pretrained Features and Underperform Out-of-Distribution | Kumar, 2022 | arXiv:2202.10054 | "fine-tuning obtains on average 2% higher accuracy ID but 7% lower accuracy OOD" |
| G11 | Using Pre-Training Can Improve Model Robustness and Uncertainty | Hendrycks, 2019 | arXiv:1901.09960 | "pre-training may not improve performance on traditional classification metrics, it improves model robustness" |
| G12 | In Search of Lost Domain Generalization | Gulrajani, 2020 | arXiv:2007.01434 | "when carefully implemented, empirical risk minimization shows state-of-the-art performance across all datasets" |
| G13 | Improving robustness against common corruptions by covariate shift adaptation | Schneider, 2020 | arXiv:2006.16971 | "Replacing the activation statistics estimated by batch normalization on the training set" |
| G14 | Evaluating Prediction-Time Batch Normalization for Robustness under Covariate Shift | Nado, 2020 | arXiv:2006.10963 | "does not seem to perform as well under more natural types of dataset shift" |
| G15 | Tent: Fully Test-time Adaptation by Entropy Minimization | Wang, 2020 | arXiv:2006.10726 | "we optimize the model for confidence as measured by the entropy of its predictions" |
| G16 | Efficient Test-Time Model Adaptation without Forgetting (EATA) | Niu, 2022 | arXiv:2204.02610 | "severe performance degradation on in-distribution data after TTA" |
| G17 | Towards Stable Test-Time Adaptation in Dynamic Wild World (SAR) | Niu, 2023 | arXiv:2302.12400 | "TTA may fail to improve or even harm the model performance" |
| G18 | On Pitfalls of Test-Time Adaptation | Zhao, 2023 | arXiv:2306.03536 | "none of the existing methods are capable of addressing all common types" |
| G19 | RDumb: A simple approach that questions our progress in continual test-time adaptation | Press, 2023 | arXiv:2306.05401 | "all but one state-of-the-art methods collapse and perform worse than a non-adapting model" |
| G20 | Parameter-free Online Test-time Adaptation (LAME) | Boudiaf, 2022 | arXiv:2201.05718 | "sometimes fail catastrophically when their hyperparameters are not selected for the same scenario" |
| G21 | Can You Trust Your Model's Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift | Ovadia, 2019 | arXiv:1906.02530 | "traditional post-hoc calibration does indeed fall short" |
| G22 | Robust Calibration with Multi-domain Temperature Scaling | Yu, 2022 | arXiv:2206.02757 | "uses the heterogeneity in the domains to improve calibration robustness under distribution shift" |
| G23 | Post-hoc Uncertainty Calibration for Domain Drift Scenarios | Tomani, 2020 | arXiv:2012.10988 | "perturbations are applied to samples in the validation set before performing the post-hoc calibration" |
| G24 | Confidence Calibration for Domain Generalization under Covariate Shift | Gong, 2021 | arXiv:2104.00742 | "leverage multiple calibration domains to reduce the effective distribution disparity" |
| G25 | On Calibration and Out-of-domain Generalization | Wald, 2021 | arXiv:2102.10395 | "training or tuning models so they are calibrated across multiple domains" |
| G26 | Conformal Prediction Under Covariate Shift | Tibshirani, 2019 | arXiv:1904.06019 | "a weighted version of conformal prediction can be used to compute distribution-free prediction intervals" |
| G27 | Conformal prediction beyond exchangeability | Barber, 2022 | arXiv:2202.13415 | "we employ weighted quantiles to introduce robustness against distribution drift" |
| G28 | Conformal Prediction With Conditional Guarantees | Gibbs, 2023 | arXiv:2305.12616 | "given a collection of subgroups, our prediction sets guarantee coverage over each group" |
| G29 | Robust Validation: Confident Predictions Even When Distributions Shift | Cauchois, 2020 | arXiv:2008.04267 | "estimate the amount of expected future data shift and build robustness to it" |
| G30 | Uncertainty Sets for Image Classifiers using Conformal Prediction (RAPS) | Angelopoulos, 2020 | arXiv:2009.14193 | "a predictive set containing the true label with a user-specified probability" |
| G31 | Selective Classification for Deep Neural Networks | Geifman, 2017 | arXiv:1705.08500 | "the classifier rejects instances as needed, to grant the desired risk" |
| G32 | Why ReLU networks yield high-confidence predictions far away from the training data and how to mitigate the problem | Hein, 2018 | arXiv:1812.05720 | "produce almost always high confidence predictions far away from the training data" |
| G33 | Energy-based Out-of-distribution Detection | Liu, 2020 | arXiv:2010.03759 | "less susceptible to the overconfidence issue" |
| G34 | Out-of-Distribution Detection with Deep Nearest Neighbors | Sun, 2022 | arXiv:2204.06507 | "does not impose any distributional assumption" |
| G35 | A Simple Unified Framework for Detecting Out-of-Distribution Samples and Adversarial Attacks (Mahalanobis) | Lee, 2018 | arXiv:1807.03888 | "a confidence score based on the Mahalanobis distance" |
| G36 | Simple and Principled Uncertainty Estimation with Deterministic Deep Learning via Distance Awareness (SNGP) | Liu, 2020 | arXiv:2006.10108 | "ability to quantify the distance of a testing example from the training data" |
| G37 | Deep Deterministic Uncertainty: A Simple Baseline (DDU) | Mukhoti, 2021 | arXiv:2102.11582 | "residual connections and spectral normalization" |
| G38 | A Call to Reflect on Evaluation Practices for Failure Detection in Image Classification | Jaeger, 2022 | arXiv:2211.15259 | "a simple softmax response baseline as the overall best performing method" |
| G39 | Augmenting Softmax Information for Selective Classification with Out-of-Distribution Data (SIRC) | Xia, 2022 | arXiv:2207.07506 | "existing post-hoc methods perform quite differently compared to when evaluated only on OOD detection" |
| G40 | Deep Anomaly Detection with Outlier Exposure | Hendrycks, 2018 | arXiv:1812.04606 | "training anomaly detectors against an auxiliary dataset of outliers" |
| G41 | Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World | Tobin, 2017 | arXiv:1703.06907 | "the real world may appear to the model as just another variation" |
| G42 | Training Deep Networks with Synthetic Data: Bridging the Reality Gap by Domain Randomization | Tremblay, 2018 | arXiv:1804.06516 | "With additional fine-tuning on real data, the network yields better performance" |
| G43 | Solving Rubik's Cube with a Robot Hand (ADR) | Akkaya, 2019 | arXiv:1910.07113 | "a distribution over randomized environments of ever-increasing difficulty" |
| G44 | AugMix: A Simple Data Processing Method to Improve Robustness and Uncertainty | Hendrycks, 2019 | arXiv:1912.02781 | "helps models withstand unforeseen corruptions" |
| G45 | A simple way to make neural networks robust against diverse image corruptions | Rusak, 2020 | arXiv:2001.06057 | "properly tuned training with additive Gaussian and Speckle noise generalizes surprisingly well" |
| G46 | Understanding and Mitigating the Tradeoff Between Robustness and Accuracy | Raghunathan, 2020 | arXiv:2002.10716 | "improves robust error without sacrificing standard error for noiseless linear regression" |
| G47 | Adversarial Examples Improve Image Recognition (AdvProp) | Xie, 2019 | arXiv:1911.09665 | "a separate auxiliary batch norm for adversarial examples" |
| G48 | Examining the Impact of Blur on Recognition by Convolutional Networks | Vasiljevic, 2016 | arXiv:1611.05760 | "fine-tuning a pre-trained model with blurred images added to the training set" |
| G49 | On Classification of Distorted Images with Deep Convolutional Neural Networks | Zhou, 2017 | arXiv:1701.01924 | "fine-tuning with noisy images can alleviate much effect due to distorted inputs" |
| G50 | Improving the Robustness of Deep Neural Networks via Stability Training | Zheng, 2016 | arXiv:1604.04326 | "stabilize deep networks against small input distortions" |

### Gaps I could not fill with a verified source

- A strong-lensing paper that conditions on PSF or noise metadata, or that ablates input normalisation.
- Any lensing or astronomy use of TENT-style test-time adaptation, or of conformal prediction for classification.
- A lensing paper on keeping clean accuracy under randomisation.

These are open, which matters for novelty, but every recommendation in those areas rests on general ML evidence only.
