<!-- Copy of the project brief supplied by Srijeet on 2026-11-15. Only change: AI product names are replaced by "the AI assistant" / "AI-assistant session". -->

# Dark matter, lensing and DeepLense: the complete overview

Nov 15, 2026 · @TriNet

## The whole picture on one page

We are building deep-learning models that read pictures of bent light and tell what kind of invisible dark matter bent them, and we are testing whether those models stay honest when the pictures look like real telescope data instead of clean simulations.

The story in five lines:

1. Most of the matter in the universe is invisible. We call it dark matter. We only notice it through its gravity.
2. Gravity bends light. When a heavy galaxy sits exactly in front of a more distant galaxy, the distant galaxy's light gets stretched into arcs or a ring. This is called strong gravitational lensing.
3. Small invisible clumps of dark matter inside the front galaxy add tiny wiggles to those arcs. Different kinds of dark matter make different kinds of clumps, so the wiggles carry clues about what dark matter is.
4. DeepLense is an open project (run through ML4SCI and Google Summer of Code) that trains neural networks on simulated lensing images to read those clues.
5. The weak spot of the whole field is that the networks learn on clean, computer-made images. Real telescope images are blurrier, noisier and messier. Our project measures how badly the networks break on realistic images, whether they become confidently wrong, and how to fix that.

**Kid version:** imagine a magnifying glass with invisible marbles stuck inside. You cannot see the marbles, but the picture behind the glass looks slightly warped where they sit. A robot learns to say 'there are marbles of type A in there' from the warping. We check whether the robot still works when the glass is dusty and the photo is blurry, and whether it admits when it is unsure.

**What we produce:** a reproducible benchmark (fixed rules written before we run anything), trained models, a paper (workshop version for NeurIPS ML4PS, full version for a journal such as RASTI), and a GSoC 2027 proposal built on our own results.

## Dark matter: what it is and how we know it exists

