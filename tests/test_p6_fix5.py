"""P6 fix 5 (scripts/p6_fix5.py, D-121): the condition-aware temperature fit recovers a known answer, its gradient is
right, the conditions are the registered ones, and the instrument rungs are refused."""

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module

f5 = load_module("scripts/p6_fix5.py", "p6_fix5")
CFG = yaml.safe_load((REPO_ROOT / "configs/p6_fixes_v1.yaml").read_text())["condition_temperature"]
LADDER = yaml.safe_load((REPO_ROOT / "configs/p4_ladder_v1.yaml").read_text())


def _data(theta, conds, n=6000, seed=0):
    rng = np.random.default_rng(seed)
    out = {}
    for c, (p, s) in conds.items():
        z = rng.normal(0, 3, (n, 3))
        pr = f5.apply(z, f5.log_temperature(theta, p, s, CFG["form"]))
        u = rng.random(n)[:, None]
        out[c] = (z, (u > np.cumsum(pr, axis=1)).sum(axis=1))
    return out


def test_conditions_are_the_registered_val_shift_settings():
    c = f5.condition_values(REPO_ROOT)
    assert c["R0"] == (0.087, 0.01) and c["F1_psf_0.6"] == (0.6, 0.01) and c["F2_noise_x8"] == (0.087, 0.08)
    assert len(c) == 7
    assert CFG["form"] == {"psf_reference": 0.087, "noise_reference": 0.01}


def test_fit_recovers_a_known_answer_and_starts_from_zero():
    conds = f5.condition_values(REPO_ROOT)
    true = [0.2, 0.5, -0.3]
    fit = f5.fit_condition_temperature(_data(true, conds), conds, CFG)
    assert fit["converged"] and np.allclose(fit["theta"], true, atol=0.05)
    assert fit["temperatures"]["R0"] == pytest.approx(np.exp(fit["theta"][0]))
    # the fitted objective (equal weight per condition) is no worse than T = 1, where the fit starts
    assert fit["objective"] <= np.mean(list(fit["nll_by_condition_uncorrected"].values())) + 1e-12
    assert fit["objective"] == pytest.approx(np.mean(list(fit["nll_by_condition"].values())))


def test_gradient_matches_finite_differences():
    rng = np.random.default_rng(3)
    z, y = rng.normal(0, 2, (500, 3)), rng.integers(0, 3, 500)
    n0, d = f5._nll_and_dlogt(z, y, 0.4)
    n1, _ = f5._nll_and_dlogt(z, y, 0.4 + 1e-6)
    assert d == pytest.approx((n1 - n0) / 1e-6, rel=1e-4)


def test_leave_one_condition_out_holds_each_condition_out():
    conds = f5.condition_values(REPO_ROOT)
    lo = f5.leave_one_condition_out(_data([0.1, 0.4, -0.2], conds, n=3000), conds, CFG)
    assert set(lo) == set(conds) and all(np.isfinite(v["nll_held_out"]) for v in lo.values())


def test_rung_conditions_cover_the_registered_rungs_and_refuse_instruments():
    rc = f5.rung_conditions(LADDER, CFG["applies_to"])
    assert rc["R0"] == (0.087, 0.01) and rc["F1_psf_0.45"][0] == 0.45 and rc["F2_noise_x4"][1] == 0.04
    assert all(rc[r] == (0.087, 0.01) for r in ("F3_lens_large", "F4_cosmos", "F5_pyhalo_0.025", "F6_los_1"))
    for r in CFG["not_applicable"]:
        with pytest.raises(ValueError, match="instrument"):
            f5.rung_conditions(LADDER, [r])


def test_apply_on_log_probabilities_with_t_one_is_the_identity():
    p = np.array([[0.7, 0.2, 0.1], [0.1, 0.1, 0.8]])
    assert np.allclose(f5.apply(p, 0.0, is_log_probs=True), p)
    sharper = f5.apply(p, -0.5, is_log_probs=True)
    assert sharper[0, 0] > 0.7 and sharper[1, 2] > 0.8


def test_load_logits_maps_model_files_to_the_p5_units(tmp_path):
    """Prediction files are named by model; the fit and S5 use P5's units (resnet18 -> resnet18_scratch)."""
    from lenser.hashing import file_sha256

    files = {}
    for m in ("resnet18", "resnet18_pt", "vit_tiny"):
        p = tmp_path / f"{m}__s0.npz"
        np.savez(p, logits=np.zeros((2, 3)), labels=np.array([0, 1]))
        files[f"R0/{m}__s0"] = {"path": str(p), "sha256": file_sha256(p)}
    out = f5.load_logits({"files": files}, tmp_path)
    assert {k[1] for k in out} == set(f5.UNITS)
    p.write_bytes(b"changed")
    with pytest.raises(SystemExit, match="differs"):
        f5.load_logits({"files": files}, tmp_path)
