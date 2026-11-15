# data/

Large files are not stored in git (see `.gitignore`). What is stored is their
checksums and licenses, in `docs/data_cards.md`.

- `data/raw/`    downloaded datasets (DeepLense Model I-IV etc.), untouched
- `data/cache/`  intermediate files that can be regenerated
- `data/sealed/` frozen test sets, one folder per shift-ladder rung. Each has a `SEAL.json`
                 (file hashes) written by `lenser.seal.write_seal`. **`SEAL.json` is committed**
                 (the data files are not) and must be committed at or before the `prereg-v1` tag.
                 Evaluation code must go through `lenser.seal.open_sealed_set`, which refuses
                 unless the tags exist in order, the models match the frozen manifest, the files
                 match `SEAL.json`, and `SEAL.json` matches its copy at `prereg-v1`
                 (CLAUDE.md rules 2-3). Finder `.DS_Store` files are ignored.
