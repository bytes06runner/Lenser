# Glossary

Plain-language meanings of every term used in this repo. The physics and ML basics
(dark matter, halo, PSF, calibration, ECE, ...) are in the glossary of
`docs/brief/overview.md`; this file adds the terms each phase introduces.
Format: **term** (phase added): meaning. *Analogy.*

## P0 terms (project infrastructure)

- **Provenance** (P0): the record of where a result came from: code version, seed, settings, data version, library versions. *The label on a medicine bottle: batch number, factory, date.*
- **Git commit hash** (P0): a 40-character fingerprint of one exact version of the code. *A page number in the project's history book.*
- **Dirty working tree** (P0): code with edits that are not committed yet, so no hash describes it. *A draft no one else can read.*
- **Git tag** (P0): a name pinned to one commit, e.g. `prereg-v1`. It stays fixed unless someone deletes or moves it, so our rule is to push tags to GitHub at once and never move them. *A bookmark with a title.*
- **Ancestor (commit)** (P0): a commit that came earlier in the same line of history. Used to prove the pre-registration came before the model freeze.
- **Content hash / SHA-256** (P0): a fingerprint of a file's or array's exact bytes; any change gives a new fingerprint. *A fingerprint for data.*
- **Data leakage** (P0): test examples (or near copies) sneaking into training, which makes scores look better than they are. *Seeing the exam questions while revising.*
- **Sealed test set** (P0): a test set whose file hashes are recorded and which code refuses to open until the models are frozen. *An exam paper in a sealed envelope.*
- **Frozen model / manifest** (P0): model weights whose hashes are recorded at a git tag; any retraining changes the hash and is caught. *A signed and dated answer sheet.*
- **Pre-registration** (P0, used in P4): writing tests and success rules before seeing results. *Writing the marking scheme before the exam.*
- **Macro (LaTeX)** (P0): a named placeholder like `\AccRZeroResnet` that a script fills with a number, so nobody types numbers into the paper. *Mail merge.*
- **Atomic write** (P0): write to a temporary file then rename, so a crash never leaves a half-written file.
- **Checkpoint (chunked)** (P0): saving each finished piece of a long job so a restart skips it. *A bookmark in a long book.*
- **CI (continuous integration)** (P0): GitHub runs the tests automatically on every push. *A spell-checker that runs every time you save.*
- **Pinned commit** (P0): a Kaggle job runs one exact commit, not "whatever is newest", so the run is reproducible.
- **Fixture** (P0): a tiny, fake input used only in tests.
- **Entry point** (P0): the script that produced a result; its path and hash go into provenance so an uncommitted script cannot produce "clean" results.
- **Stamp (checkpoint)** (P0): the config hash, seed, commit, uncommitted-edits fingerprint and dataset version saved with each chunk, so a chunk made under other settings or with uncommitted code is never reused.

## P1 terms (literature and novelty check)

- **arXiv** (P1): a free online server where most physics and ML papers are posted before or alongside journal publication; each paper has an ID like 1909.07346. *A public library's newest-arrivals shelf.*
- **DOI** (P1): a permanent identifier for a published article (e.g. 10.3847/1538-4357/ab7925); Crossref resolves it to the article. *An ISBN for papers.*
- **NASA ADS** (P1): the astronomy literature database; not used yet because it needs a personal API token.
- **Novelty check** (P1): a recorded search showing whether the research question was already answered. *Checking the patent office before building.*
- **Screening** (P1): sorting search hits into relevant and off-topic, with a reason recorded for each relevant one.
- **Full-text keyword scan** (P1): counting words in a paper's PDF text; zero matches is a hint, not proof.
- **NRE / NPE** (P1): neural ratio estimation / neural posterior estimation: networks that learn how likely parameter values are given an image (simulation-based inference). Used for numbers like subhalo abundance, not for class labels.
- **Posterior coverage** (P1): for an uncertainty range, how often the truth falls inside it; the regression version of calibration.
- **Aleatoric uncertainty** (P1): uncertainty from noise in the data itself (cannot be reduced by more training). *Fog you cannot see through, however good your eyes.*
- **Mean-variance estimator (MVE)** (P1): a network that predicts a value and its variance, used for aleatoric uncertainty.
- **Unsupervised domain adaptation (UDA)** (P1): domain adaptation that uses unlabelled target images (no answers needed for them).
- **Reliability diagram** (P1): a plot of stated confidence vs actual accuracy; a perfectly calibrated model lies on the diagonal.
- **Risk-coverage curve** (P1): error rate on the images the model chooses to answer (risk) vs the fraction it answers (coverage), as the "I don't know" threshold moves.
- **Lens finding vs substructure classification** (P1): "is this a lens at all?" vs "which kind of dark matter is in this lens?". Calibration is common for the first, not found for the second.
- **NT-Xent** (P1): a contrastive self-supervised loss whose name contains "temperature-scaled"; unrelated to calibration's temperature scaling.
- **ML4PS** (P1): the NeurIPS workshop "Machine Learning and the Physical Sciences"; our first target venue.

