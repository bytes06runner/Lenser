"""WP3 (D-059): the sealed shift ladder. A tiny ladder (small images, few per class) is generated, resumed, sealed
and tampered with; pairing across rungs is checked image by image."""

import importlib.util
import json

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module

halo_needed = pytest.mark.skipif(
    not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy", "pyHalo", "colossus", "mcfit")),
    reason="needs the sim and halo extras")

TINY = {"name": "tinyladder", "preset": "deeplensesim_model_I",
        "overrides": {"num_pix": 40, "pix_scale": 0.15, "n_sub": 5, "vortex_n": 10},
        "base_seed": 99, "split": "test", "split_id": 0, "n_per_class": 4, "block": 2,
        "timing": {"split": "design", "split_id": 1, "n_per_class": 1},
        "information": {"all_images": ["R0"], "first_n_per_class": 1, "nuisance_image_source": [], "los_samples": 16,
                        "refit_max_nfev": 3},
        "budget": {"generation_cpu_hours": 1, "information_cpu_hours": 1, "disk_gb": 1},
        "rungs": {"R0": {}, "F1_psf": {"psf_fwhm": 0.3},
                  "F5_pyhalo": {"substructure_model": "pyhalo_cdm", "pyhalo_log_mlow": 9.0},
                  "F7_euclid": {"instrument": "euclid_vis"}}}


def _registry(cfg):
    reg = [{"base_seed": cfg["base_seed"], "split_id": cfg["split_id"], "dataset": f"{cfg['name']}_R0",
            "split": "test", "role": "test"}]
    reg += [{"base_seed": cfg["base_seed"], "split_id": cfg["split_id"], "dataset": f"{cfg['name']}_{r}",
             "split": "test", "role": "test", "pairs_with": f"{cfg['name']}_R0/test"} for r in cfg["rungs"] if r != "R0"]
    reg.append({"base_seed": cfg["base_seed"], "split_id": cfg["timing"]["split_id"],
                "dataset": f"{cfg['name']}_timing", "split": "design", "role": "sanity"})
    return reg


@pytest.fixture
def tiny(tmp_path):
    p = tmp_path / "ladder.yaml"
    p.write_text(yaml.safe_dump(TINY))
    return p


def test_real_ladder_config_is_valid_and_registered():
    from lenser import ladder as L

    cfg = L.load_ladder(REPO_ROOT / "configs/p4_ladder_v1.yaml")
    assert "R0" in cfg["rungs"] and len(cfg["rungs"]) == 21
    pre = (REPO_ROOT / "docs/preregistration.md").read_text()
    for r in ("F1", "F2", "F3", "F4", "F5", "F6", "F7", "R4a", "R4b"):
        assert any(name.startswith(r) for name in cfg["rungs"]) and r in pre


def test_registration_is_enforced(tiny):
    from lenser import ladder as L

    reg = _registry(TINY)
    L.load_ladder(tiny, registry=reg)
    with pytest.raises(SystemExit):                                   # a rung that is not registered
        L.load_ladder(tiny, registry=[e for e in reg if e["dataset"] != "tinyladder_F1_psf"])
    unpaired = [dict(e, pairs_with=None) if e["dataset"] == "tinyladder_F1_psf" else e for e in reg]
    for e in unpaired:
        if e.get("pairs_with") is None:
            e.pop("pairs_with", None)
    with pytest.raises((ValueError, SystemExit)):                     # registered, but not as a pairing of R0
        L.load_ladder(tiny, registry=unpaired)


