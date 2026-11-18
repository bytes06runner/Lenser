# P6 fix settings (pre-registration §8 items 3-5): research note

(Research note for D-078, copied from the working notes. NOT citable: the papers named here enter the bibliography only through the scripted literature search, rule 5.)

Scope: proposals only, nothing run, nothing in the repo changed. Every setting below must go into committed configs
plus a decision before `prereg-v1` (audit U5/U6). Numbers quoted from the repo are cited file:line.

## Sources checked on arxiv.org this session
- Ganin & Lempitsky, *Unsupervised Domain Adaptation by Backpropagation*: arXiv:1409.7495.
- Ganin et al., *Domain-Adversarial Training of Neural Networks*, JMLR 17 (2016): arXiv:1505.07818. Training details
  read in the JMLR PDF, §5.2.2: domain head "x→1024→1024→2"; λ_p = 2/(1+exp(−γp)) − 1 with γ = 10 "not
  optimized/tweaked"; feature extractor uses λ_p, domain head a fixed λ = 1; lr μ_p = μ0/(1+αp)^β (μ0 0.01, α 10,
  β 0.75, SGD, momentum 0.9); batches of 128, half source and half target. §5.1.2: hyperparameters were picked by
  "reverse validation" in the small-scale experiments.
- Guo et al., *On Calibration of Modern Neural Networks*: arXiv:1706.04599.
- Ovadia et al., *Can You Trust Your Model's Uncertainty?…*: arXiv:1906.02530. The abstract says post-hoc
  calibration (temperature scaling is one kind) gets worse under shift. That is why fix 5 exists.
- Zhao et al., *On Learning Invariant Representation for Domain Adaptation*: arXiv:1901.09453. Invariant features
  can fail when the label distributions or class-conditional distributions differ between domains.
- Alexander et al., *Domain Adaptation for Simulation-Based Dark Matter Searches Using Strong Gravitational
  Lensing*: arXiv:2112.12121 (ApJ 2023 per web search: journal reference UNVERIFIED). In the ar5iv rendering:
  ADDA, AdaMatch and Self-Ensemble on ResNet-18 and an equivariant network; no DANN. Epoch selection appears to use a
  **labelled** target validation set (my reading, check before quoting). We must not copy that.
- Ćiprijanović et al., *DeepMerge II*: arXiv:2103.01373 (DANN and MMD, simulation → SDSS, galaxy mergers).
- arXiv:2410.01203 (domain adaptation for lens finding): only seen in search results; UNVERIFIED.
None of these is in `paper/refs.bib` except Guo (`guo2017`). Each still has to enter through `lit_search.py` /
`make_bib.py` (rule 5).

## Repo facts relied on
- R0 = `deeplensesim_model_I` = `SimSettings()` defaults: `psf_fwhm 0.087` (deeplense_like.py:67), `background_rms
  0.01` (:72, flux units, multiplied by exposure in `simulate`, :594-597), exposure 10^3-10^3.5 (:73),
  `double_poisson True` (:74, :598-599); PRESETS :171-173. The noise is added AFTER the PSF render (:590-597).
- F1 0.2/0.45/0.6, F2 0.02/0.04/0.08 (p4_ladder_v1.yaml:30-35); F4/R4a use COSMOS bucket 9 (:39-40, :48).
- COSMOS pools are SHA-256 hash buckets (sources.py:8, :36-39): train [0-7], val [8], test [9]
  (p3b_cosmos_inventory_v2.yaml:15); 13,389 / 1,643 / 1,606 galaxies (results/p3b/cosmos_inventory_v2.json).
  `SimSettings.cosmos_buckets` defaults to 0-7 (deeplense_like.py:105). Training pool = yes, buckets 0-7.
- Splits: train 0, val 1, `dann_target` 2 (role train), `val_shift` 3 (role val), base seed 20261201
  (split_registry.yaml:41-44). The registry refuses a second entry on the same (base_seed, split_id) unless it
  `pairs_with` a TEST split (:3-5).
- Per-component random streams; adding a component leaves the others unchanged (deeplense_like.py:269-276).
- Model input = per-image min-max of the raw image, float16 (data.py:27, :92; ladder.py:146-147); train.py
  standardises with the training set's mean/std (:130-131), dihedral augmentation (:152-153), keeps best val NLL
  (:173-174). Temperature fit: `fit_temperature` (uncertainty.py:200), scalar only.