## P2 terms (data, simulator, first images)

- **Ray tracing** (P2): for each pixel, follow the light ray back through the lens with the lens equation β = θ − α(θ) to find which point of the source it shows. *Tracing which part of a room each spot on a funhouse mirror shows.*
- **Angular-diameter distance** (P2): the distance that makes *size = angle × distance* true in an expanding universe; the one lensing formulas need. **Luminosity distance** (defined from brightness) is larger by (1+z)².
- **Convergence κ / shear γ** (P2): how much the lens magnifies a small patch evenly (κ) and how much it stretches it in one direction (γ).
- **Critical curve** (P2): where magnification blows up; close to the Einstein ring. Arcs form here, so small perturbations show most here.
- **SIE** (P2): singular isothermal ellipsoid, the standard simple model of a lens galaxy's mass.
- **Point mass / NFW subhalo** (P2): two ways to model a dark clump: all mass in a point (DeepLense Models I-III; easier to detect) or spread out like a real halo (NFW profile; harder to detect).
- **Subhalo mass function** (P2): how many clumps there are per unit mass, dN/dm ∝ m^β; CDM has β ≈ −1.9.
- **Inverse-CDF sampling** (P2): drawing random numbers from a distribution by pushing uniform random numbers through the inverse of its cumulative distribution.
- **de Broglie wavelength** (P2): the size over which a particle behaves like a wave, h/(m·v); for ultra-light (axion-like) dark matter it is of galactic size.
- **ULDM** (P2): ultra-light dark matter, pyHalo's name for wave-like (axion-like) dark matter.
- **Residual image** (P2): image with an effect minus image without it; how we see the tiny substructure signal.
- **Shortcut** (P2): an easy cue that separates classes in training but is not the real signal (candidate here: ring size). *Passing because the answer was always option C.*
- **Proper scoring rule** (P2): a score (NLL, Brier) that you cannot improve by misreporting your probabilities.
- **AUGRC** (P2): area under the generalised risk-coverage curve: the average rate of answered-and-wrong predictions; proposed as a fix for AURC's flaws.
- **Covariate / label / concept shift** (P2): the images change / the class frequencies change / the rule linking images to classes changes.
- **Provenance (of a dataset)** (P2): where a file really came from and who made it; unknown for the Kaggle mirrors.
- **SeedSequence / spawn key** (P2): numpy's way to make many independent random streams from one seed; our key is (split, class, index, ingredient). *Numbered lottery drums that never share balls.*
- **Paired images** (P2): two images from the same seed under different settings, identical except for the one switched factor; lets a ladder rung measure that factor alone.
- **Min-max normalisation** (P2): rescaling each image so its smallest pixel is 0 and its largest is 1 (as in the GSoC copy).
- **Manifest** (P2): a list of every file with its size and SHA-256 fingerprint, so a copy can be checked file by file.
- **Pickle (in .npy files)** (P2): Python's object serialisation; loading a pickled file can run code, so we refuse such files from unverified sources.

## P3 terms (methods review, D-033)

- **Plateau (training)** (P3): a stretch of epochs where the loss does not move (here: stuck at chance level) before learning starts. *Pushing a heavy cupboard: nothing, nothing, then it slides.*
- **Pretraining / ImageNet weights** (P3): starting from a network already trained on everyday photos instead of random numbers. *Hiring someone who already knows how to see edges and shapes.*
- **One-cycle schedule** (P3): the learning rate rises for the first part of training, then falls. *Warm up, sprint, cool down.*
- **Weight decay (L2 vs decoupled)** (P3): a pull of all weights towards zero; Adam adds it to the gradient (L2), AdamW applies it directly (decoupled).
- **Proper scoring rule** (P3): a score (NLL, Brier) that is best only when the stated probabilities are the true ones, so it cannot be gamed.
- **Plug-in vs debiased estimator** (P3): the plug-in ECE is too large on finite data because random scatter in each bin counts as error; the debiased version subtracts the expected scatter. *Weighing yourself with shoes on, then subtracting the shoes.*
- **Equal-mass bins** (P3): bins holding the same number of images instead of the same width of confidence.
- **Class-wise ECE** (P3): calibration checked for every class's probability, not only the winning class.
- **AURC / E-AURC / AUGRC** (P3): areas under risk-coverage curves; one number for how well confidence separates right from wrong answers. E-AURC removes the part due to accuracy alone; AUGRC counts undetected errors averaged over all thresholds.
- **Paired bootstrap** (P3): re-drawing the same test images for both models many times to get an interval for their difference.
- **Holm correction** (P3): a stricter bar for each test when several tests are run together.

