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
          "split_id": 4, "n_per_class": 24, "block": 12,
          "timing": {"split": "design", "split_id": 5, "n_per_class": 1, "information_n": 1},
          "information": {"all_images": ["R0"], "first_n_per_class": 24, "nuisance_image_source": [],
                          "los_samples": 16, "refit_max_nfev": 3},
          "budget": {"generation_cpu_hours": 1, "information_cpu_hours": 1, "disk_gb": 1},
          "rungs": {"R0": {}, "F2_noise_x2": {"background_rms": 0.05},
                    "F3_lens_large": {"main_halo_log10_mass_sigma": 0.2, "lens_e_sigma": 0.2, "shear_sigma": 0.08},
                    "F5_pyhalo_0.025": {"substructure_model": "pyhalo_cdm", "pyhalo_log_mlow": 9.0}}}
SPEC = {"total_flux": {}, "peak_flux": {}, "ring_radius": {}, "light_ellipticity": {}, "radial_profile": {"bins": 6}}


def features(X):
    """Throw-away model features: the scalar statistics plus 8 x 8 block means of the image (enough for a toy model to
    react to substructure, so every test of the family is defined in the dry run)."""
    from lenser import confirmatory as C

    X = np.asarray(X, dtype=np.float64)
    k = X.shape[1] // 8
    blocks = X[:, : 8 * k, : 8 * k].reshape(len(X), 8, k, 8, k).mean(axis=(2, 4)).reshape(len(X), -1)
    return np.column_stack([C.image_statistics(X, SPEC), blocks])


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
    settings = L.rung(LADDER, "R0").settings.to_dict()
    Xtr, ytr, _ = generate_sim_split(settings, 77, 0, 60, workers=1)
    Xva, yva, _ = generate_sim_split(settings, 77, 1, 20, workers=1)
    Ftr = features(Xtr)
    Fva = features(Xva)
    (repo / "models").mkdir()
    manifest = {}
    member_seeds = {u: (10 * k, 10 * k + 1) for k, u in enumerate(family["model_units"])}   # distinct per unit
    for unit in family["model_units"]:
        for seed in member_seeds[unit]:
            idx = np.random.default_rng(seed).choice(len(ytr), len(ytr), replace=True)
            m = C.fit_logistic(Ftr[idx], ytr[idx], l2=0.1, n_classes=3)
            path = repo / "models" / f"{unit}_seed{seed}.npz"
            np.savez(path, **{k: v for k, v in m.items() if isinstance(v, np.ndarray)})
            manifest[f"models/{path.name}"] = file_sha256(path)
    temps = {}
    for unit in family["model_units"]:
        pv = np.mean([C.predict_logistic(dict(np.load(repo / "models" / f"{unit}_seed{s}.npz")), Fva)
                      for s in member_seeds[unit]], axis=0)
        temps[unit] = fit_temperature(np.log(np.clip(pv, 1e-12, 1)), yva)
    (repo / "models" / "FROZEN_MANIFEST.json").write_text(json.dumps({"models": manifest}))
    commit_all(repo, "freeze")
    git(repo, "tag", "models-frozen-v1")

    # 3. evaluation, only through the gatekeeper
    probs, probs_ts, info, index = {}, {}, {}, {}
    for r in LADDER["rungs"]:
        d = repo / "data" / "sealed" / L.set_name(LADDER, r)
        opened = open_sealed_set(d, repo_root=repo)
        rung_data = E.load_sealed_rung(d, LADDER, opened)                    # canonical order; labels and lens ids from files
        X, y = rung_data["images"], rung_data["labels"]
        index[r] = {"labels": y, "lens": rung_data["lens"]}
        F = features(X)
        for unit in family["model_units"]:
            ens = np.mean([C.predict_logistic(dict(np.load(frozen_model_path(f"models/{unit}_seed{s}.npz", opened,
                                                                               repo))), F)
                           for s in member_seeds[unit]], axis=0)
            probs[(unit, r)] = E.rows_from_rung(ens, rung_data)
            probs_ts[(unit, r)] = E.rows_from_rung(softmax(np.log(np.clip(ens, 1e-12, 1)) / temps[unit]), rung_data)
        # information limit for cdm and axion rows (no_sub rows stay NaN)
        I.batch_init(L.rung(LADDER, r).settings.to_dict(), 77, 4, I.DEFAULT_NUISANCE, 1e-8, 3, True)
        for meas in ("snr_oracle", "snr_refit", "snr_prior", "prior_nonlinearity_max"):
            info[(r, meas)] = np.full(len(y), np.nan)
        for row in np.flatnonzero(y > 0):
            out = I.batch_one((CLASSES[y[row]], int(rung_data["lens"][row] % 10**9)))
            for meas in ("snr_oracle", "snr_refit", "snr_prior", "prior_nonlinearity_max"):
                info[(r, meas)][row] = out[meas]
        for meas in ("snr_oracle", "snr_refit", "snr_prior", "prior_nonlinearity_max"):
            info[(r, meas)] = E.rows_from_rung(info[(r, meas)], rung_data)

    # 4. the whole family, Holm-adjusted
    assert all(np.array_equal(index[r]["lens"], index["R0"]["lens"]) for r in index)   # same lenses, same rows
    res = E.run_family(family, probs, probs_ts, index, info, n_boot=200, allow_fewer_resamples=True)
    json.dumps(res, allow_nan=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    assert res["n_tests"] == 19 and len(res["tests"]) == 19
    for t in res["tests"]:
        assert 0 < t["p_value"] <= 1 and t["p_holm"] >= t["p_value"] - 1e-12
        assert "undefined" not in t, t                              # every test really ran
    # the three model units are different models
    assert not np.allclose(probs[(family["model_units"][0], "R0")].values, probs[(family["model_units"][1], "R0")].values)
    assert {t["hypothesis"] for t in res["tests"]} == {"C2", "P-1", "P-2", "P-3", "P-4", "P-5", "P-6"}

    # 4b. the same family through scripts/p5_evaluate.py, from files (D-091): predictions, validation logits and
    # information values written as the real scripts write them; the confirmatory numbers must be the same
    from lenser import provenance
    from lenser.results_io import write_results

    ev = load_module("scripts/p5_evaluate.py", "p5_evaluate_dry")

    def raw_logits(m, F):     # the toy model's scores before the softmax (what a network's logits are)
        return ((np.asarray(F, dtype=np.float64) - m["mu"]) / m["sd"]) @ m["W"] + m["c"]

    arch = {u: a for a, u in ev.UNIT_OF_MODEL.items()}
    def prov(config):
        return provenance.collect(seed=0, config=config, dataset_version="dry", entry_point=repo / "scripts" / "run.py",
                                  repo_root=repo)
    out = tmp_path / "p5"
    files, chunks = {}, []
    for unit in family["model_units"]:
        for k, s in enumerate(member_seeds[unit]):
            m = dict(np.load(repo / "models" / f"{unit}_seed{s}.npz"))
            lv = tmp_path / "train" / "logits" / f"{arch[unit]}__s{k}.npz"
            lv.parent.mkdir(parents=True, exist_ok=True)
            np.savez(lv, val_logits=raw_logits(m, Fva), val_labels=yva)
            chunks.append({"model": arch[unit], "seed": k,
                           "files": {"logits": {"path": f"logits/{lv.name}", "sha256": file_sha256(lv)},
                                     "model": {"path": f"models/{unit}_seed{s}.npz",
                                               "sha256": manifest[f"models/{unit}_seed{s}.npz"]}}})
            for r in LADDER["rungs"]:
                d = repo / "data" / "sealed" / L.set_name(LADDER, r)
                rd = E.load_sealed_rung(d, LADDER, open_sealed_set(d, repo_root=repo))
                f = out / r / f"{arch[unit]}__s{k}.npz"
                f.parent.mkdir(parents=True, exist_ok=True)
                np.savez(f, logits=raw_logits(m, features(rd["images"])),
                         labels=rd["labels"], lens=rd["lens"])
                files[f"{r}/{arch[unit]}__s{k}"] = {"path": str(f), "sha256": file_sha256(f),
                                                    "model_sha256": manifest[f"models/{unit}_seed{s}.npz"],
                                                    "images_sha256": ev._predict_module().array_sha256(rd["images"])}
    write_results(tmp_path / "predict.json", results={"files": files}, provenance=prov({"name": "dry_predict"}),
                  allow_dirty=True)
    write_results(tmp_path / "train" / "results.json", results={"chunks": chunks},
                  provenance=prov({"name": "dry_final"}), allow_dirty=True)
    n = LADDER["n_per_class"]
    variants = {r: {"classes": {CLASSES[c]: {"per_image": {meas: [float(x) for x in info[(r, meas)].values[c * n:(c + 1) * n]]
                                                           for meas in ("snr_oracle", "snr_refit", "snr_prior", "prior_nonlinearity_max")}}
                                for c in (1, 2)}} for r in LADDER["rungs"]}
    write_results(tmp_path / "info.json", results={"variants": variants},
                  provenance=prov({"name": "dry_info", "base_seed": LADDER["base_seed"], "split_id": LADDER["split_id"],
                                   "n_per_class": n}), allow_dirty=True)
    final = {"name": "dry_final", "models": [arch[u] for u in family["model_units"]], "seeds": [0, 1]}

    def dry_key(rel):      # the toy manifest names its files <unit>_seed<s>.npz
        unit, s = rel.removeprefix("models/").removesuffix(".npz").split("_seed")
        return arch[unit], member_seeds[unit].index(int(s))
    got = ev.evaluate(repo, tmp_path / "predict.json", tmp_path / "train" / "results.json", tmp_path / "train",
                      [tmp_path / "info.json"], allow_dirty=True, n_boot=200, log=lambda *_: None, family=family,
                      ladder=LADDER, final=final, allow_fewer_resamples=True, registered_inputs=False,
                      model_key=dry_key)
    assert all(got["information_sources"][k] == "computed" for k in got["information_sources"])
    for a, b in zip(got["confirmatory"]["tests"], res["tests"]):
        assert a["test_id"] == b["test_id"]
        assert a["estimate"] == pytest.approx(b["estimate"], rel=1e-6, abs=1e-9)
        assert a["p_value"] == pytest.approx(b["p_value"], abs=1.5 / (200 + 1))
        if a["model"] is not None:
            assert a["n_seeds"] == 2 and 0 <= a["seeds_with_effect"] <= 2
            assert [s["seed"] for s in a["per_seed"]] == [0, 1]
            if a["kind"] == "shortcut_collapse":
                assert all(isinstance(s.get("accuracy_change"), float) for s in a["per_seed"] if s["estimate"] is not None)
    for unit in family["model_units"]:
        assert got["temperatures"][unit]["ensemble"] == pytest.approx(temps[unit], rel=1e-6)

    # 4c. the descriptive analyses of §4 and §7 through scripts/p5_descriptive.py (D-107) on the same prepared inputs
    desc = load_module("scripts/p5_descriptive.py", "p5_descriptive_dry")
    prep = ev.prepare(repo, tmp_path / "predict.json", tmp_path / "train" / "results.json", tmp_path / "train",
                      [tmp_path / "info.json"], allow_dirty=True, log=lambda *_: None, family=family, ladder=LADDER,
                      final=final, model_key=dry_key, registered_inputs=False, rungs=list(LADDER["rungs"]),
                      extra_measures=("snr_prior", "snr_oracle", "prior_nonlinearity_max"))
    dcfg = {"reference_rung": "R0", "abstention_coverage": 0.8, "bootstrap_resamples": 50,
            "worst_group": {"rungs": ["F3_lens_large"], "key": "theta_E", "n_groups": 3},
            "flips": {"rungs": ["F3_lens_large"]},
            "ideal_observer": {"yardstick": "snr_prior", "yardstick_los": "snr_prior_los_infl", "upper": "snr_oracle",
                               "nonlinearity": "prior_nonlinearity_max", "nonlinear_cut": 1.0}}
    bspec = {"features": {k: v for k, v in SPEC.items() if k != "peak_flux"}, "l2": 0.01}

    def dry_loader(r, meta_keys):
        dd = repo / "data" / "sealed" / L.set_name(LADDER, r)
        return E.load_sealed_rung(dd, LADDER, open_sealed_set(dd, repo_root=repo), meta_keys=meta_keys)
    dres = desc.run(prep, dcfg, dry_loader, (C.image_statistics(Xtr, bspec["features"]), ytr), bspec, {},
                    desc.rung_notes(LADDER), log=lambda *_: None)
    json.dumps(dres, allow_nan=False, sort_keys=True)          # as write_results writes it
    assert 0 <= dres["ideal_observer"]["R0"]["classes"]["cdm"]["share_nonlinear"] <= 1
    u0 = family["model_units"][0]
    sel = dres["selective"][u0]
    pv0 = np.mean([softmax(raw_logits(dict(np.load(repo / "models" / f"{u0}_seed{s}.npz")), Fva))
                   for s in member_seeds[u0]], axis=0)
    assert sel["threshold"] == pytest.approx(C.coverage_threshold(pv0.max(axis=1), 0.8))   # frozen on validation
    assert set(sel["ensemble"]) == set(LADDER["rungs"]) and set(sel["seeds"]) == {"0", "1"}
    assert dres["model_accuracy"][u0]["R0"] == pytest.approx(
        float(np.mean(probs[(u0, "R0")].values.argmax(axis=1) == index["R0"]["labels"])))
    wg = dres["worst_group"]["F3_lens_large"][u0]["ensemble"]
    assert len(wg["rows"]) == 9 and sum(r["n"] for r in wg["rows"]) == 3 * LADDER["n_per_class"]
    fl = dres["flips"]["F3_lens_large"][u0]["ensemble"]
    assert fl["share"] == pytest.approx(C.paired_flip_share(probs[(u0, "R0")].values,
                                                            probs[(u0, "F3_lens_large")].values))
    io_r0 = dres["ideal_observer"]["R0"]
    assert io_r0["yardstick"] == "snr_prior"
    cdm = io_r0["classes"]["cdm"]
    assert cdm["n_with_information"] == LADDER["n_per_class"]
    assert cdm["ceiling"] == pytest.approx(float(np.mean(I.ideal_observer_accuracy(
        info[("R0", "snr_prior")].values[index["R0"]["labels"] == 1]))))
    assert 0.5 <= cdm["ceiling"] <= cdm["ceiling_oracle"] + 1e-12 <= 1 + 1e-12      # oracle knows more
    bf = dres["blind_floor"]
    assert bf["n_train"] == len(ytr) and set(bf["rungs"]) == set(LADDER["rungs"])
    assert all(0 <= v["accuracy"] <= 1 for v in bf["rungs"].values())

    # code QA Q1: the loader refuses a folder that was not opened, or a file that changed after opening
    d = repo / "data" / "sealed" / L.set_name(LADDER, "R0")
    with pytest.raises(ValueError, match="open_sealed_set"):
        E.load_sealed_rung(d, LADDER, {})
    opened = open_sealed_set(d, repo_root=repo)
    other = repo / "data" / "sealed" / L.set_name(LADDER, next(r for r in LADDER["rungs"] if r != "R0"))
    with pytest.raises(ValueError, match="not the seal that was opened"):
        E.load_sealed_rung(other, LADDER, opened)
    victim = sorted(d.glob("images_cdm_*.npy"))[0]
    raw = victim.read_bytes()
    victim.write_bytes(raw[:-1] + bytes([raw[-1] ^ 0xFF]))       # flip the last byte
    with pytest.raises(ValueError, match="differs"):
        E.load_sealed_rung(d, LADDER, opened)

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
    assert res["n_tests"] == 19 and res["smallest_bootstrap_p"] < min(res["holm_levels"])
    assert res["holm_levels"][0] == pytest.approx(family["alpha"] / 19)
    bad = dict(family, bootstrap_resamples=10)
    with pytest.raises(SystemExit):
        script.check(bad, REPO_ROOT)
    wrong = dict(family, tests=family["tests"][:-1])
    with pytest.raises(SystemExit):                        # the pre-registration says 19, the file would give 16
        script.check(wrong, REPO_ROOT)
    with pytest.raises(ValueError):
        E.expand_family(dict(family, tests=family["tests"] + [{"id": "X", "kind": "magic"}]))
