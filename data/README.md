# data/

Large files are not stored in git (see `.gitignore`). What is stored is their
checksums and licenses, in `docs/data_cards.md`.

- `data/raw/`    downloaded datasets (DeepLense Model I-IV etc.), untouched
- `data/cache/`  intermediate files that can be regenerated
- `data/sealed/` frozen test sets, one folder per shift-ladder rung, each with a
                 `SEAL.json` written by `lenser.seal.write_seal`. Evaluation code must go
                 through `lenser.seal.open_sealed_set`, which refuses unless the
                 pre-registration tag and frozen-model tag exist (CLAUDE.md rules 2-3).
