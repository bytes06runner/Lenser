# Lenser primer: the whole project in plain words

For Srijeet, written 2026-11-17. This is a standalone file: paste it into any chat assistant, then ask it to teach
you one section at a time (suggested prompts are at the end). It explains what we study, why it matters, how we do
it, and where we are. **There are no result numbers in this file** (rule 1): the real numbers live on the generated
pages `docs/generated/P3b_evidence.md` and in `results/`. Deeper notes: `docs/brief/overview.md` (physics background),
`docs/learning/P0_explained.md` to `P4_explained.md`, `docs/glossary.md`.

---

## 0. The project in three sentences

1. Astronomers want to learn **what dark matter is** by looking at tiny distortions in images of galaxies that are
   bent by gravity ("strong lenses").
2. Neural networks (in the DeepLense project) can sort simulated lens images into three dark-matter types with high
   accuracy, but they are trained and tested on **clean, idealised simulations**.
3. We test, under a strict pre-registered protocol, whether those networks **know when they are wrong** once the
   images become more realistic, and we compare their confidence with a **physics yardstick** that says how much
   dark-matter information is actually in each image.

Kid version: a robot learned to spot invisible marbles in clean cartoon pictures. We show it blurrier, noisier,
more realistic photos, one change at a time, and ask two questions each time: is it still right, and when it says
"I'm 90% sure", is it still right 90% of the time? We also work out, for every photo, whether the marbles can be
seen at all, so we can tell "the robot is bad" apart from "nobody could do this".

---

## 1. Dark matter

**What it is (what we know).** Galaxies spin too fast, galaxy clusters hold together too tightly, and the early
universe's leftover light (the cosmic microwave background) has a pattern that only fits if there is about five
times more mass than we can see. This extra mass does not shine, absorb or reflect light; it only pulls with
gravity. We call it dark matter.

*Analogy:* a playground roundabout spinning so fast that the children should fly off, yet they don't. Something
invisible must be holding them on. Dark matter is that invisible hold, and it makes up most of the mass in the
universe.

**What we do not know.** What dark matter is made of. Two families of ideas matter for us:

- **Cold dark matter (CDM):** heavy, slow particles. Gravity pulls them into clumps of every size, so a big galaxy's
  dark-matter cloud ("halo") should be full of many small clumps ("subhalos"), like raisins in a cake.
- **Axion-like / wave-like dark matter:** extremely light particles that behave more like waves than like
  marbles. Waves interfere and smooth out the smallest clumps; some models predict wave patterns and spinning
  defects called **vortices** instead of many tiny raisins.

**Why small clumps are the key test.** On the scale of whole galaxies both ideas look almost the same. They differ
on the **smallest scales**: how many tiny clumps exist and what shape they have. So if we can measure small,
invisible clumps, we learn what dark matter is. But tiny dark clumps emit no light. The only way to "see" them is
through their gravity, and that brings us to lensing.

---

## 2. Gravitational lensing

**The idea.** Mass bends the path of light (Einstein's general relativity). A massive galaxy in front of a more
distant galaxy acts like a **magnifying glass made of gravity**. If the two line up almost exactly, the background
galaxy's light is stretched into an arc or a full ring, called an **Einstein ring**. Its size (the **Einstein
radius**) tells us the mass of the front ("lens") galaxy.

*Analogy:* look at a candle through the curved bottom of a wine glass. You see the flame stretched into a ring. If
the glass has a tiny bump, the ring gets a tiny wiggle exactly where the bump is.

**Why it helps with dark matter.** A small dark clump sitting near the ring adds a tiny extra bend: a small dent,
brightening or wiggle in the arc. The clump is invisible, but its **fingerprint on the ring** is not. CDM (many
small raisins) and axion-like dark matter (smoother, wave and vortex patterns) leave different fingerprints.

**The catch (why this is hard).** The fingerprints are tiny and they can be imitated or hidden by ordinary things:

- **Blur (PSF):** every telescope smears points into small blobs.
- **Noise:** the camera adds random speckle.
- **The lens galaxy itself:** its exact mass, shape and the tidal pull of neighbours ("shear") change the ring far
  more than a small clump does. If you don't know the lens exactly, a small change in the lens can mimic a clump.
