"""WP5 dry run (D-060): the whole confirmatory path on a tiny ladder, with throw-away models, inside a temporary git
repository: generate -> seal -> prereg tag -> train and freeze -> models tag -> open sealed sets through the seal
gatekeeper -> predictions -> information limit -> every confirmatory test of the family -> Holm. Nothing here is a
result; it proves the planned test can actually be run end to end, and that tampering is still caught afterwards."""

import importlib.util
import json
import shutil

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, commit_all, git, load_module

halo_needed = pytest.mark.skipif(
    not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy", "pyHalo", "colossus", "mcfit")),
    reason="needs the sim and halo extras")

GRID = {"num_pix": 40, "pix_scale": 0.15, "n_sub": 5, "vortex_n": 10}
LADDER = {"name": "dry", "preset": "deeplensesim_model_I", "overrides": GRID, "base_seed": 77, "split": "test",
          "split_id": 4, "n_per_class": 6, "block": 3,
          "timing": {"split": "design", "split_id": 5, "n_per_class": 1, "information_n": 1},
          "information": {"all_images": ["R0"], "first_n_per_class": 6, "nuisance_image_source": [],
                          "los_samples": 16, "refit_max_nfev": 3},
          "budget": {"generation_cpu_hours": 1, "information_cpu_hours": 1, "disk_gb": 1},
          "rungs": {"R0": {}, "F2_noise_x2": {"background_rms": 0.05},
                    "F3_lens_large": {"main_halo_log10_mass_sigma": 0.2, "lens_e_sigma": 0.2, "shear_sigma": 0.08},
                    "F5_pyhalo_0.025": {"substructure_model": "pyhalo_cdm", "pyhalo_log_mlow": 9.0}}}
SPEC = {"total_flux": {}, "peak_flux": {}, "ring_radius": {}, "light_ellipticity": {}, "radial_profile": {"bins": 6}}


