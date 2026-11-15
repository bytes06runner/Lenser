# Lenser

**Do dark-matter substructure classifiers know when they are wrong?**
A pre-registered, calibrated stress test of DeepLense-style classifiers under realistic observing shifts.

Status (2026-11-16): **P0-P2 closed; P3 baselines trained and audited** (gate verdict awaiting Srijeet, D-043); simulator upgrades (pyHalo populations, instrument settings, real COSMOS sources) and the information-limit tools built; pre-registration in DRAFT (`docs/preregistration.md`, not frozen). No model has been evaluated on any shifted test set. See `docs/HANDOFF.md` for the current state and `docs/master_plan.md` for the plan.

## What this project does

Neural networks trained on simulated strong-lensing images can classify dark-matter
substructure (no substructure / CDM subhalos / axion-like). They are usually trained and
tested on the same kind of clean simulation. This project:

1. reproduces a ResNet-18 and a small vision-transformer baseline;
2. evaluates the frozen models on a pre-registered "shift ladder" of increasingly realistic
   images (telescope blur and noise, real galaxy sources, line-of-sight halos);
3. measures accuracy, calibration (does 80% confidence mean right 80% of the time?) and
   accuracy with abstention on every rung;
4. tests whether common fixes that restore accuracy also restore honest confidence.

## Built on

[DeepLense](https://github.com/ML4SCI/DeepLense) (ML4SCI), [DeepLenseSim](https://github.com/mwt5345/DeepLenseSim),
lenstronomy and pyHalo. Licenses and attribution: `docs/data_cards.md`.

## Quick start

```bash
make setup   # Python 3.11 virtualenv via uv
make test
```

## Reproducibility rules

Every number comes from a committed script and results file, test sets are sealed until
models are frozen after a git-tagged pre-registration, and every citation is checked
against arXiv or Crossref. Full rules: `CLAUDE.md`.

## License

MIT for this repository's code (`LICENSE`). Reused data and code keep their own terms.