## P3b/P3c terms (information limit, populations, real sources)

- **Oracle S/N** (P3): signal-to-noise of the substructure for an observer who knows the lens and source exactly; an upper bound.
- **Marginalised S/N** (P3c): the part of that signal that small changes of the lens and source parameters cannot imitate (linear projection). *The dent that no change of camera angle explains.*
- **Refit S/N** (P3c): the same after an actual non-linear least-squares refit of the lens and source. It is an *upper bound*: the fit starts at the true values and may miss a better (more absorbing) smooth fit.
- **Sensitivity function** (P3): the astronomers' version: the lowest subhalo mass a given lens image could detect at each position.
- **Nuisance parameters** (P3c): parameters we do not care about (lens and source shape) that can mimic the signal we do care about.
- **Fisher matrix / SVD projection** (P3c): the mathematics of "which image changes can small parameter changes produce", used to remove them.
- **pyHalo** (P3b): a Python library that draws physically normalised populations of dark-matter haloes for lensing.
- **Truncated NFW (TNFW)** (P3b): the standard density profile of a dark-matter halo, cut off at a tidal radius.
- **Mass sheet (negative convergence)** (P3b): a uniform sheet pyHalo adds so that the average total mass is unchanged by the clumps.
- **Line-of-sight haloes / multi-plane lensing** (P3b): clumps between us and the source, at other distances; light is bent at several planes in turn.
- **COSMOS sample / Sérsic twin** (P3b): real Hubble galaxy images used as sources; the twin is the smooth profile fitted to the same galaxy.
- **Pre-registration draft** (P4): the plan for the confirmatory tests, written before they are run; frozen only by the `prereg-v1` tag.
- **Prior-aware information limit** (P4, D-052): the substructure S/N for an observer who knows the population the lens and source are drawn from but not this image's values; S/N^2 = b^T (I + A Sigma A^T)^-1 b. Equals the oracle when every nuisance parameter is fixed in the population (in R0 only the source position still varies, so it sits a little below the oracle), the flat-prior limit when the population is very wide. With a line of sight, `snr_prior_los` also counts the unknown interloper haloes (D-055 to D-058).
- **Ideal-observer accuracy** (P4): the best accuracy any classifier can reach for two classes separated by S/N d in Gaussian noise, Phi(d/2).
- **Confidence gap** (P4, D-053): mean confidence minus accuracy over the images a model PREDICTS as a class; zero for a perfectly calibrated model.
- **Intersection-union test** (P4): a test that two effects hold together; its p-value is the larger of the two p-values.
- **Lensing-blind floor** (P4): a simple classifier on brightness, ring size, shape and radial profile only; the level any lensing-aware model must beat.
- **Random-matrix inflation t*** (P4, D-057): a factor by which the sample covariance of a few dozen line-of-sight renders is stretched so that, inside the inverse, it behaves like the true covariance; removes the optimistic bias of the plain estimate for Gaussian clutter.
- **Cross-fit** (P4, D-057, D-058): build the detector from some samples and measure its noise on held-out ones; a conservative estimate.
- **Sealed set** (P4, D-059): a rung's images with a committed SEAL.json of their file hashes; opened only through `lenser.seal.open_sealed_set` after the tags.

## P4/P5 terms (tag, amendments, evaluation)
- **Pre-registration tag** (`prereg-v1`): a git label on one commit that fixes the plan; it is never moved, so anyone can check what was planned before the results.
- **Amendment** (A1): a dated, tagged change to the plan after the tag, with its reason and what existed at the time; by our own rule it is post hoc.
- **Attainable p-value:** the smallest p-value a test can produce at all (for a bootstrap with B resamples, about 1/B one-sided, 2/B two-sided); if it is above the multiple-testing bar, the test can never pass.
- **Smooth ECE:** calibration error measured with a smooth kernel instead of bins; its kernel width is chosen as the point where the error equals the width (Błasiok and Nakkiran 2023).
- **Failure-detection AUROC:** the chance that a randomly picked correct answer was given with more confidence than a randomly picked wrong one; 0.5 means confidence says nothing about errors.
- **Frozen run clone:** a separate checkout used only to run long jobs, so that editing code elsewhere cannot change (or mark as dirty) a run in progress.