- **The background galaxy:** real galaxies are clumpy and irregular, so a knot of stars in the source can look like
  a lensing wiggle.
- **Line of sight:** there are other dark clumps anywhere along the path between us and the source, not only
  inside the lens galaxy. They add their own wiggles ("interlopers").

---

## 3. The machine-learning side: DeepLense

**DeepLense** is an open project of the ML4SCI organisation (it takes Google Summer of Code students). It simulates
lens images and trains neural networks to classify them into three classes:

| Class | What the simulated lens contains |
|---|---|
| `no_sub` | a smooth lens, no small clumps |
| `cdm` | a smooth lens plus CDM-like subhalos |
| `axion` (vortex) | a smooth lens plus axion-like vortex substructure |

Typical models: **ResNet** (a convolutional neural network, CNN; it scans the image with small learned filters) and
**vision transformers** (ViT; they cut the image into patches and let every patch "attend" to every other).
Reported accuracies on their own simulated test sets are high.

**The problem.** The test images come from the same simulator, with the same settings, as the training images.
That is a best case. Real telescope images differ in blur, noise, lens variety, real source galaxies and
line-of-sight clumps. This change between training data and real use is called **distribution shift** or the
**simulation-to-reality gap**. The danger is not only that accuracy falls; it is that the model stays **confidently
wrong**, so a scientist would trust a wrong answer.

---

## 4. Calibration: does "90% sure" mean 90%?

A model outputs probabilities, for example 0.9 for `cdm`. The model is **calibrated** if, among all the images
where it says 0.9, it is right about 90% of the time.

*Analogy:* a weather forecaster who says "70% chance of rain" is good if it rains on about 70% of those days. A
forecaster who says "99%" every time and is right only half the time is dangerous, even if they are right more
often than a coin.

What we measure:

- **Accuracy:** how often the top guess is right.
- **Confidence gap (overconfidence):** average confidence minus accuracy, for the images the model labels with a
  given class. Zero means honest; positive means overconfident. We compute it per **predicted** class (decision
  D-053), because a perfectly honest model then has zero gap.
- **ECE, NLL, Brier score:** standard scores of how good the probabilities are.
- **Selective prediction / abstention:** let the model say "I don't know" on its least confident images and see
  whether the accuracy on the rest goes up. If confidence is honest, abstaining on low-confidence images removes
  mostly wrong answers.

---

## 5. Our method, part 1: the shift ladder

Instead of jumping straight from clean simulations to "realistic", we climb a **ladder**: each rung re-renders the
**same** test lenses and changes **one** realism factor, so the damage from each factor can be measured on its own.

| Rung | What changes |
|---|---|
| R0 | the clean benchmark, like DeepLense's own test set |
| F1 blur | wider telescope blur (three levels) |
| F2 noise | more camera noise (three levels) |
| F3 lens diversity | lens galaxies vary in mass, shape and shear instead of being all alike (three levels) |
| F4 source | real galaxy images (from the Hubble COSMOS survey) as the background source, plus a matched control |
| F5 physical subhalos | CDM clumps drawn from a physics-based population model (pyHalo) instead of the benchmark's recipe |
| F6 line of sight | extra dark clumps along the whole path, not only in the lens |
| F7 instrument | conditions like Euclid's VIS camera and Hubble's F160W filter |
| R4a, R4b | several factors at once: a "realistic observation" rung and a "realistic everything" rung |

Each rung has 2,500 images per class. The sets are **sealed**: a fingerprint file (`SEAL.json`) is committed, and
the evaluation code refuses to open a set whose files do not match it.

---

## 6. Our method, part 2: the information limit (our key idea)

When a model fails on a hard image, there are two very different explanations:

1. the model is bad (a better model could do it), or
2. the dark-matter fingerprint is simply **not in the image** (no model could do it).

To tell these apart, for every test image we compute a **signal-to-noise ratio (S/N)** of the dark-matter
fingerprint: how big the fingerprint is compared with the noise and with everything that can imitate it.

*Analogy (the dented car):* you must decide whether a car has a small dent, from a grainy photo.

- **Oracle:** you have a perfect photo of the same car without the dent. Any difference is the dent. This is the
  easiest case.