@halo_needed
def test_generate_resume_pairing_seal_and_tamper(tiny, tmp_path):
    from lenser import ladder as L
    from lenser.seal import SealError, verify_seal

    script = load_module("scripts/p4_ladder.py", "p4_ladder_tiny")
    cfg = L.load_ladder(tiny, registry=_registry(TINY))
    out, res = tmp_path / "sealed", tmp_path / "results"
    for r in cfg["rungs"]:
        script.generate(cfg, r, 2, out, res, allow_dirty=True)
    d0 = out / "tinyladder__R0"
    files = sorted(p.name for p in d0.iterdir())
    assert len([f for f in files if f.endswith(".npy")]) == 3 * 2           # 3 classes x 2 blocks
    x = np.load(d0 / "images_cdm_000000.npy")
    assert x.dtype == np.float16 and x.shape == (2, 40, 40) and float(x.min()) == 0.0 and float(x.max()) == 1.0
    # instrument rung: rendered on the Euclid grid, stored on the R0 grid
    xe = np.load(out / "tinyladder__F7_euclid" / "images_cdm_000000.npy")
    assert xe.shape == (2, 40, 40)

    def side(rung, label, start=0):
        return json.loads((out / f"tinyladder__{rung}" / f"block_{label}_{start:06d}.json").read_text())

    # pairing: the same lenses on every rung; classes the factor does not touch are bit-identical (re-use)
    for label in ("no_sub", "cdm", "axion"):
        a, b = side("R0", label), side("F1_psf", label)
        assert [m["theta_E"] for m in a["meta"]] == [m["theta_E"] for m in b["meta"]]
        assert [m["source_x"] for m in a["meta"]] == [m["source_x"] for m in b["meta"]]
        assert a["hashes"] != b["hashes"]                                   # the blur changed the images
    for label in ("no_sub", "axion"):
        assert side("R0", label)["hashes"] == side("F5_pyhalo", label)["hashes"]
    assert side("R0", "cdm")["hashes"] != side("F5_pyhalo", "cdm")["hashes"]
    # results file
    rec = json.loads((res / "tinyladder__R0.json").read_text())
    assert rec["results"]["classes"]["cdm"]["n"] == 4 and rec["results"]["classes"]["cdm"]["n_distinct_images"] == 4
    # resume: a deleted block is the only one re-rendered, and it comes back identical
    before = (d0 / "images_axion_000002.npy").read_bytes()
    (d0 / "images_axion_000002.npy").unlink()
    (res / "tinyladder__R0.json").unlink()
    script.generate(cfg, "R0", 2, out, res, allow_dirty=True)
    assert (d0 / "images_axion_000002.npy").read_bytes() == before
    # seal, then any change is caught
    script.seal(cfg, "R0", out)
    verify_seal(d0)
    with pytest.raises(SystemExit):
        script.generate(cfg, "R0", 2, out, res, allow_dirty=True)          # sealed sets are never regenerated
    raw = bytearray((d0 / "images_cdm_000002.npy").read_bytes())
    raw[-1] ^= 1
    (d0 / "images_cdm_000002.npy").write_bytes(bytes(raw))
    with pytest.raises(SealError):
        verify_seal(d0)


@halo_needed
def test_seal_refuses_incomplete_or_mixed_sets(tiny, tmp_path):
    from lenser import ladder as L

    script = load_module("scripts/p4_ladder.py", "p4_ladder_tiny2")
    cfg = L.load_ladder(tiny, registry=_registry(TINY))
    out, res = tmp_path / "sealed", tmp_path / "results"
    script.generate(cfg, "F1_psf", 2, out, res, allow_dirty=True)
    d = out / "tinyladder__F1_psf"
    (d / "images_no_sub_000002.npy").unlink()
    with pytest.raises(SystemExit):
        script.seal(cfg, "F1_psf", out)                                     # incomplete
    script.generate(cfg, "F1_psf", 2, out, tmp_path / "res2", allow_dirty=True)
    sc = d / "block_cdm_000000.json"
    doc = json.loads(sc.read_text())
    doc["stamp"]["code"] = "other"
    sc.write_text(json.dumps(doc))
    with pytest.raises(SystemExit):
        script.seal(cfg, "F1_psf", out)                                     # blocks from different code
    with pytest.raises(SystemExit):
        script.generate(cfg, "F1_psf", 2, out, tmp_path / "res3", allow_dirty=True)   # never mixed into one set


def test_blocks_cover_every_image_once():
    from lenser import ladder as L

    b = L.blocks(10, 4, 3)
    assert b == [(c, s, min(s + 4, 10)) for c in range(3) for s in (0, 4, 8)]
    assert sum(stop - start for _, start, stop in b) == 30
