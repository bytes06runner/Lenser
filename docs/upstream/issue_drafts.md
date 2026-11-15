# Upstream issue drafts (reproducibility problems)

Format required by the upstream README: project path, commit hash, environment, minimal
command, complete error. One section per problem. Never opened by the assistant.

## Template

```
### ISSUE-NNN: <one-line title>
Status: DRAFT - not sent
Found on (IST): <date>  | while: <which phase / which script of ours>

**Project path:** <exact top-level folder, e.g. DeepLense_Classification_Transformers_Archil_Srivastava/>
**Upstream commit hash:** <full 40-char hash of ML4SCI/DeepLense we checked out>
**Environment:** OS, Python version, key package versions (torch, numpy, lenstronomy...), CPU/GPU, Kaggle or local
**Minimal command:**
    <exact shell commands, from a fresh clone, that reproduce the problem>
**Complete error message:**
    <full traceback, not trimmed>
**Expected vs observed:** <one or two lines>
**What we tried:** <workarounds, if any; do not propose a broad cleanup>
**Contributor listed for this folder:** <@handle from the upstream project index>  (tag only in a PR, never the whole group)
```

## Drafts

_See below._

### ISSUE-001 (DeepLenseSim, not ML4SCI/DeepLense): findings while reading the simulator
Status: DRAFT - not sent. **Probably do not send:** the two blocking problems are already reported upstream
(DeepLenseSim issue #5: dead dataset links and import errors; PR #9: missing noise in `simple_sim_2`). The other
items are scientific notes, not crashes. Better raised in EMAIL-002 as questions than as an issue.
Found on (IST): 2026-11-15 | while: P2, `scripts/p2_source_check.py`

**Project path:** github.com/mwt5345/DeepLenseSim (`deeplense/lens.py`, `Model_*/sim_*.py`)
**Upstream commit hash:** a0c01910820a1c30593c56e728c7fdb3ac3701b4
**Environment:** macOS (Apple silicon), Python 3.11, read-only inspection (code not run); lenstronomy 1.14.3 installed for our own notebook
**Minimal command:**
    python scripts/p2_source_check.py configs/p2_source_check.yaml results/p2/source_check.json
**Complete error message:** none (static checks). Line numbers: `docs/generated/P2_evidence.md` section 2.
**Expected vs observed:** see `docs/research/P2_findings.md` section 2 (noise not added in Models II/III; no HST
branch for Model III; fixed subhalo count; slope −0.9 in code vs −1.9 in docstring; Einstein radius from luminosity
distances; Model IV train/val share source galaxies).
**What we tried:** nothing upstream; our own simulator will expose each item as a documented switch.
**Contributor listed for this folder:** DeepLenseSim author (repo owner); not part of the ML4SCI/DeepLense folder index.
