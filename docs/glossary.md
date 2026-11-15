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
