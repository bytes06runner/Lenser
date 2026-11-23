"""S5 for the fixes (lenser.secondary S5 functions, scripts/p6_s5.py; pre-registration §5 S5, amendment A5, D-117)."""

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module
from lenser import evaluate as E
from lenser import secondary as S

S5 = yaml.safe_load((REPO_ROOT / "configs/p6_s5_v1.yaml").read_text())
s5 = load_module("scripts/p6_s5.py", "p6_s5")


def _probs(rng, n, temp):
    z = rng.normal(0, 2, (n, 3)) / temp
    return np.exp(z) / np.exp(z).sum(1, keepdims=True)


def test_config_reads_the_plan():
    assert set(S5["metrics"]) == {"nll", "ece"} and S5["metrics"]["ece"] == {"bins": 15, "binning": "equal_mass"}
    assert S5["alpha"] == 0.05 and S5["bootstrap_resamples_preregistered"] == 2000 and S5["bootstrap_resamples"] == 10000
    assert S5["fixes"]["fix2_ensemble"]["baseline"] == "mean_of_member_values"


def test_ensemble_vs_members_null_and_planted():
    rng = np.random.default_rng(2)
    y = np.repeat(np.arange(3), 150)
    m = _probs(rng, len(y), 1.0)
    r = S.two_sided_change_vs_members(S.METRICS["nll"], m, [m, m, m], y, 199, 3)
    assert r["estimate"] == 0.0 and r["p_value"] == 1.0
    hot = _probs(np.random.default_rng(2), len(y), 0.3)          # members sharper and wrong more confidently
    r2 = S.two_sided_change_vs_members(S.METRICS["nll"], m, [hot, hot], y, 199, 3)
    assert r2["estimate"] < 0 and r2["p_value"] <= 2 / 200
    with pytest.raises(ValueError):
        S.two_sided_change_vs_members(S.METRICS["nll"], m, [m[:10]], y, 9, 0)


def test_s5_family_rows_labels_and_holm():
    rng = np.random.default_rng(5)
    y = np.repeat(np.arange(3), 100)
    base, same = _probs(rng, len(y), 1.0), None
    hot = _probs(np.random.default_rng(5), len(y), 0.3)
    cfg = {**S5, "bootstrap_resamples": 99}
    pairs = {("u", "R0"): (base, base), ("u", "F2_noise_x2"): (base, hot)}
    rows = S.s5_family("fixX", pairs, y, cfg, 0.05, {"covered": ["F2_noise_x2"]})
    assert len(rows) == 4 and {r["metric"] for r in rows} == {"nll", "ece"}
    by = {(r["rung"], r["metric"]): r for r in rows}
    assert by[("R0", "nll")]["estimate"] == 0.0 and not by[("R0", "nll")]["significant"]
    assert by[("F2_noise_x2", "nll")]["estimate"] > 0 and by[("F2_noise_x2", "nll")]["label"] == "covered"
    assert all("p_holm" in r for r in rows) and same is None


