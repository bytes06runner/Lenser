> Research note (agent-assisted, 2026-11-17). Links checked that day; no data downloaded. Its file comparisons were made with scratch scripts that are NOT in the repo, so nothing here is evidence until a committed script reproduces it (rule 1). Not citable (rule 5).

# DeepLense data availability: research note (2026-11-17, read-only)

All links checked 2026-11-17. Nothing was downloaded. The only data read was zip central directories, fetched with HTTP range requests (about 4 MB each), plus Kaggle file listings. Scripts: `scratchpad/scripts/`. None of this has passed rule 5 or an audit yet.

## 1. Model I-III files used by the published tables

**Official links are dead.** The DeepLenseSim Model I/II/III Drive file IDs (e.g. `1QMVLpqag6S9...`, `1rUAKLLS3p9j...`) return 404. The Saranga Mahanta README in ML4SCI/DeepLense `0f17e80` links the same IDs, and they are also 404. DeepLenseSim issues #5 and #6 ("Broken Links") have no new link.

**The source of the published Model I numbers.** `results/p3/published_baselines.json` takes them from `Transformers_Classification_DeepLense_Kartik_Sachdev`. Its `config/data_config.py` gives Model II/III the DeepLenseSim IDs. Model I uses a *different* Drive folder (`1m7QzSzXyE8u_QoYplN9dIe-X2pf1KXxt`, 404), with train_url = test_url. In `main.py` at HEAD, the reported "test" set is a `random_split` 25% of the train folder, made before `seed_everything`. So the published Model I accuracies may come from an unseeded hold-out of an unknown Model I folder, not from the 5,000-per-class DeepLenseSim test set. The code used at the time of the runs may have differed; this is unverified.

**Best surviving candidate: Kaggle mirrors by `saranga7`** (uploaded 2022-06-03 to 06-17; Kaggle licence "Unknown"; no description):
- `kaggle.com/datasets/saranga7/gsocml4scimodel1`: 2,077,966,123 bytes. Test set `.../gsocml4scimodel1test`: 356,362,799 bytes.
- `.../gsocml4scimodel2` (2.85 GB) and `.../gsocml4scimodel2test` (479 MB).
- `.../gsocml4scimodel3` (2.85 GB) and `.../gsocml4scimodel3test` (478 MB).
- Evidence that these are what upstream used: Saranga's upstream notebooks read `../input/gsocml4scimodel1/Model_I/*/*` and `../input/gsocml4scimodel1test/Model_I_test/*/*`. Also, the GitHub user `Saranga7` is Saranga Mahanta (the Kaggle-to-GitHub identity is inferred from the handle).
- Listed contents: `Model_I_test` has 5,000 each of axion/cdm/no_sub. `Model_II_test` has 5,000 per class. Both match the DeepLenseSim README. Train counts were not listed (Kaggle rate limit, HTTP 429).
- File sizes: cdm/no_sub are 180,128 B (150×150 float64). Axion files are 180,463 B, consistent with an object array holding image + axion mass. **Axion files likely need `allow_pickle=True`**, so open them only in an isolated Kaggle kernel.
- Unproven: (a) that these are byte-identical to the DeepLenseSim Drive files, since no checksums were ever published; (b) that Kartik's Model I folder is the same data.

**Model IV:** no links anywhere (README links are empty).

## 2. Common Test I and other copies

- **Official ML4SCI link found.** The GSoC 2024/2025/2026 test documents (`docs.google.com/document/d/10APh49fvayGoSftzO4fGXs2HP3uvYSzG-fSrq4xHL1w`, 2026) link the dataset as a Drive chip: `drive.google.com/file/d/1ZEyNMEO43u3qhJAwJeBZxFBEYc_pVYZQ`, `dataset.zip`, 1,127,280,374 B, live. The test document says the images are "normalized using min-max normalization". No licence is stated.
- **Our Kaggle copy matches it.** All 37,500 `.npy` entries in that official zip match our local `lumijek/deeplense` copy by name, size and CRC32. This is strong evidence of provenance: same content as the ML4SCI release, though not a SHA-256 proof. Hugging Face `nelm/gsoc-2026-deeplense-dataset` has the same byte size and the same CRCs.
- **Possible link to a paper (unverified).** The counts and size (10,000/2,500 per class, 150×150) equal the domain-adaptation paper's sets (arXiv:2112.12121: "10, 000 images per class", simulated with PyAutoLens, SNR about 20, Airy PSF). It is not shown that Common Test I *is* that paper's source set.
- **Correction to the data card.** `amankumar2002/ml4sci-test-1` (2023-03-11, same archive size) is older than `lumijek` (2024-02). Many other same-size mirrors exist.
- **Tests VII/IX `Dataset.zip`** (`1znqUeFzYz-DeAE3dYXD17qoMPK82Whji`, 2.89 GB, live): no_sub/cdm/axion classes. arXiv:2512.06642 describes it as 64×64 with 29,449/29,759/29,896 files. Its simulator settings are undocumented; it may be Model II-like, but that is a guess.
- **Other hosts.** Zenodo has no DeepLense record. Hugging Face `lumijek/deeplense-diffusion` contains only a README.

## 3. Real lens images (access only)

- **Euclid Q1 lens catalogue:** Zenodo DOI 10.5281/zenodo.15003116 (record 15025832), CC-BY-4.0. It holds a catalogue CSV (422 kB), `lens.zip` (3.05 GB) and modelling tables. Paper: arXiv:2503.15324. Pixel data are on IRSA (`irsa.ipac.caltech.edu/data/Euclid/docs/overview_q1.html`; SIA/TAP/astroquery), with a required ESA acknowledgement sentence.
- **SLACS/BELLS:** HST images via the MAST Portal. The MAST data-use page says data are CC0 but asks to "acknowledge the originating mission". No SLACS/BELLS high-level science product was found (`archive.stsci.edu/hlsp/slacs` and `/bells` are 404). Sample paper: arXiv:0805.1931.
- **ML4SCI real-data tests:** `real_hst.zip` (`1aafE2nDp7S6j59sZcBIzP3FnQxVCmHCx`, 80.5 MB, HST lenses/non-lenses, no licence). `lens-finding-test.zip` (`1doUhVoq1-c9pamZVLpvjW1YRDMkKO1Q5`, 2.11 GB, 3×64×64; source survey not stated).

## 4. Verdicts

| Candidate | (i) test the P3 ViT gap | (ii) external replication | Notes |
|---|---|---|---|
| saranga7 Model I train/test (Kaggle) | **Partly** | yes | Best available stand-in for DeepLenseSim Model I. Cannot prove it is Kartik's Model I or the exact published split. Needs Srijeet's approval, about 2.4 GB, a pickle sandbox, and licence unknown (EMAIL-002 c). |
| saranga7 Model II/III | no | yes (Euclid/HST-like rungs) | Same caveats. Note DeepLenseSim PR #9 (noise not added). |
| Official Common Test I Drive file | no | already used | Upgrades the provenance of our copy; record in the data card via a committed script. |
| Tests VII/IX Dataset.zip (64×64) | no | weak | Simulator settings unknown. |
| Euclid Q1 / SLACS / ML4SCI real sets | no | no (label-free look only) | Euclid Q1 is CC-BY-4.0; MAST is CC0 with acknowledgement; ML4SCI sets have no stated terms. |
| Zenodo / Hugging Face | no | no | No other copies found. |

Even with the saranga7 files, the P3 comparison stays approximate. The published runs used an unseeded 25% hold-out drawn from an unknown Model I folder.
