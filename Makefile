# Lenser: every command a phase needs. Run `make help`.
# PY can be overridden (CI uses `make test PY=python`).
PY ?= .venv/bin/python
PYTHON_VERSION := 3.11
CLONE_DIR := .clean_clone

.PHONY: help setup test test-network paper macros verify-bib verify-bib-online check-language readme clean-clone-test clean

help:
	@echo "make setup             create .venv (Python $(PYTHON_VERSION), via uv) and install lenser[dev]"
	@echo "make test              run the test suite (creates .venv first if needed)"
	@echo "make test-network      also run tests that call arXiv/Crossref"
	@echo "make paper             macros -> language check -> bib check -> PDF (if LaTeX is installed)"
	@echo "make verify-bib-online check every reference against arXiv/Crossref"
	@echo "make readme            rebuild the README results section and figures from results files"
	@echo "make clean-clone-test  P0 gate: fresh clone of HEAD into $(CLONE_DIR)/, setup, test"

setup:
	uv venv --python $(PYTHON_VERSION) .venv
	uv pip install --python .venv/bin/python -e ".[dev]"

test:
	@command -v $(PY) >/dev/null 2>&1 || $(MAKE) setup
	$(PY) -m pytest -q

test-network:
	LENSER_NETWORK_TESTS=1 $(PY) -m pytest -q

macros:
	$(PY) scripts/make_macros.py --results results --out paper/generated_macros.tex

check-language:
	$(PY) scripts/check_language.py

readme:
	$(PY) scripts/make_readme.py

verify-bib:
	$(PY) scripts/verify_bib.py paper/refs.bib

verify-bib-online:
	$(PY) scripts/verify_bib.py paper/refs.bib --online

paper: macros check-language verify-bib
	@if command -v latexmk >/dev/null 2>&1; then \
		cd paper && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex; \
	else \
		echo "make paper: latexmk not installed; macros and checks done, PDF build skipped"; \
	fi

# Tests the committed state only: uncommitted edits are not in the clone.
clean-clone-test:
	rm -rf .clean_clone
	git clone -q "$(CURDIR)" .clean_clone
	$(MAKE) -C .clean_clone setup
	$(MAKE) -C .clean_clone test

clean:
	rm -rf .pytest_cache .clean_clone paper/generated_macros.tex
	rm -f paper/*.aux paper/*.log paper/*.fls paper/*.fdb_latexmk paper/*.out paper/*.bbl paper/*.blg

# ---- P1 literature evidence (network; run only when re-doing the search) ----
p1-search:
	$(PY) scripts/lit_search.py configs/p1_lit_search_v6.yaml results/p1/lit_search_v6.json
p1-fulltext:
	$(PY) scripts/fulltext_scan.py configs/p1_fulltext_scan_v2.yaml results/p1/fulltext_scan_v2.json
p1-report:
	$(PY) scripts/p1_report.py

# ---- P2 (network; needs the sim extra: uv pip install -e ".[dev,sim]") ----
p2-source-check:
	$(PY) scripts/p2_source_check.py configs/p2_source_check.yaml results/p2/source_check.json
p2-report:
	$(PY) scripts/p2_report.py
p2-timing:
	$(PY) scripts/p2_generate.py configs/p2_generate_timing_v1.yaml results/p2/generate_timing_v1.json
p2-inventory-kaggle:
	$(PY) -I scripts/p2_inventory.py configs/p2_inventory_kaggle_lumijek.yaml results/p2/inventory_kaggle_lumijek_deeplense.json