## P5 terms (evaluation and real images)

- **Logits** (P5): the three raw scores a classifier gives before they are turned into probabilities (softmax). P5 saves them for every frozen model and sealed image, so every later number is computed from files. *The judges' raw marks before they are converted to a ranking.*
- **Symmetry lower bound** (P5, U11): rotating or flipping a lens image cannot change its true class, so if a model gives different answers for the 8 rotated/flipped views, at least the minority views must be wrong. The average share of such views is a lower bound on the error rate, measurable without labels. *If a witness tells the same story differently when asked from different angles, some versions must be wrong.*
- **Abstention at a frozen threshold** (P5): the model answers only when its top probability is above a cut-off fixed on R0 validation images (so that it answers 80% of them); the share below the cut-off on a new set shows whether the model "notices" it is unsure there.
- **Energy score / Mahalanobis score** (P5, U11): two out-of-distribution scores. Energy uses all three logits (higher = less familiar); Mahalanobis measures how far an image's internal features lie from the training classes' feature clouds. *How strange a face looks to someone who has only met one family.*
- **Cohen's kappa vs raw agreement** (P5, U11): raw agreement is the share of images where two models give the same class; kappa subtracts the agreement expected from their class shares alone. When both models give almost every image the same class, kappa can be near 0 or undefined (0/0) although agreement is near 100%, so both are reported.
- **Mutual information (ensemble)** (P5, U11): how much the five seeds of one architecture disagree with each other on an image; 0 for a single model by construction.

## P6 terms (fixes)

- **Temperature scaling** (P6 fix 1): dividing a model's raw scores by one number T before turning them into probabilities. T > 1 makes the model less sure, T < 1 more sure. T is fitted on clean validation images only. *Turning down the volume of an overexcited speaker by a fixed amount.*
- **Deep ensemble** (P6 fix 2): averaging the probabilities of several copies of the same network trained from different random starts. Their disagreements soften overconfident answers. *Asking five doctors and averaging their opinions.*
- **Realism augmentation** (P6 fix 3): training on images whose blur and noise are drawn at random for each image, so the network has seen bad observing conditions before the test.
- **DANN, domain-adversarial training** (P6 fix 4): a second small network (the domain head) tries to tell training simulations from unlabelled realistic images by looking at the main network's features. A gradient-reversal layer pushes the main network to make that impossible, so its features look alike for both kinds of image. The realistic images' true classes are never used.
- **Gradient reversal** (P6 fix 4): a layer that passes values forward unchanged and flips the sign of the learning signal on the way back, so one part of a network learns to defeat another.
- **Condition-aware temperature** (P6 fix 5): a temperature that depends on the observing conditions known for each image: log T = a + b ln(PSF/0.087) + c ln(noise/0.01). It is fitted on practice images at known blur and noise levels. It can only respond to shifts in those conditions.
- **Leave-one-condition-out check** (P6 fix 5): fit the rule on all conditions but one, then test it on the one left out, to see whether it carries over to a condition it was not fitted on.
- **Same-seed baseline** (P6, D-124): a repaired ensemble is compared with the original ensemble built from the same random starts and the same number of members, so that "more models" is not mistaken for "a better repair".

## P6 terms (stage 2)

- **Worst-class Brier** (P6 stage 2): the Brier score computed separately on each true class's images; the largest of the three is reported. A method cannot look good by fixing two classes while the third stays broken. *A school judged by its weakest subject, not its average.*
- **Fix bar** (P6 stage 2): a shifted exam counts as "fixed" only if the improvement is significant (Holm), consistent across at least 4 of 5 seeds, at least the pre-set minimum size, and the worst-class Brier ends clearly below 0.60 (a uniform guess scores 2/3).
- **Last-layer Laplace** (M2): treat the final layer's weights as a bell curve around their trained values, not as fixed numbers; predictions become less certain where the features are far from the training data.
- **Relative Mahalanobis abstention** (M1): refuse an image whose features are less familiar than a chosen share of clean validation images, where familiarity is the distance to the nearest class cloud minus the distance to one broad cloud of all images.
- **Domain randomisation** (M5): train on images whose observing conditions (blur, noise, brightness) are drawn at random for each image, hoping the network learns to ignore them. *Practising driving in many weathers so no single weather surprises you.*
- **Covered vs unseen shift** (P6 stage 2 and 3): a shift whose generator was used in training is "covered"; doing well there is not evidence of generalisation. Only "unseen" (held-out) shifts test generalisation.
- **Non-inferiority on R0** (P6): a new method may not make clean images worse: the one-sided upper 95% bound of its accuracy drop, and of its worst-class Brier increase, must both stay below 0.01.
- **Separability check, K2** (P6): train a network directly on realistic dark-matter images to see whether the images contain the information at all. If even that network cannot tell the classes apart, no repair could.

