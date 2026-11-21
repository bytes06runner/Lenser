# Real telescope images (U11), explained

For Srijeet, written 2026-11-21. Plan: amendment A3 (`docs/preregistration_amendments.md`, `configs/u11_protocol_v1.yaml`),
decisions D-098 to D-104. Code: `src/lenser/u11.py`, `scripts/u11_prepare.py`, `u11_infer.py`, `u11_analyse.py`.
No results here.

## 1. Why real images cannot be "graded"

Nobody knows the true answer for a real lens. Under cold dark matter every galaxy has small dark clumps, so "no
substructure" is not a real-world label; the vortex (axion) class has no confirmed real example; and the few claimed
detections in real lenses depend on how the lens was modelled. So accuracy and calibration cannot be measured on real
images. Saying "validated on real data" would be false.

## 2. What we can measure without answers

- **Rotation test (the strongest one).** Turning or mirroring a picture cannot change what is in it. We show each
  model the same lens in 8 orientations. If its answer changes, at least one answer is wrong. That gives a minimum
  error rate with no labels at all. If it changes its answer while confident every time, it does not know it is wrong.
  We run the same test on the simulated exam sets, where the true answers are known, to show how close this minimum
  is to the real error rate.
- **"Does this look unfamiliar?" scores.** Three standard scores of how strange an input looks to a model. Good models
  should rate real images as stranger than the training images.
- **Declining to answer.** How often a model's confidence falls below its frozen cut-off.
- **Agreement.** Do the 5 copies of a model (different random starts) agree? Do the three model types agree?
- **Controls with a known answer.** Galaxies that are not lenses (SLACS targets that turned out not to lens) and empty
  patches of sky. A confident "dark matter clumps here" on those is wrong by definition.

## 3. The data and how it is prepared

- Hubble: SLACS survey, 70 lenses and 41 non-lens galaxies (one excluded automatically), F814W band; 19 lenses also in
  F160W. Euclid: 185 grade-A lenses from the first public release, and one sky patch per lens.
- Each picture: centred, the bright foreground galaxy's light removed (Euclid's published model; for Hubble our own
  fitted model), cut to the same 7.5-arcsecond field, resized to the 150 x 150 grid the models learned on, and scaled
  to [0, 1]. Two other versions (light kept; brightness clipped) check that the conclusions do not hinge on these
  choices. Every prepared file is fingerprinted; the models will be shown exactly those files.

## 4. Why we wrote all this down first

If we looked at the models' answers first, we could (even without meaning to) pick the version of the analysis that
looks best. Writing the rules first, and tagging them in git, makes the result trustworthy.

## 5. Questions (answers at the bottom)

1. Why is a changed answer under rotation proof of an error?
2. Why is the rotation test only a lower bound on the error rate?
3. Why do we remove the foreground galaxy's light?
4. Why are non-lens galaxies useful if they have no dark-matter label?
5. Why is "validated on real data" not allowed in the paper?

---

<details><summary>Answers</summary>

1. The lens is the same object in every orientation, so at most one class can be right; two different answers cannot
   both be right.
2. A model could give the same wrong answer in all 8 orientations; that error is invisible to the test.
3. The simulated training images had no foreground light, so leaving it in would test something the models never saw.
4. Their correct answer is "this is not a lensed image at all", so a confident substructure call there is a known error.
5. Because no real image has a true substructure label: we can only describe behaviour, not check correctness.
</details>
