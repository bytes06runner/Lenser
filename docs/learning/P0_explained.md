# P0 explained: setting up the workshop before building anything

## What we did and why

P0 built no science. It built the **guard rails** that make every later number trustworthy,
the way a lab sets up calibrated scales and a logbook before running an experiment.

| Piece | What it does | Everyday analogy |
|---|---|---|
| `lenser/provenance.py` | Stamps every result with commit, seed, config, data version, library versions | Batch number and expiry date on a medicine bottle |
| `lenser/results_io.py` | The only way to save results; refuses uncommitted code (including a new, never-committed script) and NaN | A notary who will not stamp an unsigned document |
| `scripts/make_macros.py` | Turns committed results files into LaTeX commands so the paper never has typed numbers | Mail merge: the letter says `<name>`, the database fills it |
| `lenser/hashing.py` | Fingerprints images and fails if train and test share one | Checking two class lists for the same student |
| `lenser/seal.py` | Test sets stay locked until the plan is tagged and models are frozen and tagged after it; the seal itself is committed, so re-sealing a tampered set is caught | Exam paper in a sealed envelope, opened only after answer sheets are collected |
| `lenser/checkpoint.py` + Kaggle template | Long jobs save each finished chunk (stamped with config, seed, commit) and resume after a crash; `launch.py` runs `job.py` from the pinned commit | Bookmark in a long book |
| `scripts/verify_bib.py` | Every reference must resolve on arXiv or Crossref with a matching title | Phoning the library to confirm a book exists before citing it |
| `scripts/check_language.py` | Forbidden words fail; strong words need an audited claim ID | An editor with a red pen and a rule book |
| `tests/test_repo_hygiene.py` | Required files exist, handoff template intact, no AI-tool attribution in files or commits | A checklist taped to the door |
| `docs/HANDOFF*.md` | Shared memory between the two accounts | A shift-change logbook in a hospital |

Why so much ceremony before any physics? Because the paper's whole claim is about
**honesty** of models. If our own pipeline could leak test data or let a hand-typed number
slip in, a reviewer could dismiss everything. The guard rails are cheap now and expensive
to add later.

## 5 questions you should be able to answer

1. Why does `write_results` refuse to run when the code is uncommitted? Which untracked files count as "uncommitted" and which do not?
2. Why does the seal read `FROZEN_MANIFEST.json` from the git tag and not from the working folder?
3. What kind of leakage does a content hash catch, and what kind does it miss? What protects us against the second kind?
4. A Kaggle session dies after 7 of 10 chunks. What happens on the next run, and what do you have to attach for it to work?
5. You want to write "our ensemble outperforms the baseline" in the paper. What has to be true, and what must the line contain?

---

<details>
<summary>Answers (try first)</summary>

1. A result from uncommitted code has no commit hash that describes the code, so no one can reproduce it. Untracked files inside code folders (`src/`, `scripts/`, `kaggle/`, `configs/`, `notebooks/`) count, and so does the script that produced the result wherever it lives, because a new script that was never committed is exactly the code nobody can re-run. Untracked files elsewhere, such as the new results file being written, do not count: they are outputs, not code.
2. Anyone can edit a file in the working folder. If the check used that copy, you could retrain a model, update the manifest and pass. The tagged copy is part of history; changing it means deleting or moving the tag (`git tag -f`). That is still possible, which is why tags are pushed to GitHub at once and never moved. A check that compares local tags with GitHub's is planned for P4; until then it is a manual audit step.
3. It catches exact duplicates (same bytes). It misses near-duplicates (same lens, slightly different noise). Those are prevented by generating each split from disjoint random seeds and disjoint source galaxies, and the ID lists are also checked with `assert_disjoint`.
4. `job.py` copies the 7 finished chunk files (only those with the same stamp: config, seed, commit, uncommitted-edits fingerprint and dataset version) from the previous run's output and only computes the 3 missing ones. You must attach the previous run's output as an input (`kernel_sources` in `kernel-metadata.json`), because each Kaggle run starts with an empty working folder.
5. The comparison must be pre-registered and show non-overlapping 95% intervals or a significant paired test (McNemar / paired bootstrap), plus a verified novelty check. The audit must mark it PASS in `docs/claims.md`, and the line must carry `% claim:Cxxx` with that ID, or `check_language.py` fails the build.

</details>