Dark matter is about 27% of everything in the universe, five times more than normal matter, and nobody has ever caught a single particle of it ([NASA](https://science.nasa.gov/?p=196128)).

**The pie of the universe.** Normal matter (stars, planets, gas, you) is about 5%. Dark matter is about 27%. Dark energy, a separate mystery that makes the universe expand faster, is about 68% ([NASA](https://science.nasa.gov/?p=196128)). Counting only matter, dark matter is about 85% of it ([Penn State, LZ news](https://igc.psu.edu/people/bio/mzc267)).

**What 'dark' means.** It does not shine, reflect or absorb light, at least not enough for us to detect. It still has mass, so it pulls on things with gravity ([NASA](https://science.nasa.gov/?p=196128)). Kid version: it is like an invisible person sitting on a trampoline. You cannot see them, but you see the dent.

### The backstory: how people found it

1. **1933, Fritz Zwicky.** The galaxies in the Coma cluster were moving so fast that the cluster should have flown apart. He proposed invisible 'dunkle Materie' (dark matter) holding it together ([APS News](https://www.aps.org/apsnews/2023/05/vera-rubin-paper-dark-matter)).
2. **1970s, Vera Rubin and Kent Ford.** They measured how fast stars orbit in the Andromeda galaxy. Stars far from the centre should move slower, like outer planets do. Instead the outer edges spun almost as fast as the middle ([Universe Today](https://www.universetoday.com/articles/fifty-years-of-dark-matter)). Something unseen was adding mass. Measurements of huge numbers of galaxies since then show the same thing ([Universe Today](https://test.universetoday.com/articles/fifty-years-of-dark-matter)).
3. **The baby picture of the universe.** The Planck satellite measured the oldest light in the cosmos, the cosmic microwave background, from 2009 to 2013 ([Science News](https://sciencenews.org/?p=24744)). The pattern in that light only fits if dark matter is there.
4. **Bent light.** Gravity bends light, so we can weigh galaxies and clusters by how much they distort what is behind them. The weight always comes out larger than the visible matter. This is the clue our project uses (next section).

### What could it be? The main suspects

- **WIMPs (weakly interacting massive particles):** heavy particles that barely touch normal matter. The most-searched idea. The LZ detector, 10 tonnes of liquid xenon a mile underground, has found no sign of them so far ([UT Austin](https://cns.utexas.edu/news/research/experiment-sets-tightest-limits-yet-proposed-dark-matter-particles), [The Weather Network](https://www.theweather.net/news/science/1-600-metres-underground-scientists-are-trying-to-open-the-door-to-the-hidden-side-of-the-universe.html)).
- **Axions:** extremely light particles. If dark matter is made of them, it can behave more like a wave than like grains of sand, which changes how it clumps.
- **Condensates and superfluids:** dark matter that behaves like a smooth fluid and can form spinning whirlpools called vortices. DeepLense's first paper compared exactly this kind of dark matter with WIMPs ([Alexander et al. 2020](https://arxiv.org/pdf/1909.07346v1.pdf)).

**Why this matters for us.** Underground detectors look for a particle hitting an atom. So far the only evidence for dark matter is its gravity ([Alexander et al. 2021](https://web3.arxiv.org/pdf/2008.12731)). Different suspects make different small-scale lumps, and gravity lets us see those lumps through lensing. That is the door our project walks through.

## Gravitational lensing: how gravity bends light and how we capture it

A heavy galaxy bends the light of a galaxy behind it into arcs or a ring, and the exact shape of that ring tells us how the mass, including the invisible part, is spread out.

**The idea.** Einstein's theory says mass curves space, and light follows that curve. He published the theory of a lens made by gravity in 1936 ([Wikipedia: strong lensing](https://en.wikipedia.org/wiki/Strong_gravitational_lensing)). Kid version: put a heavy bowling ball on a trampoline and roll a marble past it. The marble's path bends toward the ball. Light does the same around a galaxy.

**The three actors.**

- **Source:** a far-away galaxy that shines. We want to see it, but it sits behind something.
- **Lens:** a heavy galaxy in front, mostly made of dark matter. It does the bending.
- **Observer:** us, with a telescope.

**What we see.** When source, lens and observer line up almost perfectly, the light arrives from many directions and forms a full circle called an Einstein ring. Slightly off, it becomes arcs or two to four copies of the same object ([Gravitational Lenses as High-Resolution Telescopes](https://arxiv.org/pdf/1810.07265)). A typical galaxy lens makes a ring only about 0.5 arcseconds across, which is tiny: you need a sharp telescope ([same paper](https://arxiv.org/pdf/1810.07265)).

**Strong vs weak lensing.**

- **Strong lensing:** the dramatic case. Rings, arcs, multiple images. One system at a time. This is what DeepLense works with.
- **Weak lensing:** tiny stretching of thousands of background galaxies, measured only on average. Used to map dark matter across huge areas.

**Backstory.** The first real gravitational lens was found in 1979: the Twin Quasar Q0957+561, two images of one quasar with identical colour and spectra ([Wikipedia: Twin Quasar](https://wikipedia.com/wiki/Twin_QSO), [Walsh et al. history](https://arxiv.org/pdf/1912.07674)).

### How a lensing image gets captured

1. A telescope collects light on a camera chip made of pixels. Each pixel counts how much light landed on it.
2. The telescope and atmosphere blur every point of light a little. This blur pattern is called the **PSF (point spread function)**: think of it as the telescope's personal smudge.
3. Every image has **noise**: random speckle from counting light, from the sky glow and from the electronics.
4. The lens galaxy itself also shines and sits on top of the arcs, so it must be modelled or subtracted.
5. The result is a small cutout, often 64 x 64 to 150 x 150 pixels, with a bright blob in the middle and faint arcs around it.

**Which telescopes find lenses.** Hubble found the classic samples. Now Euclid (space) and the Rubin Observatory (ground) are surveying huge areas. Euclid alone is expected to find about 170,000 new strong lens systems ([Euclid ERO lens search](https://eprints.ncl.ac.uk/309875)). That flood of images is why deep learning is needed: no human team can inspect them all.

## Dark matter clumps and the clues they leave in lensing images

Different kinds of dark matter make different small clumps, those clumps add tiny wiggles to lensed arcs, and reading those wiggles is how lensing can tell the suspects apart.

**Halos and subhalos.** Every galaxy sits inside a big invisible ball of dark matter called a **halo**. Inside the halo float many smaller clumps called **subhalos**. Most are too small to hold stars, so they are completely dark. Kid version: the halo is a big bowl of jelly, and the subhalos are tiny invisible jelly beans floating inside it.

**Why the clumps matter.** The standard theory, cold dark matter (CDM, made of slow, heavy particles such as WIMPs), predicts a huge number of small subhalos ([line-of-sight halo study](https://web3.arxiv.org/pdf/2110.04512v1)). Other suspects predict a different picture:

- **Warm dark matter:** particles moving faster, which smooth out the smallest clumps. Fewer tiny jelly beans.
- **Axion-like (wave) dark matter:** clumps with a wavy, ripple-like inner structure.
- **Superfluid or condensate dark matter:** can form thin spinning whirlpools called vortices instead of round clumps. DeepLense's first paper simulated exactly this case ([Alexander et al. 2020](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsarx,edsarx.1909.07346)).

So counting and shaping the small clumps is a test of what dark matter is. Some researchers estimate that around 50 high-quality lens images could strongly test cold dark matter if no subhalo shows up ([Testing subhalo detection](https://pdf.arxiv.org/pdf/2202.10191)).

**How a clump shows up.** If a subhalo sits near the Einstein ring, it adds a small dent or kink to the ring's brightness pattern ([Constraints on dark matter from lenses](https://arxiv.org/pdf/1512.06507)). The dent is faint, a few pixels, and easy to confuse with noise. Kid version: a perfect ring of light with a tiny bump on it, like a bubble under a phone's screen protector.

**The classic method and its cost.** Astronomers fit a detailed mass model to each lens, pixel by pixel, a method called **gravitational imaging** ([Vegetti and Koopmans, via sterile neutrino paper](https://arxiv.org/pdf/1801.01505)). It works, but it is slow and expert-heavy. Searching arcs and rings this way has produced only three detections of low-mass dark (sub)halos so far ([Despali et al. 2024](https://arxiv.org/html/2407.12910v1)).

**A complication: clumps in between.** Dark-matter clumps floating anywhere along the line of sight between us and the source also add wiggles, not only those inside the lens galaxy. With deep imaging, these 'interlopers' can outnumber subhalos ([line-of-sight perturbers study](https://web3.arxiv.org/pdf/2110.04512v1)). A realistic test has to include them.

**Why deep learning helps.** A trained network can look at an image and answer in a fraction of a second, instead of hours of model fitting per lens. With 170,000 lenses coming from Euclid alone, that speed is the reason the field is moving to neural networks.

## DeepLense: the backstory

DeepLense is an open research group inside ML4SCI that, since 2019, has trained neural networks on simulated lensing images to tell different kinds of dark matter apart, and it now hosts dozens of student projects.

**Where it started.** The founding paper, *Deep Learning the Morphology of Dark Matter Substructure*, came from Stephon Alexander, Sergei Gleyzer, Evan McDonough, Michael Toomey and Emanuele Usai at Brown University and the University of Alabama ([arXiv 1909.07346](https://arxiv.org/pdf/1909.07346v1.pdf)). It was published in The Astrophysical Journal 893 (2020) 15 ([record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsarx,edsarx.1909.07346)). For the first time it used convolutional neural networks to classify simulated lensing images by their substructure, including vortex-shaped clumps from superfluid dark matter ([same record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsarx,edsarx.1909.07346)).

**Second step.** In 2020 the team showed that networks can also spot substructure without labels, using unsupervised learning ([Decoding Dark Matter Substructure without Supervision](https://arxiv.org/abs/2008.12731)).

**How it grew.** DeepLense became a regular Google Summer of Code project under ML4SCI. Students joined each summer, for example with vision transformers for dark-matter classification in GSoC 2022 ([GSoC 2022 project](https://summerofcode.withgoogle.com/archive/2022/projects/L557jFPL)). The group's site counts 24 contributions since 2019 ([deeplense.org](https://deeplense.org/research)).

**What the repository holds today** ([ML4SCI/DeepLense on GitHub](https://github.com/ML4SCI/DeepLense)). It is a collection of separate research projects, not one software package. Main areas:

- Classification of dark-matter substructure with CNNs, vision transformers, physics-informed networks (LensPINN, Lensiformer) and rotation-aware (equivariant) networks.
- Self-supervised learning and domain adaptation, including moving lens finding from simulated to observed images.
- Regression, for example estimating axion mass from images.
- Generation and super-resolution with diffusion models.
- Data pipelines for the Rubin Observatory (RIPPLe) and an 'AI scientist' agent project.

**The datasets** ([GitHub](https://github.com/ML4SCI/DeepLense)):

| Dataset | What it mimics |
| --- | --- |
| Model I | Simple synthetic lens and source, controlled noise |
| Model II | Euclid-like observing conditions |
| Model III | Hubble-like observing conditions |
| Model IV | Real galaxy shapes as the source, several colour channels |

The images are made with DeepLenseSim, built on the lensing libraries lenstronomy, pyHalo and Colossus ([GitHub](https://github.com/ML4SCI/DeepLense)). The common benchmark task has three classes: no substructure, cold dark matter subhalos, and axion-like substructure ([DeepLense benchmark summary](https://www.emergentmind.com/topics/deeplense-ml4sci-benchmark)).

**How to join.** Applicants email ml4-sci@cern.ch with the project title, a CV and test results, and are told not to email mentors directly ([HumanAI proposal page](https://humanai.foundation/gsoc/2023/proposal_DEEPLENSE4.html)).

## Glossary in plain words

Every hard term in this project, in one place; come back here whenever a word in the paper or in the AI assistant's output is unclear.

### Astronomy terms

| Term | Plain meaning | Kid version |
| --- | --- | --- |
| Dark matter | Invisible matter that only shows itself through gravity | An invisible person denting a trampoline |
| Halo | The big ball of dark matter around a galaxy | A bowl of jelly around a cherry |
| Subhalo | A smaller dark clump inside a halo | A jelly bean inside the jelly |
| Line-of-sight halo (interloper) | A dark clump between us and the source, not inside the lens | A smudge on your glasses, not on the window |
| Strong lensing | Gravity bending light into rings, arcs or copies | A wine-glass base warping the view behind it |
| Einstein ring | The full ring formed when everything lines up | Looking through a glass marble at a candle |
| Einstein radius | The size of that ring | How wide the ring is |
| Arcsecond | A tiny angle: 1/3600 of a degree | A coin seen from about 4 km away |
| PSF (point spread function) | How the telescope blurs a single point of light | The telescope's personal smudge |
| Noise | Random speckle in every image | TV static |
| SNR (signal-to-noise ratio) | How strong the real signal is compared with the noise | How loud your friend is compared with a noisy room |
| Simulation | A computer-made image with known ingredients | A practice exam with the answer key |
| lenstronomy, pyHalo | Python libraries that draw lensing images and dark clumps | Paint sets for fake universes |
| CDM / WDM / axion | Cold, warm and wave-like dark matter suspects | Different flavours of jelly bean |

### Machine learning and deep learning terms

| Term | Plain meaning | Kid version |
| --- | --- | --- |
| Neural network | A function with millions of adjustable numbers (weights) that learns from examples | A student who tunes many tiny knobs until answers come out right |
| Deep learning | Neural networks with many layers | A tall stack of those students passing notes upward |
| Training | Showing examples and nudging the weights to reduce mistakes | Practising with flashcards |
| Loss | The number that measures how wrong the model is | Your score of wrong answers |
| Epoch | One full pass over the training data | Going through the whole flashcard deck once |
| CNN (convolutional neural network) | A network that scans images with small sliding filters | A magnifying glass sliding over a picture looking for patterns |
| Vision transformer (ViT) | A network that cuts an image into patches and lets every patch compare itself with every other | A puzzle where each piece asks every other piece 'do we belong together?' |
| Attention | The mechanism that decides which parts of the input matter for each other | Highlighting the important words |
| Classification | Picking a category | Sorting socks into three drawers |
| Regression | Predicting a number | Guessing someone's height |
| Train / validation / test split | Data to learn from, data to tune with, data to judge on, kept separate | Homework, mock exam, final exam |
| Overfitting | Memorising the training data instead of learning the rule | Memorising the answer key, failing new questions |
| Accuracy | Fraction of correct answers | Marks out of 100 |
| ROC curve / AUC | How well the model separates two classes across all thresholds; AUC 1.0 is perfect | How well a sniffer dog separates 'bag with snacks' from 'bag without' |
| Calibration | Whether stated confidence matches reality: 80% sure means right 80% of the time | A weather forecaster whose '70% rain' days really rain 7 times in 10 |
| ECE (expected calibration error) | One number for how far confidence is from reality; lower is better | How far off the forecaster is on average |
| Temperature scaling | A simple fix that softens or sharpens a model's confidence | Telling an overconfident friend to tone it down |
| Abstention (reject option) | Letting the model say 'I don't know' when unsure | A student allowed to skip a question instead of guessing |
| Distribution shift / out-of-distribution | Test data that looks different from training data | Learning to drive in sunshine, then driving in fog |
| Domain adaptation | Methods that help a model trained on one kind of data work on another | Practising in a simulator, then adjusting to the real car |
| Self-supervised learning | Learning from unlabelled data by solving made-up puzzles (fill in the hidden patch) | Learning a language by guessing missing words |
| Data augmentation | Making new training examples by rotating, flipping or adding noise | Practising the same question written in different ways |
| Equivariance | Building in the rule that a rotated image should give a rotated answer | Knowing a cat is still a cat upside down |
| Ensemble | Several models voting | Asking five friends instead of one |
| Simulation-based inference (SBI) | Using millions of simulations to learn which settings could have made an image | Guessing a cake recipe by baking many cakes |
| Pre-registration | Writing your tests and success rules before you see results | Writing the marking scheme before the exam |
| McNemar test | A statistical test of whether two models really differ on the same items | Checking whether two students' different answers are luck or skill |

## Our project: what we build, what we solve, how we differ

We build a pre-registered stress test for dark-matter classifiers: train on clean simulations, test on a ladder of more realistic images, and measure not just accuracy but whether the model's confidence stays honest, then fix what breaks.

**Working title:** *Do dark-matter substructure classifiers know when they are wrong? A calibrated stress test under realistic observing shifts.*

### The problem we solve

Most DeepLense-style results train and test on the same kind of simulated image, so the reported accuracy is a best case. The field already knows the simulations are the weak link: neural estimators of subhalos had not been applied to observed lensing images, and the main limitation named is the simulations ([Wagner-Carena et al.](https://arxiv.org/pdf/2203.00690)). DeepLense's own notes warn that domain adaptation depends on having a representative target set ([deeplense.org](https://deeplense.org/research)). A model that is 95% accurate on its own test set but confidently wrong on real-looking data would mislead anyone using it on Euclid or Rubin images.

### What we build, step by step

1. **Rules first.** A pre-registration file: datasets, models, metrics, success thresholds, committed to git before any training. Same discipline as Exo-Gargantua.
2. **Baseline.** Reproduce a standard DeepLense classifier (a ResNet CNN and a small vision transformer) on the three-class task: no substructure, cold dark matter subhalos, axion-like substructure.
3. **Shift ladder.** Build test sets that move one step closer to reality at a time, using DeepLense's Models I to IV ([GitHub](https://github.com/ML4SCI/DeepLense)) plus our own controlled changes: different blur (PSF), more noise, real galaxy source shapes, and line-of-sight interloper clumps.
4. **Measure.** For each step: accuracy, ROC/AUC, calibration error (ECE), and accuracy when the model may abstain. Statistical tests and confidence intervals, not single numbers.
5. **Fix.** Try calibration (temperature scaling), ensembles, augmentation, and one domain-adaptation method. Check a question others rarely ask: does a fix that restores accuracy also restore honest confidence, or does it hide the problem?
6. **Release.** Code, data-generation scripts, trained models and every number reproducible from scripts, like your current repo.

**Kid version:** a robot learned to spot invisible marbles from clean cartoon pictures. We give it harder and harder photos (blurrier, noisier, real-looking backgrounds) and record, at each step, how often it is right and whether its 'I'm 90% sure' still means anything. Then we teach it to say 'I don't know' when it should.

### How we differ from others (honest version)

We are not first to ask about robustness, so the novelty has to be specific:

- **Already done by others:** robustness checks with extra noise and a background of low-mass perturbers for substructure detection ([Substructure Detection in Realistic Strong Lensing Systems](https://arxiv.org/pdf/2401.16624)); robustness of simulation-based inference methods to distribution shifts ([Robustness of NRE and SNPE](https://library.kab.ac.ug/Record/doaj-art-41bce4e343334a54b8faf1e5cadd42ae)); domain adaptation for lens finding inside DeepLense ([GitHub](https://github.com/ML4SCI/DeepLense)).
- **Our angle:** (a) the DeepLense dark-matter-type classification task specifically, where most student work stops at in-distribution accuracy; (b) calibration and abstention as the headline metrics, not only accuracy; (c) a step-by-step shift ladder so each realism factor's damage is measured separately; (d) pre-registered tests with statistical comparisons, which is rare in this literature and is already your strength.
- **Open risk:** someone in DeepLense or elsewhere may have done part of this. Week 1 of the work is a written novelty check, like `docs/novelty_check.md` in Exo-Gargantua. If the gap is taken, we shift the angle before writing code.

## Known flaws in the field, and our risks

The field's biggest flaw is that most results are tested on the same clean simulations they were trained on; our biggest risks are that part of our idea is already done and that the physics takes longer to learn than planned.

### Flaws in existing work

| Flaw | Why it matters | What we do about it |
| --- | --- | --- |
| Train and test on the same simulator | Accuracy looks great but says little about real telescopes | Shift ladder: test on harder, more realistic data than training |
| Accuracy is the only number reported | A model can be accurate on average yet confidently wrong on the hard cases | Report calibration (ECE) and accuracy with abstention |
| Three neat classes (none, CDM, axion) | Real dark matter is not a three-option quiz, and real lenses mix effects | State this limit clearly; add a regression or 'unsure' outcome as a stretch goal |
| Clumps between us and the source are often left out | They can outnumber subhalos in deep images ([line-of-sight study](https://web3.arxiv.org/pdf/2110.04512v1)) | Include interlopers as one rung of the ladder |
| Very few confirmed real detections | Only three low-mass (sub)halo detections from arcs so far ([Despali et al. 2024](https://arxiv.org/html/2407.12910v1)), so there is almost no real 'answer key' | Use realistic simulations as the test, and say plainly that real-data validation is future work |
| Many near-identical student repos | GSoC test solutions are often the same models on the same data | Our contribution is the testing method and honesty metrics, not a new architecture |

### Our risks

- **Novelty:** part of the idea may already exist. Fix: written novelty check in week 1; adjust the angle before coding.
- **Physics learning curve:** lensing has real maths (the lens equation, mass profiles). Fix: December is for learning and reproducing a baseline, not for new results.
- **Compute:** image models need GPUs. Fix: small models (ResNet-18, a small ViT), 64 x 64 or 128 x 128 images, Kaggle GPU sessions as in Exo-Gargantua.
- **AI-written code you don't understand:** the AI assistant can write a lot quickly, and mentors and reviewers will ask about every choice. Fix: you read and can explain every file; tests for every function; a decision log.
- **Scope creep:** diffusion models, foundation models and agents are tempting side quests. Fix: one question, one paper; extras go to a 'later' list.
- **GSoC is not guaranteed.** Fix: the paper stands on its own; GSoC is a bonus, and the ISRO internship is the fallback for summer 2027.

## Long-term projection, Nov 2026 to 2028

By the end of 2027 you should have two first-author papers (Exo-Gargantua and the dark-matter stress test), a GSoC application built on your own results, and MS/PhD or research-job applications out.

&#91;embedded content: roadmap · Nov 2026 to 2028 · 8 phases, each with a gate\]

Each diamond is a gate: don't start the next phase until it is passed. The highlighted phase is the GSoC proposal, in the window that ran March 16 to 31 in 2026 ([GSoC 2026 timeline](https://developers.google.com/open-source/gsoc/resources/downloads/GSoC2026Presentation.pdf?hl=ru)). Phase 2 uses the full Euclid DR1, expected around mid-2027 ([telescoper blog](https://telescoper.blog/?p=86875)).

## How we will work with the AI assistant

We reuse the Exo-Gargantua discipline: a CLAUDE.md of hard rules, phases with gates, every number from a script, and a review loop where you understand and can defend each piece before moving on.

**Set-up (one session).** A new repository, for example `deeplense-stress`, with a CLAUDE.md carrying over your hard rules: no hand-typed numbers, frozen test sets, verified citations only, seeds and git commit in every results file, heavy runs on Kaggle, stop and report when a gate fails.

**The loop for every phase.**

1. You state the goal of the phase in one paragraph, in your own words.
2. the AI assistant proposes a plan; you question anything you don't understand before it writes code.
3. the AI assistant writes the code plus tests.
4. You read every file and write a short explanation of it in `docs/decisions.md`. If you can't explain it, it isn't done.
5. Small run locally, full run on Kaggle.
6. A fresh review: a separate AI-assistant session, or a mentor, audits the phase without seeing your reasoning, looking for leaks between train and test data, wrong metrics and overclaims.
7. Flaws found go into the decision log with the fix. Then the next phase.

**First tasks, in order.**

- [ ] Novelty check: search arXiv, ADS and the DeepLense repo for calibration and shift-robustness work on substructure classification; write `docs/novelty_check.md`
- [ ] Read the founding DeepLense paper and one simulation-based inference paper; write a one-page summary of each in your own words
- [ ] Install lenstronomy and generate 10 lensing images by hand, changing one setting at a time
- [ ] Reproduce a DeepLense baseline classifier on the three-class dataset and record its accuracy
- [ ] Write the pre-registration: shift ladder, metrics, thresholds, sample sizes
- [ ] Make one small, genuine contribution to the ML4SCI DeepLense repository (a bug fix, a test, a doc)

## Sources

- [NASA: what the universe is made of](https://science.nasa.gov/?p=196128)
- [APS News: Vera Rubin and Zwicky history](https://www.aps.org/apsnews/2023/05/vera-rubin-paper-dark-matter)
- [Universe Today: Fifty Years of Dark Matter](https://www.universetoday.com/articles/fifty-years-of-dark-matter)
- [Science News: Planck's final results](https://sciencenews.org/?p=24744)
- [UT Austin: LZ 2025 results](https://cns.utexas.edu/news/research/experiment-sets-tightest-limits-yet-proposed-dark-matter-particles)
- [Penn State: LZ 2025 results](https://igc.psu.edu/people/bio/mzc267)
- [Wikipedia: Strong gravitational lensing](https://en.wikipedia.org/wiki/Strong_gravitational_lensing)
- [Wikipedia: Twin Quasar](https://wikipedia.com/wiki/Twin_QSO)
- [Gravitational Lenses as High-Resolution Telescopes](https://arxiv.org/pdf/1810.07265)
- [Euclid ERO lens search with CNNs](https://eprints.ncl.ac.uk/309875)
- [Constraints on dark matter from strong lenses](https://arxiv.org/pdf/1512.06507)
- [Line-of-sight perturbers study](https://web3.arxiv.org/pdf/2110.04512v1)
- [Testing subhalo detection with a cosmological simulation](https://pdf.arxiv.org/pdf/2202.10191)
- [Despali et al. 2024: two detected subhalos](https://arxiv.org/html/2407.12910v1)
- [Alexander et al.: Deep Learning the Morphology of Dark Matter Substructure](https://arxiv.org/pdf/1909.07346v1.pdf)
- [Alexander et al.: Decoding Dark Matter Substructure without Supervision](https://arxiv.org/abs/2008.12731)
- [ML4SCI/DeepLense on GitHub](https://github.com/ML4SCI/DeepLense)
- [DeepLense research page](https://deeplense.org/research)
- [DeepLense benchmark summary](https://www.emergentmind.com/topics/deeplense-ml4sci-benchmark)
- [From Images to Dark Matter (Wagner-Carena et al.)](https://arxiv.org/pdf/2203.00690)
- [Substructure Detection in Realistic Strong Lensing Systems](https://arxiv.org/pdf/2401.16624)
- [Robustness of NRE and SNPE to distributional shifts](https://library.kab.ac.ug/Record/doaj-art-41bce4e343334a54b8faf1e5cadd42ae)
- [GSoC 2022 DeepLense transformer project](https://summerofcode.withgoogle.com/archive/2022/projects/L557jFPL)
- [HumanAI DeepLense proposal page](https://humanai.foundation/gsoc/2023/proposal_DEEPLENSE4.html)
- [GSoC 2026 programme timeline](https://developers.google.com/open-source/gsoc/resources/downloads/GSoC2026Presentation.pdf?hl=ru)
- [Euclid DR1 revised timeline](https://telescoper.blog/?p=86875)