- resnet18_pt recipe: lr 3e-4, wd 0.05, warm-up 2, 50 epochs, seeds 0-4 (p4_final_models_v1.yaml:24, :28).
- Render cost per image, Mac (ladder_cost_v1.json): R0/F1/F2 about 0.002-0.010 s; R4a 0.11-0.28 s.
- Euclid VIS as derived in the design run (p4_design_r4_v1.json): seeing 0.16″, rms 0.0109 on 0.101″ pixels,
  exposure 2264 s, source amp 259.6, no double Poisson. This scale is NOT the R0 scale.
- Audit U5/U6 (P4_prep_audit.md:44, :60, :86-87): the fix settings are not specified and splits 2 and 3 are not
  hashed.

## Fix 3: realism augmentation (ResNet-18-pretrained, 5 seeds)
**Recommendation.** For each training image, draw two things independently from a new per-image stream
`augment` (component id 7):
- PSF: with probability ½ keep R0's 0.087″, otherwise draw log-uniform on [0.087, 0.6]″;
- noise: with probability ½ keep 0.01, otherwise draw log-uniform on [0.01, 0.08].

That gives 25% exactly R0, 25% blur only, 25% noise only and 25% both. Re-render each image with the simulator,
using the drawn `psf_fwhm`/`background_rms` and everything else as in the preset (the double Poisson is kept, as on
the F1/F2 rungs). Use the same lenses as training split 0: one augmented copy, 30,000 per class, shared by all 5
seeds (0-4, the same seeds as model b). Hash it. Recipe = resnet18_pt unchanged. Checkpoint = best NLL on an
augmented copy of split 1 (same draw rule).

**Justification.** Re-rendering is the only physically correct option: noise comes after the PSF and photon noise
depends on the noise-free flux. A stored image is already noisy and min-max scaled, so blurring it would smooth
its noise (a real telescope never does that), and noise added afterwards would be relative to each image's peak, not
in counts. Re-rendering is cheap (about 0.002-0.01 s per image), and it uses the same code path as the F1/F2 rungs.
Log-uniform is the scale-free choice. F2 is geometric (×2/×4/×8), so log-uniform gives equal mass per doubling.
Linear-uniform on [0.01, 0.08] would put 6/7 of the noisy draws above ×2. The ½ spikes keep R0 well represented, so
R0 performance is not traded away, and they include the R0 value exactly. Using the same lenses and the same size
means the only difference from model (b) is the observing conditions (a paired comparison per seed).

**Rejected.**
- Fresh draws every epoch: more variety, but the images cannot be hashed (U6) and it puts about 50× the rendering
  on the GPU job.
- Post-hoc blur and noise on stored images: physically wrong (see above).
- New lenses from a new split: mixes "new lenses" with "new conditions".
- Holding out the top severity (train only up to 0.45″ and ×4): an informative test of extrapolation, but it
  contradicts §8 ("drawn from the F1/F2 ranges"). It could be a labelled secondary only if decided before the tag.

**Risks and honest reporting.** F1 and F2 lie inside the training distribution of fix 3, so they are interpolation
and a gain there is expected by construction. Label those rungs "covered by augmentation" in every table. Claims
about fix 3 generalising may rest only on F3-F6 and on F7/R4a/R4b. F7/R4a are partly covered: the Euclid seeing of
0.16″ is in range, but noise and pixels are on a different scale. A registry problem: a train-role copy of split 0
is refused by the current rule (split_registry.yaml:3-5). It needs a new `pairs_with` rule for train-role
augmentation entries, a test, and a decision, or else an explicit per-image transform inside `p4_final_v1/train`.
The simulator also needs a per-image PSF/noise override, because `_build_instrument` is fixed per settings object.

## Fix 4: DANN (ResNet-18-pretrained, 3 seeds)
**Recommendation.**
- **Target:** an "R4a-like" population rendered from split 2: Euclid VIS + F3-medium lens spreads + real COSMOS
  galaxies from the **training pool, buckets 0-7** (never 8 or 9), through the ladder's instrument → resample →
  min-max path.
- **Size and class mix:** balanced, 10,000 per class unlabelled for training (indices 0-9,999), plus 1,000 per class
  (10,000-10,999) held out as a label-free diagnostic. Mac estimate about 1-2.6 CPU-h; re-estimate by script.
  Hash all of it, plus its galaxy IDs, into `disjoint`.