## P6 terms (stage 3)

- **Ray map** (D-159): for every pixel, the point in the source plane where its light ray came from, after all the lensing. Stored once per lens, it lets the GPU paint any source behind that lens in milliseconds. *A map of where each window in a funhouse mirror actually looks.*
- **Ray-map bank** (D-159, D-160): the stored ray maps for many lenses, computed slowly on CPUs (pyHalo and lenstronomy) and reused by the GPU in every training step.
- **Counterfactual triplet** (D-160): one lens ray-shot three times, smooth (no_sub), with CDM subhaloes and with a vortex, with everything else the same. Images from a triplet differ only in the dark matter. *The same photo taken three times, changing only one thing.*
- **Supersampling** (D-160): computing each pixel's brightness at several points inside it (4 x 4 here) and adding them, instead of only at its centre. Small, sharp sources are drawn wrongly at one point per pixel.
- **Exact parts / hybrid deflection** (D-161): the sharp parts of the lens (main-lens centre, point-like clumps) are computed from their formulas at every sub-pixel; only the gentle remainder is interpolated from the bank.
- **Foreground map** (D-161 amendment 2): how far haloes in front of the main lens push each ray before it reaches the main lens. The exact parts are evaluated where the ray really arrives.
- **Arcsinh stretch** (D-162): dividing by the noise level and taking arcsinh, so faint pixels stay about linear and bright arcs are compressed; one number range then suits every image.
- **FiLM conditioning** (D-162): the network is told the observing conditions (blur, pixel size, noise, exposure) and uses them to scale and shift its internal channels. *A photographer who knows the camera settings before judging the photo.*
- **Group DRO** (D-162): "distributionally robust" training that keeps a weight for each group of images (class x source type x difficulty) and raises the weight of whichever groups are currently worst, within limits.
- **Privileged teacher / distillation** (D-160, D-162): a teacher network trained on perfect (noiseless, unblurred) images; the student, seeing the degraded image, learns to match the teacher's probabilities. The student learns how sure it is allowed to be. *A pupil copying the confidence of someone who saw the answer clearly.*
- **Ablation** (D-160): training again with one ingredient removed (A: no condition information; B: no clean share, teacher or pairing; C: simple Sersic sources only), to see whether that ingredient mattered.
- **Memorisation gap** (D-160): accuracy on images of lenses the network trained on minus accuracy on new lenses (same kind of galaxies). A large gap means the bank is too small.
- **Memory-mapped file** (D-162 "Two runs per session"): an array kept in a file on disk that a program reads as if it were in memory; the operating system loads the parts used and shares them between processes, so two training runs read one copy of the bank. *Two readers sharing one library book.*
- **Plug-in score** uses a fitted quantity, here the background galaxy's brightness, as if it were known. Any uncertainty in that fit can change the interpretation of the score.
- **Log likelihood ratio** compares how well two models explain the measured pixels. For the conditional halo scan a positive value favours the tested halo over the smooth lens.
- **Counterimage** is another image of the same source formed by gravitational lensing. The same patch of source light can appear at different sizes and orientations.

### D-450 · Spatial spectroscopy

- **Spatially resolved spectroscopy** measures how light varies with
  wavelength at different places in an image.
- **Light centroid** is the brightness-weighted average position over
  an assigned region. Its first moment sums each position times its
  assigned light. Divide that sum by the total light to get the centre.

### D-471

- **Smooth twin** — a simulated version of a lens without the injected
  halo. It can supply a training label. The blind detector never sees
  a companion image.
- **Hard negative** — a misleading location that receives a high score.
  The proposed training rule asks the correct site to beat it.
- **Adverse threshold comparison** — give the candidate the stricter
  alarm threshold and the rival the more permissive one. A win must
  survive that disadvantage.

### D-472

- **Spatial contrast** means a score at one site minus the score at
  another site in the same picture. Adding a constant changes neither
  the contrast nor the order.
- **Channel rank** counts the independent directions in the measurements.
  Full rank on an artificial panel gives no assurance that a measurement
  contains information about a halo.
- **Streaming QR** reduces successive blocks of equations to triangular
  form while preserving the least-squares problem. It avoids keeping
  all the measurements in memory together.

### D-473

- **Throughput** is completed work per unit of wall time. Here the
  work unit is an exposure scored with both comparison banks.
- **Resident set size (RSS)** is the memory a process has in RAM.
  Adding each overlapping process's peak is conservative because
  they can peak at different times and count shared pages twice.