@halo_needed
def test_full_confirmatory_path_on_a_tiny_ladder(tmp_repo, tmp_path):
    from lenser import confirmatory as C
    from lenser import evaluate as E
    from lenser import information as I
    from lenser import ladder as L
    from lenser.data import generate_sim_split
    from lenser.hashing import file_sha256
    from lenser.metrics import softmax
    from lenser.seal import SealError, frozen_model_path, open_sealed_set
    from lenser.sim.deeplense_like import CLASSES, SimSettings
    from lenser.uncertainty import fit_temperature

    script = load_module("scripts/p4_ladder.py", "p4_ladder_dry")
    family = yaml.safe_load((REPO_ROOT / "configs/prereg_family_v1.yaml").read_text())
    family["tests"] = [dict(t, rungs=["R0", "F2_noise_x2", "F3_lens_large"]) if t["kind"] == "auc_difference" else t
                       for t in family["tests"]]
    assert E.family_rungs(family) <= set(LADDER["rungs"])
    repo = tmp_repo
    shutil.copy(REPO_ROOT / ".gitignore", repo / ".gitignore")

    # 1. generate and seal every rung; commit the seals; tag the pre-registration
    for r in LADDER["rungs"]:
        script.generate(LADDER, r, 2, repo / "data" / "sealed", tmp_path / "results", allow_dirty=True)
        rf = tmp_path / "results" / f"dry__{r}.json"
        doc = json.loads(rf.read_text())
        doc["provenance"]["git_dirty"] = False          # stand-in for a run from committed code
        doc["provenance"]["entry_point"].update(clean=True, tracked=True)
        rf.write_text(json.dumps(doc))
        script.seal(LADDER, r, repo / "data" / "sealed", tmp_path / "results")
    (repo / "docs").mkdir()
    (repo / "docs" / "preregistration.md").write_text("plan\n")
    commit_all(repo, "seals + plan")
    git(repo, "tag", "prereg-v1")
    assert "data/sealed/dry__R0/SEAL.json" in git(repo, "ls-files").split()

    # 2. throw-away models (the lensing-blind floor), 2 seeds per model unit; temperature from validation
    settings = SimSettings.from_dict(GRID, base=None).to_dict() if False else \
        L.rung(LADDER, "R0").settings.to_dict()
    Xtr, ytr, _ = generate_sim_split(settings, 77, 0, 20, workers=1)
    Xva, yva, _ = generate_sim_split(settings, 77, 1, 10, workers=1)
    Ftr = C.image_statistics(Xtr.astype(np.float64), SPEC)
    Fva = C.image_statistics(Xva.astype(np.float64), SPEC)
    (repo / "models").mkdir()
    manifest = {}
    for unit in family["model_units"]:
        for seed in (0, 1):
            idx = np.random.default_rng(seed).choice(len(ytr), len(ytr), replace=True)
            m = C.fit_logistic(Ftr[idx], ytr[idx], l2=0.1, n_classes=3)
            path = repo / "models" / f"{unit}_seed{seed}.npz"
            np.savez(path, **{k: v for k, v in m.items() if isinstance(v, np.ndarray)})
            manifest[f"models/{path.name}"] = file_sha256(path)
    temps = {}
    for unit in family["model_units"]:
        pv = np.mean([C.predict_logistic(dict(np.load(repo / "models" / f"{unit}_seed{s}.npz")), Fva) for s in (0, 1)],
                     axis=0)
        temps[unit] = fit_temperature(np.log(np.clip(pv, 1e-12, 1)), yva)
    (repo / "models" / "FROZEN_MANIFEST.json").write_text(json.dumps({"models": manifest}))
    commit_all(repo, "freeze")
    git(repo, "tag", "models-frozen-v1")

    # 3. evaluation, only through the gatekeeper
    probs, probs_ts, info, labels = {}, {}, {}, None
    for r in LADDER["rungs"]:
        d = repo / "data" / "sealed" / L.set_name(LADDER, r)
        opened = open_sealed_set(d, repo_root=repo)
        X = np.concatenate([np.load(d / f"images_{lab}_{s:06d}.npy") for lab in CLASSES for s in (0, 3)])
        y = np.repeat(np.arange(3), 6)
        labels = y if labels is None else labels
        assert np.array_equal(labels, y)
        F = C.image_statistics(X.astype(np.float64), SPEC)
        for unit in family["model_units"]:
            ens = np.mean([C.predict_logistic(dict(np.load(frozen_model_path(f"models/{unit}_seed{s}.npz", opened,
                                                                               repo))), F) for s in (0, 1)], axis=0)
            probs[(unit, r)] = ens
            probs_ts[(unit, r)] = softmax(np.log(np.clip(ens, 1e-12, 1)) / temps[unit])
        # information limit for cdm and axion rows (no_sub rows stay NaN)
        I.batch_init(L.rung(LADDER, r).settings.to_dict(), 77, 4, I.DEFAULT_NUISANCE, 1e-8, 3)
        for meas in ("snr_oracle", "snr_refit"):
            info[(r, meas)] = np.full(len(y), np.nan)
        for row in np.flatnonzero(y > 0):
            out = I.batch_one((CLASSES[y[row]], int(row % 6)))
            for meas in ("snr_oracle", "snr_refit"):
                info[(r, meas)][row] = out[meas]

    # 4. the whole family, Holm-adjusted
    res = E.run_family(family, probs, probs_ts, labels, info, n_boot=200)
    json.dumps(res, allow_nan=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    assert res["n_tests"] == 16 and len(res["tests"]) == 16
    for t in res["tests"]:
        assert 0 < t["p_value"] <= 1 and t["p_holm"] >= t["p_value"] - 1e-12
    assert {t["hypothesis"] for t in res["tests"]} == {"C2", "P-1", "P-2", "P-3", "P-4", "P-5"}

    # 5. tampering after the tags is still refused
    d = repo / "data" / "sealed" / "dry__F3_lens_large"
    raw = bytearray((d / "images_axion_000000.npy").read_bytes())
    raw[-1] ^= 1
    (d / "images_axion_000000.npy").write_bytes(bytes(raw))
    with pytest.raises(SealError):
        open_sealed_set(d, repo_root=repo)
    with pytest.raises(SealError):
        frozen_model_path("models/not_frozen.npz", open_sealed_set(repo / "data/sealed/dry__R0", repo), repo)


def test_family_file_matches_the_preregistration_and_ladder():
    from lenser import evaluate as E

    script = load_module("scripts/p4_family.py", "p4_family_check")
    family = yaml.safe_load((REPO_ROOT / "configs/prereg_family_v1.yaml").read_text())
    res = script.check(family, REPO_ROOT)
    assert res["n_tests"] == 16 and res["smallest_bootstrap_p"] < min(res["holm_levels"])
    assert res["holm_levels"][0] == pytest.approx(family["alpha"] / 16)
    bad = dict(family, bootstrap_resamples=10)
    with pytest.raises(SystemExit):
        script.check(bad, REPO_ROOT)
    wrong = dict(family, tests=family["tests"][:-1])
    with pytest.raises(SystemExit):                        # the pre-registration says 16, the file would give 13
        script.check(wrong, REPO_ROOT)
    with pytest.raises(ValueError):
        E.expand_family(dict(family, tests=family["tests"] + [{"id": "X", "kind": "magic"}]))