def test_script_pairs_and_run_on_a_toy_store():
    rng = np.random.default_rng(7)
    n = 30
    y = np.repeat(np.arange(3), n // 3)
    lens = E.lens_ids(n // 3)
    rungs = ["R0", "F1_psf_0.2"]
    units = S5["fixes"]["fix1_temperature"]["units"]
    R = lambda a: E.Rows(a, lens)                                                   # noqa: E731
    st = {"probs": {(u, r): R(_probs(rng, n, 1.0)) for u in units for r in rungs},
          "probs_ts": {(u, r): R(_probs(rng, n, 1.5)) for u in units for r in rungs},
          "probs_seeds": {(u, s, r): R(_probs(rng, n, 1.0)) for u in units for s in range(5) for r in rungs}}
    d = {"rung_index": {r: {"labels": y, "lens": lens} for r in rungs}, "store": st, "rungs": rungs,
         "meta": {"temperatures": {"u": 1.0}}}
    cfg = {**S5, "bootstrap_resamples": 19}
    out = s5.run(d, cfg, ["fix1_temperature", "fix2_ensemble"], log=lambda *_: None)
    assert out["families"]["fix1_temperature"]["n_tests"] == 3 * 2 * 2
    assert out["families"]["fix2_ensemble"]["n_tests"] == 3 * 2 * 2
    with pytest.raises(SystemExit, match="need --fix-predict"):
        s5.run(d, cfg, ["fix3_augmentation"], log=lambda *_: None)
    with pytest.raises(SystemExit, match="not computed"):
        s5.run(d, cfg, ["fix9"], log=lambda *_: None)


def test_fix5_scales_each_rung_at_its_own_conditions():
    """D-121: fix 5 is the ensemble rescaled with exp(a + b ln(psf/0.087) + c ln(sigma/0.01)) at the rung's settings."""
    import yaml

    rng = np.random.default_rng(8)
    n = 30
    y = np.repeat(np.arange(3), n // 3)
    lens = E.lens_ids(n // 3)
    rungs = ["R0", "F1_psf_0.6", "F2_noise_x4"]
    units = S5["fixes"]["fix5_condition_temperature"]["units"]
    R = lambda a: E.Rows(a, lens)                                                   # noqa: E731
    raw = {(u, r): _probs(rng, n, 1.0) for u in units for r in rungs}
    st = {"probs": {k: R(v) for k, v in raw.items()}, "probs_ts": {k: R(v) for k, v in raw.items()},
          "probs_seeds": {(u, s, r): R(_probs(rng, n, 1.0)) for u in units for s in range(5) for r in rungs}}
    d = {"rung_index": {r: {"labels": y, "lens": lens} for r in rungs}, "store": st, "rungs": rungs,
         "meta": {"temperatures": {}}}
    cfg = {**S5, "bootstrap_resamples": 19,
           "fixes": {**S5["fixes"], "fix5_condition_temperature": {**S5["fixes"]["fix5_condition_temperature"],
                                                                   "rungs": rungs}}}
    ladder = yaml.safe_load((REPO_ROOT / "configs/p4_ladder_v1.yaml").read_text())
    form = {"psf_reference": 0.087, "noise_reference": 0.01}
    fit = {u: {"ensemble": {"theta": [0.1, 0.5, -0.2]}} for u in units}
    ct = s5.condition_scaled({k: v for k, v in raw.items()}, fit, ladder, rungs, form)
    lt = 0.1 + 0.5 * np.log(0.6 / 0.087)
    z = np.log(raw[(units[0], "F1_psf_0.6")]) * np.exp(-lt)
    want = np.exp(z - z.max(1, keepdims=True)); want /= want.sum(1, keepdims=True)
    assert np.allclose(ct[(units[0], "F1_psf_0.6")], want)
    lt4 = 0.1 - 0.2 * np.log(0.04 / 0.01)
    z4 = np.log(raw[(units[0], "F2_noise_x4")]) * np.exp(-lt4)
    assert np.allclose(ct[(units[0], "F2_noise_x4")], np.exp(z4) / np.exp(z4).sum(1, keepdims=True))
    out = s5.run(d, cfg, ["fix5_condition_temperature"], log=lambda *_: None,
                 fix5={"fit": fit, "ladder": ladder, "form": form})
    assert out["families"]["fix5_condition_temperature"]["n_tests"] == 3 * 3 * 2
    with pytest.raises(SystemExit, match="needs --fix5"):
        s5.run(d, cfg, ["fix5_condition_temperature"], log=lambda *_: None)


def test_fix3_fix4_compare_with_the_same_seeds_of_the_original_model(tmp_path):
    """D-124: fix ensembles from the prediction record (re-hashed), against the original resnet18_pt ensemble of the
    same seeds; wrong seeds or a changed file are refused."""
    from lenser import metrics
    from lenser.hashing import file_sha256

    rng = np.random.default_rng(9)
    n = 30
    y = np.repeat(np.arange(3), n // 3)
    lens = E.lens_ids(n // 3)
    rungs = ["R0", "F2_noise_x2"]
    files = {}
    for r in rungs:
        for cid in [f"resnet18_pt__s{s}" for s in range(5)] + [f"dann_resnet18_pt__s{s}" for s in range(3)]:
            p = tmp_path / r / f"{cid}.npz"
            p.parent.mkdir(exist_ok=True)
            np.savez(p, logits=rng.normal(0, 2, (n, 3)), labels=y, lens=lens)
            files[f"{r}/{cid}"] = {"path": str(p), "sha256": file_sha256(p),
                                   "fix": "fix4_dann" if cid.startswith("dann_") else "fix3_augmentation"}
    fp = s5.fix_ensembles({"files": files}, tmp_path, lens, S5)
    with np.load(tmp_path / "R0" / "dann_resnet18_pt__s1.npz") as z:
        one = metrics.softmax(z["logits"])
    assert fp[("fix4_dann", "R0")].values.shape == (n, 3)
    assert not np.allclose(fp[("fix4_dann", "R0")].values, one)
    R = lambda a: E.Rows(a, lens)                                                   # noqa: E731
    seeds = {(u, s, r): _probs(rng, n, 1.0) for u in ["resnet18_pt"] for s in range(5) for r in rungs}
    st = {"probs": {("resnet18_pt", r): R(np.mean([seeds[("resnet18_pt", s, r)] for s in range(5)], axis=0)) for r in rungs},
          "probs_ts": {}, "probs_seeds": {k: R(v) for k, v in seeds.items()}}
    d = {"rung_index": {r: {"labels": y, "lens": lens} for r in rungs}, "store": st, "rungs": rungs,
         "meta": {"temperatures": {}}}
    cfg = {**S5, "bootstrap_resamples": 19}
    pairs = s5.pairs_for("fix4_dann", cfg, {}, {}, seeds, rungs, None, {k: v.values for k, v in fp.items()})
    assert np.allclose(pairs[("resnet18_pt", "R0")][0], np.mean([seeds[("resnet18_pt", s, "R0")] for s in range(3)], axis=0))
    out = s5.run(d, cfg, ["fix3_augmentation", "fix4_dann"], log=lambda *_: None, fix_probs=fp)
    assert out["families"]["fix3_augmentation"]["n_tests"] == 2 * 2
    assert {r["label"] for r in out["families"]["fix3_augmentation"]["rows"] if "label" in r} == {"covered_by_augmentation"}
    del files["R0/dann_resnet18_pt__s2"]
    with pytest.raises(SystemExit, match="registered"):
        s5.fix_ensembles({"files": files}, tmp_path, lens, S5)
    (tmp_path / "R0" / "resnet18_pt__s0.npz").write_bytes(b"x")
    with pytest.raises(SystemExit, match="differs"):
        s5.fix_ensembles({"files": files}, tmp_path, lens, S5)
