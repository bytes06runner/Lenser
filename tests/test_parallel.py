"""Tests for lenser.parallel (D-045)."""

import importlib.util
import os

import pytest

from lenser import parallel


def test_prewarm_creates_colossus_cache_dirs(tmp_path, monkeypatch):
    if importlib.util.find_spec("colossus") is None:
        assert parallel.prewarm_caches() == []
        return
    from colossus import settings

    monkeypatch.setattr(settings, "BASE_DIR", str(tmp_path))
    made = parallel.prewarm_caches()
    assert made and all(os.path.isdir(d) for d in made)
    assert parallel.prewarm_caches()           # idempotent: a second call does not fail


@pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("pyHalo", "colossus", "mcfit", "lenstronomy")),
                    reason="needs the halo extra")
def test_parallel_pyhalo_workers_start_with_an_empty_cache(tmp_path, monkeypatch):
    """Reproduce the Kaggle crash condition: fresh HOME, several workers drawing pyHalo realizations at once."""
    import dataclasses

    from lenser.data import generate_sim_split
    from lenser.sim.deeplense_like import SimSettings

    monkeypatch.setenv("HOME", str(tmp_path))       # colossus puts its cache under the home folder
    s = dataclasses.replace(SimSettings(), num_pix=24, pix_scale=0.3, substructure_model="pyhalo_cdm",
                            pyhalo_log_mlow=8.5, vortex_n=5).to_dict()
    X, y, h = generate_sim_split(s, 1, 0, 3, workers=3, block=1)
    assert len(X) == 9


def test_cache_module_names_are_discovered_from_colossus():
    if importlib.util.find_spec("colossus") is None:
        assert parallel.colossus_cache_modules() == []
        return
    names = parallel.colossus_cache_modules()
    assert "cosmology" in names and "halo.concentration" in names
