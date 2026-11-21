"""WP3 (D-059): the sealed shift ladder. A tiny ladder (small images, few per class) is generated, resumed, sealed
and tampered with; pairing across rungs is checked image by image."""

import importlib.util
import json

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module, sim_extra

halo_needed = pytest.mark.skipif(
    not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy", "pyHalo", "colossus", "mcfit")),
    reason="needs the sim and halo extras")

TINY = {"name": "tinyladder", "preset": "deeplensesim_model_I",
        "overrides": {"num_pix": 40, "pix_scale": 0.15, "n_sub": 5, "vortex_n": 10},
        "base_seed": 99, "split": "test", "split_id": 0, "n_per_class": 4, "block": 2,
        "timing": {"split": "design", "split_id": 1, "n_per_class": 1, "information_n": 1},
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


def _mark_dirty(results_file):
    """Stand-in for a generation run from uncommitted code (independent of the state of the tree running the tests)."""
    doc = json.loads(results_file.read_text())
    doc["provenance"]["git_dirty"] = True
    results_file.write_text(json.dumps(doc))


def _mark_clean(results_file):
    """Stand-in for a generation run from committed code (tests run in a working tree that may be dirty)."""
    doc = json.loads(results_file.read_text())
    doc["provenance"]["git_dirty"] = False
    doc["provenance"]["entry_point"].update(clean=True, tracked=True)
    results_file.write_text(json.dumps(doc))


@pytest.fixture
def tiny(tmp_path):
    p = tmp_path / "ladder.yaml"
    p.write_text(yaml.safe_dump(TINY))
    return p


@sim_extra
def test_real_ladder_config_is_valid_and_registered():
    from lenser import ladder as L

    cfg = L.load_ladder(REPO_ROOT / "configs/p4_ladder_v1.yaml")
    assert "R0" in cfg["rungs"] and len(cfg["rungs"]) == 21
    pre = (REPO_ROOT / "docs/preregistration.md").read_text()
    for r in ("F1", "F2", "F3", "F4", "F5", "F6", "F7", "R4a", "R4b"):
        assert any(name.startswith(r) for name in cfg["rungs"]) and r in pre


@sim_extra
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
    # seal (from a clean generation run), then any change is caught
    _mark_clean(res / "tinyladder__R0.json")
    script.seal(cfg, "R0", out, res)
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
        script.seal(cfg, "F1_psf", out, res)                                # incomplete
    res2 = tmp_path / "res2"
    script.generate(cfg, "F1_psf", 2, out, res2, allow_dirty=True)
    rf = res2 / "tinyladder__F1_psf.json"
    _mark_dirty(rf)                       # set explicitly: the tree running the tests may itself be clean (audit F1)
    with pytest.raises(SystemExit):
        script.seal(cfg, "F1_psf", out, res2)                               # generated from uncommitted code
    _mark_clean(rf)
    (d / "images_no_sub_009999.npy").write_bytes(b"stale")
    with pytest.raises(SystemExit):
        script.seal(cfg, "F1_psf", out, res2)                               # a stray file in the folder
    (d / "images_no_sub_009999.npy").unlink()
    edited = dict(cfg, rungs=dict(cfg["rungs"], F1_psf={"psf_fwhm": 0.35}))
    with pytest.raises(SystemExit):
        script.seal(edited, "F1_psf", out, res2)                            # config edited after generation
    looser = dict(cfg, information=dict(cfg["information"], los_samples=32), budget={**cfg["budget"], "disk_gb": 9})
    script.seal(looser, "F1_psf", out, res2)                                # information/budget edits are harmless
    (d / "SEAL.json").unlink()
    sc = d / "block_cdm_000000.json"
    doc = json.loads(sc.read_text())
    doc["stamp"]["code"] = "other"
    sc.write_text(json.dumps(doc))
    with pytest.raises(SystemExit):
        script.seal(cfg, "F1_psf", out, res2)                               # blocks from different code
    with pytest.raises(SystemExit):
        script.generate(cfg, "F1_psf", 2, out, tmp_path / "res3", allow_dirty=True)   # never mixed into one set


def test_blocks_cover_every_image_once():
    from lenser import ladder as L

    b = L.blocks(10, 4, 3)
    assert b == [(c, s, min(s + 4, 10)) for c in range(3) for s in (0, 4, 8)]
    assert sum(stop - start for _, start, stop in b) == 30


@sim_extra
def test_generate_refuses_a_dirty_tree_without_the_flag(tiny, tmp_path, monkeypatch):
    from lenser import ladder as L
    from lenser import provenance

    script = load_module("scripts/p4_ladder.py", "p4_ladder_dirty")
    cfg = L.load_ladder(tiny, registry=_registry(TINY))
    real = provenance.collect
    monkeypatch.setattr(provenance, "collect", lambda *a, **k: {**real(*a, **k), "git_dirty": True})
    with pytest.raises(SystemExit):
        script.generate(cfg, "R0", 1, tmp_path / "s", tmp_path / "r", allow_dirty=False)


def test_projection_arithmetic_and_budget_verdict():
    script = load_module("scripts/p4_ladder.py", "p4_ladder_proj")
    per = {"a": {"generation_cpu_hours": 1.0, "information_cpu_hours": 2.0, "disk_gb": 0.5},
           "b": {"generation_cpu_hours": 3.0, "information_cpu_hours": 4.0, "disk_gb": 0.25}}
    ok = script.project(per, {"generation_cpu_hours": 10, "information_cpu_hours": 10, "disk_gb": 1})
    assert ok["total"] == {"generation_cpu_hours": 4.0, "information_cpu_hours": 6.0, "disk_gb": 0.75,
                           "upload_gb": 0.75} and ok["verdict"] == "within budget"
    over = script.project(per, {"generation_cpu_hours": 3, "information_cpu_hours": 10, "disk_gb": 1})
    assert over["verdict"] == "STOP AND REPORT" and set(over["over_budget"]) == {"generation_cpu_hours"}


@halo_needed
def test_disjointness_check_against_training_hashes(tiny, tmp_path):
    from lenser import ladder as L
    from lenser.data import generate_sim_split

    script = load_module("scripts/p4_ladder.py", "p4_ladder_disj")
    cfg = L.load_ladder(tiny, registry=_registry(TINY))
    out, res = tmp_path / "s", tmp_path / "r"
    script.generate(cfg, "R0", 2, out, res, allow_dirty=True)
    with pytest.raises(Exception):                                          # only sealed sets are checked
        script.disjoint(cfg, [], out, ["R0"])
    _mark_clean(res / "tinyladder__R0.json")
    script.seal(cfg, "R0", out, res)
    settings = L.rung(cfg, "R0").settings.to_dict()
    _, _, train_hashes = generate_sim_split(settings, TINY["base_seed"], 7, 3, workers=1)     # another split
    f = tmp_path / "train_hashes.json"
    f.write_text(json.dumps(train_hashes))
    assert script.disjoint(cfg, [f], out, ["R0"])["n_sealed"] == 12
    _, _, same = generate_sim_split(settings, TINY["base_seed"], TINY["split_id"], 1, workers=1)  # a leak
    f.write_text(json.dumps({"hashes": train_hashes + same}))
    with pytest.raises(Exception):
        script.disjoint(cfg, [f], out, ["R0"])
    # D-079: training-side sets may overlap each other (augmented copy of the training lenses), never a sealed set
    f.write_text(json.dumps(train_hashes))
    g = tmp_path / "aug_hashes.json"
    g.write_text(json.dumps({"hashes": train_hashes[:2]}))
    assert script.disjoint(cfg, [f, g], out, ["R0"])["checked"] == "sealed vs each training-side set"
    g.write_text(json.dumps({"hashes": train_hashes[:2] + same}))
    with pytest.raises(Exception):
        script.disjoint(cfg, [f, g], out, ["R0"])                           # a leak in the second file


@sim_extra
def test_training_hashes_match_the_training_data_path(tmp_path):
    from lenser.data import generate_sim_split
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    script = load_module("scripts/p4_training_hashes.py", "p4_training_hashes_t")
    settings = SimSettings.from_dict(TINY["overrides"], base=PRESETS["deeplensesim_model_I"]).to_dict()
    got = script.split_hashes(settings, 99, 3, 5, 2, workers=1)
    _, _, ref = generate_sim_split(settings, 99, 3, 5, workers=1)
    assert got == ref and len(got) == 15


def test_command_line_seal_needs_a_committed_config(tmp_path):
    script = load_module("scripts/p4_ladder.py", "p4_ladder_cli")
    with pytest.raises(SystemExit):
        script._require_committed(tmp_path / "not_in_git.yaml")
    script._require_committed(REPO_ROOT / "configs" / "p4_ladder_v1.yaml") if not __import__("subprocess").run(
        ["git", "-C", str(REPO_ROOT), "diff", "--quiet", "HEAD", "--", "configs/p4_ladder_v1.yaml"]).returncode else None


@sim_extra
def test_block_subset_job_matches_generate(tiny, tmp_path):
    """D-071: blocks rendered by the split Kaggle job are byte-identical to `generate`'s, and `generate` reuses them."""
    from lenser import ladder as L

    script = load_module("scripts/p4_ladder.py", "p4_ladder_tiny_blocks")
    job = load_module("kaggle/jobs/p4_ladder_v1_rungs/blocks.py", "p4_ladder_blocks_job")
    cfg = L.load_ladder(tiny, registry=_registry(TINY))
    with pytest.raises(SystemExit):
        job.select(L.blocks(4, 2, 3), ["no_sub", "cdm", "axion"], "cdm", [1])      # not a planned block start
    split = tmp_path / "split"
    assert job.render_some(script, cfg, "F1_psf", "cdm", [2], split, 2) == 1
    assert job.render_some(script, cfg, "F1_psf", "cdm", [2], split, 2) == 0         # already there: skipped
    d = split / "tinyladder__F1_psf"
    mtime = (d / "images_cdm_000002.npy").stat().st_mtime_ns
    script.generate(cfg, "F1_psf", 2, split, tmp_path / "r1", allow_dirty=True)       # fills in the rest
    assert (d / "images_cdm_000002.npy").stat().st_mtime_ns == mtime                  # reused, not re-rendered
    ref = tmp_path / "ref"
    script.generate(cfg, "F1_psf", 2, ref, tmp_path / "r2", allow_dirty=True)
    for f in sorted(p.name for p in (ref / "tinyladder__F1_psf").iterdir()):
        assert (d / f).read_bytes() == (ref / "tinyladder__F1_psf" / f).read_bytes(), f
    a = json.loads((tmp_path / "r1" / "tinyladder__F1_psf.json").read_text())["results"]
    b = json.loads((tmp_path / "r2" / "tinyladder__F1_psf.json").read_text())["results"]
    assert a["classes"] == b["classes"] and a["files"] == b["files"]


def test_disjoint_job_links_only_committed_seals(tmp_path):
    """D-072: the leakage-check job uses only an attached copy whose SEAL.json equals the committed one."""
    job = load_module("kaggle/jobs/p4_ladder_v1_disjoint/job.py", "p4_ladder_disjoint_job")
    sealed, inp = tmp_path / "repo_sealed", tmp_path / "input"
    (sealed / "s1").mkdir(parents=True)
    (sealed / "s1" / "SEAL.json").write_text('{"a": 1}')
    stale = inp / "old_kernel" / "sealed" / "s1"
    good = inp / "new_kernel" / "sealed" / "s1"
    for d, seal, data in ((stale, '{"a": 0}', b"old"), (good, '{"a": 1}', b"new")):
        d.mkdir(parents=True)
        (d / "SEAL.json").write_text(seal)
        (d / "images_cdm_000000.npy").write_bytes(data)
    used = job.link_sealed_sets(inp, sealed, ["s1"])
    assert used == {"s1": str(good)}
    assert (sealed / "s1" / "images_cdm_000000.npy").read_bytes() == b"new"
    assert (sealed / "s1" / "SEAL.json").read_text() == '{"a": 1}'                 # committed seal untouched
    (sealed / "s2").mkdir()
    (sealed / "s2" / "SEAL.json").write_text('{"b": 1}')
    with pytest.raises(SystemExit):
        job.link_sealed_sets(inp, sealed, ["s2"])                                   # no matching attached copy
    with pytest.raises(SystemExit):
        job.link_sealed_sets(inp, sealed, ["s3"])                                   # seal not committed
