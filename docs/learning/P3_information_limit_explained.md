# The information limit, explained (P3/P3b/P3c; D-034 to D-042)

For Srijeet, written 2026-11-16. Code: `src/lenser/oracle.py`, `src/lenser/information.py`,
`src/lenser/sim/sources.py`, the `pyhalo_cdm` option in `src/lenser/sim/deeplense_like.py`. Numbers live only in
`docs/generated/` pages; none here.

## The question in one sentence

For each image: **how much real evidence of dark-matter clumps is in it?** If there is almost none, an honest
classifier should be unsure; if a classifier is confident anyway, it is using something else.

## Three versions of "how much evidence"

*Analogy: deciding whether a photo of a car has a dent.*

1. **Oracle S/N** (`lenser.oracle`): you are given a perfect photo of the *same car without the dent*. Subtract
   it, and whatever is left is the dent. Divide by the photo's noise: that is the oracle signal-to-noise. It is
   generous: in reality nobody hands you the undented car.
2. **Linearised marginalised S/N** (`lenser.information.project_out`): you only know roughly what the car looks
   like (its make, angle, lighting can vary a little). Remove every part of the "dent" that could also be
   explained by a slightly different angle or lighting; what remains is evidence that only a dent explains.
   Mathematically: whiten the signal by the noise, then project out the directions in which small changes of
   the 14 lens and source parameters move the image (an SVD does this).
3. **Refit S/N** (`lenser.information.refit_snr`): instead of "small changes", actually search for the best
   smooth car (a least-squares fit of the 14 parameters to the dented photo). What the best smooth fit cannot
   match is the evidence. This checks that the linear shortcut in (2) is not misleading.

Lensing astronomers use the same idea, called a *sensitivity function* (D-037). We did not invent it; we use it
to grade classifiers.

## What we found (descriptive, numbers in the generated pages)

- In the DeepLense recipe as coded, the **vortex** looks huge for the oracle but almost disappears after the
  refit: it mostly acts like *a slightly heavier lens* (bigger ring). Because every lens in the recipe has
  exactly the same mass, "bigger ring = vortex" is an easy shortcut.
- The trained classifiers are near-perfect and very confident on vortex images *with the least real evidence*:
  they use the shortcut. For the cold-dark-matter class, their confidence mostly follows the real evidence,
  though they are somewhat overconfident on the images with the least evidence.
- With the subhalo mass slope that DeepLenseSim's own docstring states, the cold-dark-matter clumps carry almost
  no evidence even for the oracle.
- We wrote predictions (P-1 to P-5) **before** any test on harder images, so they cannot be adjusted afterwards.

## The new simulator options, in plain words

- **pyHalo population** (`substructure_model: pyhalo_cdm`): instead of 25 heavy dots, a realistic swarm of
  dark-matter clumps whose number and masses follow cold dark matter, plus a thin *negative* sheet of mass that
  keeps the lens's total mass unchanged on average. That sheet removes the ring-size shortcut. pyHalo has no
  "seed" button, so we temporarily set numpy's global seed from the image's own seed and restore it afterwards.
- **Real galaxies** (`source_model: cosmos`): real Hubble images of galaxies as the background source, with every
  galaxy assigned to train, validation or test by a fingerprint of its ID (never shared). Each also has a smooth
  *twin* (`cosmos_twin`) whose size and ellipticity are measured on the same prepared galaxy image and whose
  brightness is the same: comparing the two isolates *real galaxies are lumpy* as one factor (audit P3 M2 fixed
  this; the first version took the size from a catalogue fit and was not a clean match).
- **Instrument settings** (`instrument_settings`): blur and noise taken from lenstronomy's published descriptions
  of Euclid and Hubble, not typed by us.

## Five questions

1. Why is the oracle S/N an *upper bound* on what any classifier can use?
2. What does it mean when a classifier is confident on images whose refit S/N is tiny?
3. Why does the pyHalo population include a negative mass sheet, and why does that matter for our study?
4. Why must a real galaxy never appear in both training and test images?
5. Why were the predictions written down before any harder test set existed?

<details>
<summary>Answers</summary>

1. It assumes the observer knows the lens and the source exactly; any real observer knows less, so can only use
   less of the signal.
2. Its confidence comes from something other than evidence of substructure that only substructure can explain:
   here, very likely the fixed lens mass (a shortcut). It would fail confidently when lens masses vary.
3. So that adding clumps does not change the lens's average total mass; otherwise "more mass = substructure"
   becomes a giveaway (the ring-size shortcut).
4. The model could memorise that galaxy's features, so test accuracy would overstate how it handles new
   galaxies (leakage, rule 4).
5. So that the test is honest: a prediction written after seeing results can always be made to fit.

</details>
