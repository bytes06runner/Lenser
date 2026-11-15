# P2 explained (part 1 of P2: research, sources and the first images)

*P2 is not finished. This note covers what was done on 2026-11-15 and will be extended when the data
part is complete.*

## What we did, in plain words

1. **Looked under the hood of the data.** Before training anything, we read the code that made the DeepLense
   images (DeepLenseSim), not only its READMEs. *Like reading a recipe before trusting the cake's label.*
   Several labels did not match the recipe (`docs/research/P2_findings.md` §2). The biggest: the
   "Euclid-like" and "HST-like" sets, as coded, add no noise at all.
2. **Tried to download the official datasets.** Every documented link is dead (HTTP 404). A script records
   this with the date, so anyone can re-check (`results/p2/source_check.json`, page
   `docs/generated/P2_evidence.md`).
3. **Checked licences.** The simulator, lenstronomy and pyHalo have open licences. The main DeepLense repository
   has **none**, so we may read and cite it but must not copy its code.
4. **Drew eleven lensing images, one change at a time** (`notebooks/P2_lenstronomy_tour.ipynb`): source alone →
   ring → arcs → lens shape → mass → subhalos → vortex → blur → noise → pixel size → lumpy source.
5. **Wrote a maths primer** (`docs/learning/P2_math_primer.md`) linking each image to its equation.

## The three ideas to remember

- **The signal is tiny.** Subhalos change the picture only slightly. You see them in the *residual* (image with
  minus image without), not in the picture. *Like spotting one wrong note in an orchestra.*
- **Every realism factor shrinks the signal or fakes it.** Blur and big pixels smear it; noise drowns it; knots in
  the source galaxy imitate it. Each is a rung of our planned shift ladder.
- **Easy hidden cues are dangerous.** In DeepLenseSim the "no substructure" class is the only one without extra
  mass, so its rings should be slightly smaller (expected from the physics, not yet measured). A network could learn *ring size* instead of *clump shape* and look
  brilliant, then fail confidently on real lenses whose masses vary. This is a **hypothesis** to test, not a finding.
  *Like a student who passes because every correct answer in the practice test was option C.*

## Data: what you chose and what happened (D-024)

You chose **our own simulator + one Kaggle copy**.
- **Simulator** (`src/lenser/sim/deeplense_like.py`, walkthrough in `docs/learning/P2_simulator_walkthrough.md`):
  re-makes DeepLense Model I with a seed per image, so train and test can never overlap and any image can be
  re-made. Every hard-coded number is a switch. *Like a recipe card where every ingredient amount is written down
  and can be changed one at a time.*
- **Kaggle copy:** downloaded, unpacked safely (no pickled files allowed), every file fingerprinted (SHA-256 list
  committed). It has the expected layout, but we still do not know who made it, so it is used only to compare with
  published numbers.

## New terms

See `docs/glossary.md`, section *P2 terms*.

## Five questions

1. Why is a ring smaller if you put luminosity distances into the Einstein-radius formula?
2. Why does a point-mass subhalo 100 times lighter shift the light about 100 times less?
3. Temperature scaling makes a model less overconfident. Why can it never change the model's accuracy?
4. What is a *shortcut*, and which possible shortcut did the notebook reveal in DeepLense-style data?
5. Model IV puts the same source galaxies in train and validation. What rule of ours does that break, and what does it do to the validation score?

---

<details>
<summary>Answers (try first)</summary>

1. Luminosity distance is (1+z)² times the angular-diameter distance, so D_L and D_S are too large. Also
   D_LS = D_S − D_L is not the true lens-to-source distance. The ratio D_LS/(D_L·D_S) comes out smaller, and
   θ_E is its square root times the mass term, so the ring is smaller.
2. Its Einstein radius scales as √m, and the shift at distance r is about θ_E,sub² / r ∝ m. So the shift is
   proportional to mass: 100× lighter means about 100× smaller shift.
3. It divides every logit by the same positive number T. That keeps their order, so the top class never changes;
   only how peaked the probabilities are.
4. An easy cue that separates classes in training but is not the real signal. Here, possibly ring size: only the
   CDM and vortex classes add mass near the ring, so their rings are slightly larger.
5. Rule 4 (no leakage: disjoint source galaxies across splits). The validation score measures how well the model
   handles *galaxies it has already seen*, so it overstates performance on new galaxies.

</details>