- **Domain head:** on the 512-d pooled features, 512→1024→1024→1, ReLU, binary cross-entropy (Ganin's
  x→1024→1024→2; dropout 0.5 would be our choice and is not from the source).
- **Gradient reversal:** λ_p = 2/(1+e^{−10p}) − 1, with p = step/total steps; the head itself is trained with λ = 1
  (Ganin §5.2.2).
- **Optimiser:** keep the resnet18_pt recipe (AdamW, 3e-4, warm-up then cosine, 50 epochs) rather than Ganin's SGD
  annealing, so the adversarial loss is the only change from model (b).
- **Batches:** 128 source + 128 target per step.
- **Seeds:** 0, 1, 2.
- **Checkpoint:** lowest R0 validation (split 1) NLL among epochs with p ≥ 0.5 (λ ≥ 0.987), so that a pre-adaptation
  epoch cannot be picked. Report the last epoch and the domain-head accuracy on the held-out target as label-free
  diagnostics. No target labels are used at any point.

**Justification.** DANN assumes ONE target domain. A survey's data would look like R4a (a real instrument, varied
lenses, real sources). R4b additionally changes the cdm class itself (pyHalo, line of sight), and aligning features
across such a class-conditional change can erase the signal (Zhao et al.). Pool 0-7 is the only pool that touches
neither validation nor test. A balanced mix avoids label shift (Zhao et al.).

**Rejected.**
- A mixture of single-factor rungs as the target: not a deployment domain, multimodal, and it includes changes to
  the substructure itself.
- R4b as the target: class-conditional shift, and line-of-sight rendering is costly.
- F7 alone: too narrow.
- Reverse validation: needs extra training runs; here the hyperparameters are fixed a priori instead.
- Selecting on target labels (as in Alexander et al.): forbidden.

**Risks.** R4a is the *matched target* for DANN. Report it as "in-domain for DANN"; the generalisation evidence is
on every other rung. The balanced target is optimistic, because real class mixes are unknown and
substructure-detectable lenses are presumably rare. Source-val NLL is a weak proxy for how well the model does on
the target. State this.

## Fix 5: condition-aware temperature
**Recommendation.** log T(ψ, σ) = a + b·ln(ψ/0.087) + c·ln(σ/0.01), with ψ = `psf_fwhm` and σ = `background_rms`
read from the rung's settings. At R0, T = e^a. Fit (a, b, c) by minimising the pooled NLL with equal weight per
condition, starting from a = ln T_R0 and b = c = 0. Also report the per-condition T_k from `fit_temperature` as a
diagnostic.

Fit data, from split 3:
- the same 3,000 lenses per class (equal to the split-1 size), rendered at 7 conditions: R0, F1 ×3, F2 ×3;
- 63,000 images in total, a few CPU-minutes.

Apply to every model and to each ensemble, which is pooled before scaling as in P-5 (preregistration.md:152-154).
- R0-grid rungs: covariates from settings (F3-F6 have R0 values, so they get e^a).
- Instrument rungs F7/R4a/R4b: ψ = derived seeing; σ = an "R0-equivalent" noise from a committed function of the
  derived background_rms, exposure, pixel-area and source-amplitude ratios. Report as secondary and labelled
  "extrapolated covariates".

**Justification.** Three parameters, positive by construction and multiplicative in both factors (it reduces to
Guo's scalar T). With 7 conditions on paired lenses the fit is well determined. Leave-one-condition-out NLL on
split 3 is a pre-stated check of the form, report only.

**Rejected.**
- β = 1/T linear in the covariates: convex, but it can turn negative when extrapolating.
- An interaction term: no joint F1×F2 condition in the fit set to identify it.
- Image-estimated noise from border pixels: works on every rung, but §8 says "recorded".
- Fitting on intermediate severities: departs from §8's "F1/F2 severities".

**Risks.** On F1/F2 the fit conditions equal the test conditions (on different lenses), so fix 5 is close to a
per-rung oracle temperature there. Label those rungs "fitted at the rung's own condition"; that result is an upper
bound for known-condition calibration. On F3-F6, fix 5 is just a refitted fix 1. Its only real test of
generalisation is the instrument rungs, which depend on the noise mapping. That mapping must be derived and unit
tested before the tag, or those rungs are dropped from fix 5 by a decision made now.
