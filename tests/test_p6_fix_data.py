"""scripts/p6_fix_data.py (D-119): renders reproduce the fix-data hashes recorded before the tag."""

import numpy as np
import yaml

from conftest import REPO_ROOT, load_module
from lenser.results_io import read_results

fd = load_module("scripts/p6_fix_data.py", "p6_fix_data")
CFG = yaml.safe_load((REPO_ROOT / "configs/p4_fix_data_v1.yaml").read_text())


def test_set_specs_cover_the_registered_sets():
    s = fd.set_specs(CFG, ["dann_target", "val_shift"])
    assert s["dann_target"] == (2, 11000) and len(s) == 8
    assert all(v == (3, 3000) for k, v in s.items() if k.startswith("val_shift__"))


def test_first_images_reproduce_the_recorded_hashes(tmp_path):
    recorded = read_results(REPO_ROOT / "results/p4/fix_data_hashes_v1.json")["results"]["splits"]["val_shift__F2_noise_x2"]["hashes"]
    lcfg = fd._hash_module().ladder_like(CFG)
    r = fd.render_set(lcfg, "val_shift__F2_noise_x2", 3, 2, 2, 1, tmp_path / "parts", log=lambda *_: None)
    assert r["hashes"] == recorded[0:2] + recorded[3000:3002] + recorded[6000:6002]
    assert r["images"].dtype == np.float16 and list(r["labels"]) == [0, 0, 1, 1, 2, 2]
    assert list(r["source_galaxy"]) == [-1] * 6                     # analytic sources at R0-like settings
    again = fd.render_set(lcfg, "val_shift__F2_noise_x2", 3, 2, 2, 1, tmp_path / "parts", log=lambda *_: None)
    assert again["hashes"] == r["hashes"]                            # resumed from the saved blocks


def test_galaxy_ids_mark_analytic_sources():
    assert list(fd.galaxy_ids([{"source_galaxy": 7}, {}])) == [7, -1]


def test_check_galaxies_refuses_a_shared_galaxy():
    import pytest

    from lenser.hashing import LeakageError

    ok = fd.check_galaxies(np.array([1, 2, -1]), {"rung_a": {3, 4}, "rung_b": set(), "rung_c": {4, 5}})
    assert ok["n_target_galaxies"] == 2 and ok["n_sealed_galaxies"] == 3      # sealed rungs may share galaxies
    assert ok["sealed_sets_with_galaxies"] == {"rung_a": 2, "rung_c": 2}
    with pytest.raises(LeakageError):
        fd.check_galaxies(np.array([1, 3]), {"rung_a": {3, 4}})