- **Flat-prior refit:** you know nothing about the car. You try every possible car shape and ask whether one of
  them explains the photo without a dent. Many dents can be "explained away". This is the hardest case.
- **Prior-aware:** you know which car models are common in this showroom. In between the two above, and the most
  realistic yardstick. Formula: S/N² = bᵀ(I + AΣAᵀ)⁻¹b, where b is the fingerprint, A says how the image changes
  when the lens or source changes, and Σ says how much lenses and sources vary in the population.
- **Unknown line of sight:** other dents from other cars (interloper clumps) are also in the photo, at random
  places. They are extra clutter that the fingerprint must stand out from. We estimate this clutter by simulating
  many random line-of-sight realisations (a Monte Carlo estimate) and correct for the estimation error with a
  random-matrix correction and a cross-fitted bound (decisions D-055 to D-058).

From the S/N we also get the **best accuracy any classifier could reach** in a simplified picture: Φ(S/N / 2), where
Φ is the bell-curve's cumulative function.

**What the design runs already show (descriptive, no trained model yet; see the generated page for numbers):**

- With physically realistic CDM clumps (pyHalo), almost all images carry a fingerprint **below the detectable
  level** once the lens is not known exactly. So high CDM accuracy on the benchmark must come from something other
  than detecting realistic clumps.
- The axion/vortex fingerprint is strong on the benchmark, where every lens looks alike, but shrinks a lot when
  lens galaxies vary. That suggests models may be using a **shortcut** (the fixed lens) that disappears in reality.
- Treating line-of-sight clumps as unknown clutter cuts the S/N further.

**The scientific question this makes possible:** does a model's **confidence track the information** actually in
the image? An honest model should become less sure exactly where the physics says the signal has gone. That link
between neural-network confidence and a per-image physics limit is the core of the paper.

---

## 7. What we predicted in advance (pre-registered)

Written down and to be locked with a git tag **before** any trained model sees a shifted image:

- **C2:** on the physical-subhalo rung, more than half of CDM images are below detectability (a replication on
  fresh images).
- **P-1 (shortcut collapse):** from the clean rung to the most diverse-lens rung, accuracy on vortex images falls
  AND overconfidence on vortex predictions grows.
- **P-2:** that overconfidence grows more for vortex than for CDM predictions.
- **P-3:** the realistic yardstick (refit S/N) predicts when a model is right better than the oracle does.
- **P-4:** on physical CDM clumps, models say "cdm" more overconfidently than on the benchmark.
- **P-5:** the standard fix (temperature scaling, fitted on clean validation data) does **not** remove the vortex
  overconfidence on the diverse-lens rung.

Sixteen tests in total, corrected for multiple testing (Holm), each with what would count **against** it. A
prediction that fails is still a result and is reported.

---

## 8. Why the rules are so strict

Most mistakes in ML papers come from small, invisible choices: peeking at the test set, trying ten analyses and
reporting the best, or typing a number from memory. Our guards:

- **Pre-registration** (`docs/preregistration.md`, tag `prereg-v1`): plan locked before results.
- **Frozen models** (tag `models-frozen-v1`) and **sealed test sets**: code refuses to evaluate otherwise.
- **No leakage:** training, validation and test images come from separate random seeds; a check compares content
  hashes across them.
- **Provenance:** every results file stores the code version, seeds, settings and package versions; results from
  uncommitted code are marked dirty and cannot reach the paper.
- **Statistics:** bootstrap intervals that respect that the same lens appears on every rung, exact McNemar tests on
  paired images, multiple-testing correction, and a robustness rule (the effect must hold for at least 80% of
  training seeds).
- **Independent audits** at every phase, and only verified citations.

*Analogy:* a magician's trick is only convincing if the audience shuffled the cards. Pre-registration is letting the
audience shuffle.

---

## 9. Where we are (phase P4) and what comes next

