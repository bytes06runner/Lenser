# High-upside directions, tested for feasibility (2026-11-16, Account A)

Srijeet asked for a result that could matter widely. Nobody can promise that in advance; what
can be done honestly is to pick the direction with the largest possible pay-off, state it as claims
that could turn out false, and test them. Three directions were examined. Trials on the Mac are
described in words only (not committed results; scripts in `docs/research/exploratory/`).

| # | Direction | Novelty check (web + arXiv, 2026-11-16) | Feasibility trial | Verdict |
|---|---|---|---|---|
| A | **Shortcut audit:** do classifiers separate the classes with lensing-blind statistics (brightness, grey levels, ring size, radial profile)? | Not found for DeepLense data. | On the Kaggle copy, brightness, grey-level and ring-size statistics were at chance; only the radial profile carried a weak signal. | **Not supported on the Kaggle copy.** Keep as a pre-registered control on our simulator (hypotheses H2, H3), not as a headline. |
| B | **Calibration that uses known observing conditions** (temperature as a function of noise level and blur, which telescopes record). | Close ML precedents exist: calibrators fitted on perturbed validation data, sample-adaptive and cascaded temperatures. New for astronomy only. | Not run. | **Useful extra fix arm for P6**, incremental for ML. |
| C | **Physical information limit:** for every simulated image, compute how strongly the substructure changes the image relative to its noise for an observer who knows the lens and source (oracle signal-to-noise), and score the classifier's confidence and abstention against it. | Only partial precedents (detection accuracy versus noise or subhalo mass; sensitivity studies). No work found that scores a dark-matter classifier's confidence against a per-image information limit. | Our simulator gives it almost for free (same seed renders the lens with and without substructure). In the DeepLenseSim recipe as coded the oracle signal was very large for both classes; with the subhalo mass slope set to the value in DeepLenseSim's own docstring (the standard cold-dark-matter value, P2 finding H3) the cold-dark-matter signal fell below detection for most images, while the axion class was unchanged. | **Most promising. Proposed as the paper's centrepiece (D-034).** |

## Direction C as claims to verify (each could fail; all need committed scripts)

- **C1.** In the benchmark recipe as coded, substructure is far above the noise for an oracle, so
  the difficulty of the task is separating it from the unknown lens and source, not noise.
- **C2.** With a physically motivated subhalo population the cold-dark-matter class carries too
  little information in most images at this image quality; benchmark accuracy on that class depends
  on the recipe's heavy subhalos.
- **C3.** A trustworthy classifier's confidence should fall, and its abstention rise, as the oracle
  signal falls. Measure that curve for every model, before and after each fix.
- **C4.** Along every realism rung, report accuracy and calibration **as a function of oracle signal**,
  which separates "the information is gone" from "the model failed to use it".

## What must be done properly before any of this is claimed

1. A committed script `scripts/p3_oracle_snr.py` with a config, seeds registered in
   `configs/split_registry.yaml`, tests (the signal is zero for the no-substructure class; it grows with
   subhalo mass; it is unchanged by the noise seed), results in `results/p3/`.
2. Physics review of the noise model used for the variance (photon, background, the recipe's second
   Poisson draw) and of the subhalo population: the recipe fixes the number of subhalos, a real
   population with a steeper slope has many more light subhalos, so C2 must be tested with a properly
   normalised population (pyHalo) before it is stated. Point masses are also a crude stand-in.
3. The oracle is an upper bound: a real observer does not know the lens and source. A tighter
   reference (marginalising over them) is future work; say so.
4. A literature pass through the scripted search for sensitivity-function work (gravitational imaging,
   machine-learning sensitivity maps) so the claim is positioned correctly; no "first" wording (rule 6).
5. These analyses belong in the P4 pre-registration **before** any model is scored against them.

## Honest expectations

If C1-C4 hold, the paper stops being only "a stress test" and offers a physical yardstick for when a
lensing classifier *should* be unsure, plus evidence that a popular benchmark's cold-dark-matter class
is easy for an unphysical reason. That is a strong, unusual result for a workshop and a journal. It is
still a simulation study: it says nothing about real dark matter, and the wording rules (6, 12) stay.
