"""scripts/s3_train.py end to end on a tiny bank, on the CPU (D-162)."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy", "torch",
                                                                          "torchvision")),
                            reason="needs the sim and ml extras")


def _pool(path: Path, record: Path, n: int, seed: int):
    from lenser.hashing import file_sha256

    rng = np.random.default_rng(seed)
    P = 12
    stamps = np.zeros((n, P, P), np.float32)
    yy, xx = np.mgrid[:P, :P]
    for i in range(n):
        stamps[i] = np.exp(-((xx - 5.5 - rng.normal()) ** 2 + (yy - 5.5) ** 2) / (2 * rng.uniform(1, 3) ** 2))
    scale = np.full(n, 0.03)
    np.savez_compressed(path, stamps=stamps, shape=np.full((n, 2), P), scale=scale,
                        flux_per_amp=stamps.sum((1, 2)) * scale ** 2, ident=np.arange(n) + 100 * seed)
    record.write_text(json.dumps({"results": {"npz_sha256": file_sha256(path)}}))


@needed
def test_teacher_student_and_timing_stages_run_and_resume(tmp_path):
    from lenser.sim import bank

    data = tmp_path / "data"
    settings = {"num_pix": 20, "pix_scale": 0.1, "n_sub": 3, "vortex_n": 4, "noise": False, "psf_fwhm": 0.15}
    for part, sid, n in (("train", 0, 8), ("val", 1, 4)):
        spec = {"settings": settings, "world": {}, "base_seed": 1, "split_id": sid, "n_lenses": n, "shard_size": 4,
                "r0_share": 0.5}
        if part == "train":       # split across two "machines"
            bank.build(spec, data / "bank" / part / "a", only=(0, 2), log=lambda *_: None)
            bank.build(spec, data / "bank" / part / "b", only=(1, 2), log=lambda *_: None)
        else:
            bank.build(spec, data / "bank" / part / "a", log=lambda *_: None)
    (data / "sources").mkdir()
    _pool(data / "sources" / "train_v1.npz", tmp_path / "rec_train.json", 6, 0)
    _pool(data / "sources" / "val_v1.npz", tmp_path / "rec_val.json", 4, 1)
    cfg = yaml.safe_load((ROOT / "configs/p6_s3_m7_v1.yaml").read_text())
    cfg["sources"] = {"train_record": str(tmp_path / "rec_train.json"), "val_record": str(tmp_path / "rec_val.json")}
    cfg["batch"].update(batch_size=9, supersampling=2)
    for k in ("train", "teacher"):
        cfg[k].update(steps=4, warmup_steps=1)
    cfg["train"]["eval_every"] = 2
    cfg["validation"]["n_images"] = 12
    cfg["pilot"]["n_gap_images"] = 9
    cfg["timing"] = {"steps": 2, "warmup": 1}
    cfg["model"] = {"pretrained": False}
    cfg["prior"]["pixel_scale"] = {"keep_probability": 0.5, "uniform": [0.08, 0.15]}
    cfg["prior"]["psf_fwhm_log_uniform"] = [0.1, 0.3]
    cfgp = tmp_path / "cfg.yaml"
    cfgp.write_text(yaml.safe_dump(cfg))
    run = lambda *a: subprocess.run([sys.executable, str(ROOT / "scripts/s3_train.py"), "--config", str(cfgp),  # noqa
                                     "--data", str(data), "--device", "cpu", "--allow-dirty", *a],
                                    capture_output=True, text=True)
    r = run("--stage", "teacher", "--out", str(tmp_path / "t"))
    assert r.returncode == 0, r.stderr[-3000:]
    tres = json.loads((tmp_path / "t" / "results.json").read_text())["results"]
    assert tres["temperature"] > 0 and "ece_after" in tres and tres["n_lenses"] == 8
    # student: stop after the first save point is impossible at 4 steps, so check resume by a time limit of 0
    r = run("--stage", "student", "--out", str(tmp_path / "s"), "--teacher", str(tmp_path / "t" / "teacher.pt"),
            "--max-seconds", "0")
    assert r.returncode == 3, r.stderr[-3000:]
    r = run("--stage", "student", "--out", str(tmp_path / "s"), "--teacher", str(tmp_path / "t" / "teacher.pt"),
            "--resume-steps", "1")
    assert r.returncode == 4 and "stopping at step 2 (resume smoke limit)" in r.stdout, r.stderr[-3000:]
    r = run("--stage", "student", "--out", str(tmp_path / "s"), "--teacher", str(tmp_path / "t" / "teacher.pt"),
            "--n-lenses", "8")
    assert r.returncode == 0, r.stderr[-3000:]
    assert "resumed at step 2" in r.stdout
    sres = json.loads((tmp_path / "s" / "results.json").read_text())["results"]
    assert sres["best_step"] in (2, 4) and len(sres["history"]) == 2
    assert set(sres["memorisation"]) >= {"seen_accuracy", "unseen_accuracy", "gap"}
    r = run("--stage", "time", "--out", str(tmp_path / "x"))
    assert r.returncode == 0, r.stderr[-3000:]
    xres = json.loads((tmp_path / "x" / "results.json").read_text())["results"]
    assert xres["timing"]["student"]["steps_timed"] == 2 and xres["plan_total_hours"] > 0
    # D-160 ablations: A without conditions (no FiLM inputs, one fixed noise level), B without a teacher, C Sersic only
    for name, extra in (("A", ["--teacher", str(tmp_path / "t" / "teacher.pt")]), ("B", []),
                        ("C", ["--teacher", str(tmp_path / "t" / "teacher.pt")]), ("teacher_off", []), ("lens_groups", [])):
        r = run("--stage", "student", "--out", str(tmp_path / f"ab{name}"), "--ablation", name, *extra)
        assert r.returncode == 0, (name, r.stderr[-3000:])
        res = json.loads((tmp_path / f"ab{name}" / "results.json").read_text())["results"]
        assert res["ablation"] == name and ("teacher_sha256" in res) == (name not in ("B", "teacher_off", "lens_groups"))
        if name == "lens_groups":
            assert len(res["history"][-1]["dro_weights"]) == 45
            assert max(map(int, res["val_final"]["group_brier"])) < 27
        if name in ("teacher_off", "lens_groups"):
            assert res["train_spec"] == {**sres["train_spec"], "alpha": 0.0}
    # D-162 "Two runs per session": the shared memory-mapped bank copy trains exactly as the in-memory bank
    r = run("--stage", "student", "--out", str(tmp_path / "abB_cache"), "--ablation", "B",
            "--bank-cache", str(tmp_path / "cache"))
    assert r.returncode == 0, r.stderr[-3000:]
    hc = json.loads((tmp_path / "abB_cache" / "results.json").read_text())["results"]["history"]
    hb = json.loads((tmp_path / "abB" / "results.json").read_text())["results"]["history"]
    assert hc == hb and len(list((tmp_path / "cache").glob("*/DONE.json"))) == 2     # train and val banks
    r = run("--stage", "student", "--out", str(tmp_path / "noteacher"))
    assert r.returncode != 0 and "--teacher is needed" in r.stderr
    r = run("--stage", "teacher", "--out", str(tmp_path / "abT"), "--ablation", "A")
    assert r.returncode != 0
    # a checkpoint of another run is refused (here: other seed in the same folder)
    r = run("--stage", "student", "--out", str(tmp_path / "fp"), "--teacher", str(tmp_path / "t" / "teacher.pt"),
            "--max-seconds", "0")
    assert r.returncode == 3, r.stderr[-3000:]
    r = run("--stage", "student", "--out", str(tmp_path / "fp"), "--teacher", str(tmp_path / "t" / "teacher.pt"),
            "--seed", "1")
    assert r.returncode != 0 and "belongs to another run" in r.stderr


@needed
def test_checkpoint_migration_accepts_only_the_named_digest(tmp_path, monkeypatch):
    import torch

    from conftest import load_module
    from lenser.hashing import file_sha256

    trainer = load_module("scripts/s3_train.py", "s3_train_checkpoint")
    banks = {"bank_train": "expected"}
    manifest = tmp_path / trainer.BANK_INPUTS
    manifest.parent.mkdir(parents=True)
    manifest.write_text(json.dumps({"merged": banks, "pilot_checkpoints": {}}))
    monkeypatch.setattr(trainer, "ROOT", tmp_path)
    saved = {"commit": trainer.LEGACY_PILOT_COMMIT, "n_lenses": 5000, "seed": 0}
    actual = dict(saved, commit="repair", bank_manifests=banks, teacher_temperature=trainer.LEGACY_TEACHER_TEMPERATURE)
    path = tmp_path / "checkpoint.pt"
    torch.save({"fingerprint": saved, "state": {}, "dro": {"w": torch.tensor([1.0])}}, path)
    with pytest.raises(SystemExit, match="belongs to another run"):
        trainer.load_checkpoint(path, actual)
    manifest.write_text(json.dumps({"merged": banks, "pilot_checkpoints": {"5000": file_sha256(path)}}))
    checkpoint = trainer.load_checkpoint(path, actual)
    assert checkpoint["state"]["checkpoint_migrated_from_commit"] == trainer.LEGACY_PILOT_COMMIT
    assert checkpoint["dro"]["w"].device.type == "cpu"
    with pytest.raises(SystemExit, match="belongs to another run"):
        trainer.load_checkpoint(path, dict(actual, seed=1))
    with pytest.raises(SystemExit, match="requires its original banks"):
        trainer.load_checkpoint(path, dict(actual, bank_manifests={"bank_train": "replacement"}))


@needed
def test_half_precision_pool_paints_the_same_images(tmp_path):
    """load_pool(half=True) stores peak-normalised float16 stamps and rescales flux_per_amp by the same factor, so
    the painted counts equal those from the float32 pool up to float16 rounding (stamps with COSMOS-like small
    values would otherwise fall into float16's subnormal range)."""
    import torch

    from lenser import s3_stream as S
    from lenser.hashing import file_sha256
    from lenser.sim import deeplense_like as dl

    spec = importlib.util.spec_from_file_location("s3_train_script", ROOT / "scripts" / "s3_train.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rng = np.random.default_rng(3)
    n, P = 6, 31
    yy, xx = np.mgrid[:P, :P]
    stamps = np.stack([1e-4 * rng.uniform(0.5, 5) * np.exp(-((xx - 15 - rng.normal()) ** 2 + (yy - 15) ** 2)
                                                         / (2 * rng.uniform(2, 6) ** 2)) for _ in range(n)])
    stamps = (stamps + 1e-6 * rng.normal(size=stamps.shape)).astype(np.float32)
    scale = np.full(n, 0.03)
    npz, rec = tmp_path / "p.npz", tmp_path / "p.json"
    np.savez_compressed(npz, stamps=stamps, shape=np.full((n, 2), P), scale=scale,
                        flux_per_amp=stamps.astype(np.float64).sum((1, 2)) * scale ** 2, ident=np.arange(n))
    rec.write_text(json.dumps({"results": {"npz_sha256": file_sha256(npz)}}))
    full = mod.load_pool(npz, rec, "cpu", half=False)
    half = mod.load_pool(npz, rec, "cpu", half=True)
    assert half["stamps"].dtype == torch.float16 and full["stamps"].dtype == torch.float32
    assert float(half["stamps"].abs().amax()) == pytest.approx(1.0)

    recipe = S.Recipe.from_settings(dl.SimSettings())
    N = 40
    c = (np.arange(N) - (N - 1) / 2) * recipe.pix_scale
    gx, gy = np.meshgrid(c, c)
    B = 8
    beta = torch.tensor(np.broadcast_to(np.stack([gx, gy]), (B, 2, N, N)).copy())
    d = S.draw_paint(np.random.default_rng(4), np.zeros(B, bool), PRIOR_HALF, recipe, n)
    d["family"][:] = 0
    a = S.paint(beta, d, full, recipe, N, noise=False).numpy()
    b = S.paint(beta, d, half, recipe, N, noise=False).numpy()
    assert np.abs(a).max() > 0
    for i in range(B):
        assert np.abs(a[i] - b[i]).max() <= 2e-3 * np.abs(a[i]).max()


PRIOR_HALF = {"source_shares": {"real": 1.0, "clumpy": 0.0, "sersic": 0.0}, "flux_factor_log_uniform": [1.0, 5.0],
              "sersic_r_log_uniform": [0.1, 0.3], "sersic_n_uniform": [1.0, 2.0], "sersic_e_max": 0.3,
              "clumps_count": [1, 2], "clumps_flux_share": [0.1, 0.2], "clumps_r_log_uniform": [0.02, 0.05],
              "clumps_spread": [0.3, 0.6], "psf_shares": {"gaussian": 0.5, "moffat": 0.5},
              "psf_fwhm_log_uniform": [0.08, 0.3], "moffat_beta_uniform": [2.0, 5.0],
              "pixel_scale": {"keep_probability": 0.5, "uniform": [0.05, 0.12]},
              "background_rms_log_uniform": [0.005, 0.05], "log10_exp_time_uniform": [3.0, 3.5],
              "double_poisson_probability": 0.5}