| Phase | Status |
|---|---|
| P0 setup, P1 literature and novelty, P2 learning and data, P3 baseline | done |
| P4 pre-registration | in progress: sealed test ladder being generated and sealed (Kaggle CPU); information limits computed; remaining: line-of-sight runs, final training config, then the `prereg-v1` tag (only with Srijeet's yes) |
| P5 | train final models (GPU), freeze them, evaluate on every rung |
| P6 | fixes: temperature scaling, deep ensembles, augmentation, one domain-adaptation method |
| P7 | papers: a 4-page ML4PS workshop paper and a full RASTI journal paper |
| P8 | GSoC proposal and upstream contribution drafts |

Later, an **exploratory** look at real telescope data (Hubble lenses from the SLACS, BELLS and BELLS GALLERY surveys
and Euclid's first lens catalogue), labelled exploratory because real lenses have no ground-truth labels.

**What counts as a strong result here (honest version).** Not "we discovered what dark matter is". A strong,
publishable contribution is: a reproducible, pre-registered measurement showing **which realism factor breaks which
dark-matter classifier, whether its confidence stays honest, and whether the information was even there**, plus
which fixes repair confidence rather than just accuracy. If the predictions fail, that is also reported and still
useful.

---

## 10. Glossary (short)

- **Halo / subhalo:** a cloud of dark matter around a galaxy / a smaller clump inside it.
- **Strong lensing, Einstein ring, Einstein radius:** see section 2.
- **PSF (point spread function):** the blur pattern of a telescope.
- **Shear:** a stretching of the lens's effect by nearby mass.
- **Source galaxy / COSMOS:** the background galaxy being lensed / a Hubble survey whose real galaxy images we use.
- **pyHalo:** a physics code that draws realistic populations of dark-matter clumps; **lenstronomy:** a code that
  renders lensed images.
- **Line of sight / interlopers:** dark clumps between us and the source that are not in the lens galaxy.
- **Distribution shift:** test data that differs from training data.
- **Calibration, confidence gap, ECE, NLL, Brier:** see section 4.
- **Temperature scaling:** dividing a model's raw scores by one number fitted on validation data to make the
  probabilities more honest.
- **Deep ensemble:** averaging several networks trained from different random starts.
- **Domain adaptation:** training methods that try to make a model work on a different kind of data.
- **Signal-to-noise ratio (S/N):** how big a signal is compared with the noise (plus anything that can imitate it).
- **Pre-registration:** publishing the analysis plan before seeing the results.
- **Bootstrap:** estimating uncertainty by resampling the data many times.
- **McNemar test:** a test of whether two paired sets of right/wrong answers differ.
- **Holm correction:** a rule that makes each test stricter when you run many tests.

---

## 11. How to learn from this file

Paste the whole file into a chat assistant, then try prompts like:

1. "Explain section 1 to me as if I were 12, then as if I were a first-year physics student."
2. "Draw an ASCII sketch of strong lensing and show where a subhalo would change the ring."
3. "Why can a small change in the lens galaxy imitate a dark-matter clump? Give a simple numerical example."
4. "Explain the formula S/N² = bᵀ(I + AΣAᵀ)⁻¹b step by step, with a 2-pixel toy example."
5. "What is calibration in classifiers? Show me a reliability diagram with made-up numbers."
6. "Why is pre-registration important in science? Give examples of what goes wrong without it."
7. "Quiz me on this file with 10 questions, one at a time."

Search terms for videos and articles: "dark matter evidence rotation curves", "gravitational lensing Einstein
ring", "cold dark matter vs fuzzy dark matter", "dark matter substructure strong lensing", "neural network
calibration temperature scaling", "distribution shift machine learning", "pre-registration replication crisis".
Before citing anything you find in our papers, it must go through the scripted literature search (rule 5).

---

## 12. Check yourself (answers at the bottom)

1. Why can't we just photograph a dark-matter subhalo?
2. Why is high accuracy on the DeepLense test set not enough to trust a model on real images?
3. What does it mean for a model to be calibrated?
4. Why does each ladder rung change only one thing?
5. A model fails on an image whose prior-aware S/N is far below 1. Is the model bad?

<details><summary>Answers</summary>

1. It emits no light; we only see its gravity, through the small distortion it adds to a lensed arc.
2. The test set comes from the same simulator settings as training; real images differ (blur, noise, lens
   variety, real sources, line of sight), and the model may stay confident while being wrong.
3. Among images where it says "p% sure", it is right about p% of the time.
4. So that any change in accuracy or confidence can be blamed on that single factor.
5. Not necessarily: the fingerprint is not in the image, so no model could do much better than guessing. What we
   then check is whether the model's confidence dropped accordingly (it should have).

</details>
