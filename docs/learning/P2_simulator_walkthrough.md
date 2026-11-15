# Walkthrough: `src/lenser/sim/deeplense_like.py` and `scripts/p2_generate.py`

For Srijeet: read this next to the code. After reading you should be able to answer the questions at the
end without looking. The physics is in `docs/learning/P2_math_primer.md`; this note explains the *code*.

## What the module is for

It makes DeepLense-style images the way DeepLenseSim's Model I does, but with three things DeepLenseSim does not
have: **seeds** (any image can be re-made), **switches** (every hard-coded number is a setting), and **paired
draws** (switching one setting leaves everything else about the image unchanged). Those three things are what a
pre-registered, factor-by-factor shift ladder needs.

## The pieces, top to bottom

1. **`SimSettings`** (a frozen dataclass): one field per setting. *Frozen* means it cannot be changed after
   creation, so a simulator cannot silently drift. Defaults are DeepLenseSim's values (a test checks them).
   `from_dict` builds settings from a YAML config and **refuses unknown keys** (a typo such as `num_pixels` would
   otherwise be ignored). It also converts YAML's `1.0e12`-as-string problem into a float.
2. **`PRESETS`**: named settings. `deeplensesim_model_I` reproduces the original code *including* its quirks;
   `model_I_corrected` fixes three of them (textbook Einstein radius, one noise draw, Poisson subhalo count).
   A test checks that the two presets differ in exactly those three fields.
3. **`image_seed(base_seed, split_id, class_id, index)`**: returns numpy's `SeedSequence` for one image. The
   *spawn key* `(split_id, class_id, index)` makes streams for different keys statistically independent, and
   different `split_id`s can never collide. That is our **leakage guarantee by construction** (rule 4); the
   content-hash check in `p2_generate.py` is the second, independent guard.
4. **`component_rng(seed, component)`**: one child stream per ingredient (source, exposure, macro lens,
   substructure, knots, noise). Example: turn noise off, and the source position, lens and subhalos stay
   *identical*, because they never shared a stream with the noise. A test checks exactly this.
5. **`sample_power_law`**: the inverse-CDF sampler for subhalo masses (primer 3.1). A test checks it against
   the analytic median and against the copy in `p2_source_check.py`.
6. **`DeepLenseLikeSimulator.__init__`**: computes the distance factor once, so
   `theta_e(M) = coefficient × sqrt(M)`. The `einstein_radius_convention` switch picks DeepLenseSim's
   luminosity-distance formula or the textbook one. A test checks both against the source-check results.
   It also builds the pixel grid and the PSF once.
7. **`_macro`, `_cdm`, `_axion`, `_source`**: the four ingredients, each copying DeepLenseSim's recipe
   (same parameter values, same `(sin, cos)` order for subhalo positions, same vortex formula). The macro model
   always draws its five random numbers, even when the spreads are zero, so the stream stays the same either way.
8. **`simulate(label, seed)`**: puts the ingredients into lenstronomy's `ImageModel`, gets the noiseless image
   (`flux`), then adds noise exactly as DeepLenseSim does: photon noise in lenstronomy's Gaussian approximation,
   Gaussian background, multiply by exposure time, and (if `double_poisson`) a second Poisson draw. It returns
   the image as float32 counts, and a dictionary of every random value drawn (so each image's ingredients are on record).

## `scripts/p2_generate.py`

Reads a config (preset, overrides, base seed, splits with distinct `split_id`s, images per class), loops over
split → class → index, saves images in `.npy` shards and one `params.jsonl` line per image, then:
checks no image appears in two splits (`assert_disjoint` on content hashes), hashes every file, records pixel
statistics and timing, and writes a results file with provenance. It refuses to write into a non-empty folder,
so generated data is never silently overwritten.

## Guards added after the P2 audit

- **Split registry** (`configs/split_registry.yaml`, checked by `check_registry` in `p2_generate.py`): every
  `(base_seed, split_id)` the generator uses must be listed, with its dataset, split and role. A seed pair may
  appear twice only when a **test** split is declared as *paired with* another test split (same lenses, one factor
  switched: how shift rungs will be made). A training or validation seed pair can never be reused, because a test
  image drawn from it would share its lens and subhalos with a training image even though its pixels (and so its
  hash) differ. The registry is append-only, and a test checks that against git history.
- **No overwriting:** the P2 scripts refuse to write a results file that already exists. A re-run needs a new
  config and a new results path.
- **Golden-value test:** three tiny noiseless images must keep the same pixel sums to 1e-5. If a package update
  changes the images, the test fails, and the change needs a decision entry.

## A pairing caveat

Pairing holds per ingredient stream. Inside the substructure stream, the *number* of subhalos decides how many
random numbers come before the positions. So switching `n_sub_poisson` (or changing `n_sub`) changes the subhalo
masses and positions, not just their count. Switches that leave the substructure stream untouched (noise, PSF,
pixels, lens-shape spreads, source knots) keep perfect pairing.

## Honest limits

- It reproduces DeepLenseSim **Model I**. Euclid-like and HST-like presets (Models II/III) are not written yet;
  when they are, they get their own presets and tests.
- Pixel values will not match DeepLenseSim's files bit for bit: different lenstronomy version, different random
  numbers. What matches is the *recipe* (distributions and settings).
- Subhalos are point masses, as in DeepLenseSim. Extended (NFW) subhalos and line-of-sight halos need pyHalo (rung R3).

## Questions

1. Why does `_macro` draw its random numbers even when every spread is zero?
2. Two images have the same `(base_seed, class_id, index)` but `split_id` 0 and 1. Can they be identical?
3. What would go wrong if `from_dict` silently ignored unknown keys?
4. Why can't we compare our images pixel-by-pixel with the published Model I files?
5. Which three fields differ between the two presets, and what does each fix?

<details>
<summary>Answers</summary>

1. So that the macro stream (and so the lens) is the same whether or not a spread is switched on; otherwise a
   shift rung that adds lens-shape diversity would also change the lens mass draw order and lose the pairing.
2. Not by construction: different spawn keys give independent streams. The generator also checks content hashes.
3. A typo in a config would run with the default value, and the results file would claim a setting that was never used.
4. The official files cannot be downloaded, the original code set no seed, and the lenstronomy version differs.
5. `einstein_radius_convention` (textbook distances), `double_poisson` (a single noise draw), `n_sub_poisson`
   (the subhalo count varies as DeepLenseSim intended).

</details>
