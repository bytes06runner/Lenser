# HANDOFF
Updated: 2026-11-15 15:31 IST | Account: B | Phase: P2 (in progress; part 1 done, data strategy awaiting Srijeet) | Last commit: 7aa9bdd (handoff commit follows)

## Done this session
- Start-of-session protocol; P2 started on Srijeet's chat instruction (recorded in D-019).
- Wide research pass: upstream ML4SCI/DeepLense still at `0f17e80` (no new commits); no 2026 paper closes our gap (novelty verdict unchanged); DeepLenseSim code read at `a0c0191`.
- **Key findings** (`docs/research/P2_findings.md`, numbers in `docs/generated/P2_evidence.md`): all official Model I-III download links return 404; DeepLenseSim as coded adds no noise to Models II/III, has no HST branch for Model III, fixes the subhalo count and the lens shape, uses slope −0.9 (docstring −1.9), computes the Einstein radius with luminosity distances, sets no seed; Model IV shares source galaxies between train and val; ML4SCI/DeepLense has no licence (do not copy its code). Hypotheses H1-H4 (incl. a possible ring-size shortcut) listed as P4 rung candidates, not results.
- New: `scripts/p2_source_check.py` + `configs/p2_source_check.yaml` → `results/p2/source_check.json`; `scripts/p2_report.py` → `docs/generated/P2_evidence.md` (staleness test); `sim` extra (lenstronomy==1.14.3, D-020); `notebooks/P2_lenstronomy_tour.ipynb` (11 images, one setting at a time, executed, seeded); `docs/learning/P2_math_primer.md`, `docs/learning/P2_explained.md`; data cards filled (Model I-IV INCOMPLETE); glossary P2 terms; D-019..D-023; EMAIL-002 and ISSUE-001 drafts (not sent).

## In progress (exact files/functions, what is half-finished)
- P2 data part blocked on D-021 (data strategy). Nothing half-written in code.
- Planned next code (after Srijeet's choice): `src/lenser/sim/` seeded DeepLenseSim-compatible simulator (Model I recipe by default; switches for noise, PSF, pixel scale, macro-model diversity, subhalo slope/count, main-halo mass spread, source complexity), a committed timing run, then a data-generation config + Kaggle CPU estimate.

## Next 3 steps (concrete commands)
1. Srijeet: read `docs/research/P2_findings.md` and `docs/learning/P2_explained.md`, open the notebook; choose D-021 options (1) own simulator, (2) Kaggle mirror download (state OK for ~1.2 GB), (3) send EMAIL-002.
2. If (1): implement `src/lenser/sim/` with tests (pixel-exact regression on tiny seeded images), `scripts/p2_time_sim.py` timing run (commit before running), then `configs/p2_generate_model1like.yaml`.
3. If (2): `uvx --with six kaggle datasets download <ref>` into `data/raw/` (gitignored), checksum with `lenser.hashing.file_sha256` via a committed script, compare two mirrors, fill the data card.

## Open questions for Srijeet
1. D-021 data strategy (options 1/2/3, combinable) and the proposed P2 gate amendment.
2. Was the chat instruction meant as P1 approval (D-019)?
3. Send EMAIL-002 (data links) now, maybe merged with EMAIL-001?
4. Kaggle access to the private repo: read-only fine-grained GitHub token as Kaggle Secret `GITHUB_TOKEN`? (carried)
5. NASA ADS token? LaTeX before P7? (carried)

## Kaggle jobs (name, status, where outputs go)
- None run. Kaggle CLI works locally via `uvx --with six kaggle` (credentials in `~/.kaggle`, never in the repo). P2 simulation is CPU work; no GPU job planned until P3 training (estimate first, rule 9).

## Verification status (last audit file, PASS/FAIL items outstanding)
- P0 and P1 audits as before (`docs/audits/P1_audit.md`, `P1_recheck.md`).
- P2: no audit yet (phase not finished). The P2 independent reviewer must re-run `make p2-source-check` (links may have changed; if so, a new dated results file, not an edit) and check the findings against the evidence page.
- `make clean-clone-test` at `7aa9bdd`: 163 passed, 2 skipped (network test; astropy test skipped without the `sim` extra).

## Risks / things the next session must not forget
- Commit identity `bytes06runner <cybrobasics@gmail.com>`; no trailers or tool names (hygiene test).
- Never type a number from the notebook or the findings into docs or the paper; P2 numbers live in `docs/generated/P2_evidence.md`.
- H1-H4 are hypotheses. Do not state them as results anywhere, including emails.
- Do not copy code from ML4SCI/DeepLense (no licence). DeepLenseSim is MIT: keep its notice if any code is reused.
- PyYAML reads `1.0e12` as a string: write `1.0e+12` in configs.
- Never edit `configs/p2_source_check.yaml` after its committed run; make `_v2`.
- Carried: re-run the novelty search before submission; tag-check script in P4; `oriordan2023` multipole rung candidate.

## Resume commands
```
git pull
git config user.name bytes06runner && git config user.email cybrobasics@gmail.com
make setup && uv pip install --python .venv/bin/python -e ".[dev,lit,sim]"
make test
make clean-clone-test
.venv/bin/python scripts/p2_report.py --check
```
