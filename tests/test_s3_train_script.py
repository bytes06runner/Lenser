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
            "--n-lenses", "8")
    assert r.returncode == 0, r.stderr[-3000:]
    assert "resumed at step 1" in r.stdout
    sres = json.loads((tmp_path / "s" / "results.json").read_text())["results"]
    assert sres["best_step"] in (2, 4) and len(sres["history"]) == 2
    assert set(sres["memorisation"]) >= {"seen_accuracy", "unseen_accuracy", "gap"}
    r = run("--stage", "time", "--out", str(tmp_path / "x"))
    assert r.returncode == 0, r.stderr[-3000:]
    xres = json.loads((tmp_path / "x" / "results.json").read_text())["results"]
    assert xres["timing"]["student"]["steps_timed"] == 2 and xres["plan_total_hours"] > 0
