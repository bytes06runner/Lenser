"""Stage-3 training pieces (lenser.s3_train, D-162)."""

import importlib.util

import numpy as np
import pytest

needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "astropy", "torch",
                                                                          "torchvision")),
                            reason="needs the sim and ml extras")


def _prior():
    from test_s3_stream import PRIOR

    return dict(PRIOR)


@pytest.fixture(scope="module")
def tiny(tmp_path_factory):
    from lenser.sim import bank

    settings = {"num_pix": 24, "pix_scale": 0.1, "n_sub": 4, "vortex_n": 6, "noise": False, "psf_fwhm": 0.15,
                "lens_e_sigma": 0.1}
    spec = {"settings": settings, "world": {"multipole_a4_sigma": {"uniform": [0.0, 0.02]}}, "base_seed": 3,
            "split_id": 0, "n_lenses": 8, "shard_size": 4, "r0_share": 0.5}
    out = tmp_path_factory.mktemp("bank")
    bank.build(spec, out, log=lambda *_: None)
    return out, spec


@needed
def test_bank_maps_match_the_stored_classes_and_table(tiny):
    import torch

    from lenser import s3_train as T
    from lenser.sim import bank

    folder, spec = tiny
    B = T.Bank.from_folder(folder)
    raw = bank.load(folder)
    tab = bank.analytic_table(spec, raw["index"])
    lens, label = np.array([0, 3, 5, 5, 7]), np.array([0, 1, 2, 0, 1])
    beta, an = B.maps(lens, label, torch.device("cpu"))
    for j, (i, c) in enumerate(zip(lens, label)):
        np.testing.assert_allclose(beta[j].numpy(), bank.class_map(raw, i, c), rtol=0, atol=1e-6)
        np.testing.assert_allclose(an["macro"][j].numpy(), tab["macro"][i], rtol=1e-6)
        key = {0: None, 1: "cdm", 2: "axion"}[c]
        pm = an["pm"][j].numpy()
        if key is None:
            assert not pm.any()
        else:
            np.testing.assert_allclose(pm[:tab[key].shape[1]], tab[key][i], rtol=1e-6)
    assert B.r0.sum() == sum(m["r0_lens"] for m in raw["meta"])


@needed
def test_bank_cache_is_memory_mapped_identical_and_reused(tiny, tmp_path):
    """D-162 'Two runs per session': the shared copy holds exactly the loaded bank, is opened memory-mapped, is
    built once per (bank, limit) and two processes' opens agree."""
    import threading

    import torch

    from lenser import s3_train as T

    folder, _ = tiny
    cache = tmp_path / "cache"
    ref = T.Bank.from_folder(folder, limit=6)
    got = []
    threads = [threading.Thread(target=lambda: got.append(T.Bank.from_folder(folder, limit=6, cache=cache)))
               for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(got) == 2 and len(list(cache.glob("*/DONE.json"))) == 1     # built once under the lock
    for b in got:
        assert len(b) == 6 and b.num_pix == ref.num_pix and b.base_pix == ref.base_pix and b.fg is None
        for name in ("beta", "delta", "macro", "pm"):
            assert torch.equal(getattr(b, name), getattr(ref, name))
        np.testing.assert_array_equal(b.r0, ref.r0)
        np.testing.assert_array_equal(b.index, ref.index)
        lens, label = np.array([0, 5, 2]), np.array([2, 1, 0])
        for x, y in zip(b.maps(lens, label, torch.device("cpu")), ref.maps(lens, label, torch.device("cpu"))):
            if isinstance(x, dict):
                assert all(torch.equal(x[k], y[k]) for k in x)
            else:
                assert torch.equal(x, y)
    import numpy as _np
    assert isinstance(_np.load(next(cache.glob("*/beta.npy")), mmap_mode="r"), _np.memmap)
    stamp = next(cache.glob("*/DONE.json")).stat().st_mtime_ns
    T.Bank.from_folder(folder, limit=6, cache=cache)
    assert next(cache.glob("*/DONE.json")).stat().st_mtime_ns == stamp             # reused, not rebuilt
    T.Bank.from_folder(folder, cache=cache)
    assert len(list(cache.glob("*/DONE.json"))) == 2                                # another size, another copy


@needed
def test_background_sigma_matches_noise_on_the_base_grid():
    import torch

    from lenser import s3_stream as S
    from lenser import s3_train as T
    from lenser.sim import deeplense_like as dl

    rec = S.Recipe.from_settings(dl.PRESETS["deeplensesim_model_I"])
    n, N = 400, 60
    d = S.draw_paint(np.random.default_rng(0), np.zeros(n, bool), _prior(), rec, 0)
    d["pixel_scale"] = np.where(np.arange(n) % 2 == 0, 0.08, rec.pix_scale)
    d["double_poisson"][:] = False
    d["flux"][:] = 0.0                                              # background noise only
    sigma = T.background_sigma(d, rec, N)
    gen = torch.Generator().manual_seed(1)
    beta = torch.full((n, 2, N, N), 50.0, dtype=torch.float64)      # rays far from any source: zero flux
    counts = S.paint(beta, d, None, rec, N, gen, supersampling=1).numpy()
    ratio = counts[:, 5:-5, 5:-5].std(axis=(1, 2)) / sigma
    for p in (0.08, rec.pix_scale):
        r = ratio[d["pixel_scale"] == p]
        assert abs(np.median(r) - 1.0) < 0.05, (p, np.median(r))


@needed
def test_triplets_share_source_conditions_and_noise(tiny):
    import torch

    from lenser import s3_stream as S
    from lenser import s3_train as T
    from lenser.sim import deeplense_like as dl

    folder, spec = tiny
    B = T.Bank.from_folder(folder)
    B.delta.zero_()
    B.pm.zero_()                                                    # all three classes now the same lens
    rec = S.Recipe.from_settings(dl.SimSettings.from_dict(spec["settings"]))
    prior = _prior()
    sc = T.CondScaler.from_prior(prior, rec, n=500)
    bs = T.BatchSpec(batch_size=20, clean_share=0.2, paired_share=0.45)
    out = T.make_batch(B, np.random.default_rng(2), torch.Generator().manual_seed(3), prior, rec, None, bs, sc, 0.0,
                       torch.device("cpu"), want_teacher=True)
    n_clean, n_trip, n_single = bs.counts()
    assert out["x"].shape == (20, 1, 24, 24) and out["c"].shape == (20, T.N_COND)
    assert out["clean"].sum() == n_clean and B.r0[out["lens"][:n_clean]].all()
    t0 = n_clean + n_single
    for k in range(n_trip):
        a, b, c = (out["x"][t0 + 3 * k + j] for j in range(3))
        assert torch.equal(a, b) and torch.equal(b, c)
        assert list(out["y"][t0 + 3 * k: t0 + 3 * k + 3].tolist()) == [0, 1, 2]
    assert not out["xt"][:n_clean].any() and out["xt"][n_clean:].abs().sum() > 0
    # the singles are not all equal to each other (fresh draws)
    assert not torch.equal(out["x"][n_clean], out["x"][n_clean + 1])


@needed
def test_teacher_view_is_the_unblurred_noiseless_paint(tiny):
    import torch

    from lenser import s3_stream as S
    from lenser import s3_train as T
    from lenser.sim import deeplense_like as dl

    folder, spec = tiny
    B = T.Bank.from_folder(folder)
    rec = S.Recipe.from_settings(dl.SimSettings.from_dict(spec["settings"]))
    d = S.draw_paint(np.random.default_rng(4), np.zeros(6, bool), _prior(), rec, 0)
    d.update(psf_family=np.zeros(6, int), psf_fwhm=np.full(6, 1e-4), pixel_scale=np.full(6, rec.pix_scale))
    beta, an = B.maps(np.arange(6), np.array([0, 1, 2, 0, 1, 2]), torch.device("cpu"), torch.float64)
    view = T.teacher_view(beta, d, None, rec, 24, an)
    painted = S.paint(beta, d, None, rec, 24, noise=False, analytic=an) / torch.as_tensor(d["exp_time"])[:, None, None]
    np.testing.assert_allclose(view.numpy(), painted.numpy(), rtol=1e-9, atol=1e-12)


@needed
def test_film_starts_as_the_plain_network_and_losses():
    import torch

    from lenser import s3_train as T

    torch.manual_seed(0)
    m = T.FiLMResNet18(pretrained=False).eval()
    x = torch.randn(3, 1, 32, 32)
    with torch.no_grad():
        a = m(x, torch.randn(3, T.N_COND))
        b = m.net(x)
    torch.testing.assert_close(a, b)
    logits = torch.tensor([[2.0, 0.0, -1.0], [0.0, 0.0, 0.0]])
    y = torch.tensor([0, 2])
    p = logits.softmax(-1)
    want = -p[[0, 1], y].log() + ((p - torch.eye(3)[y]) ** 2).sum(-1)
    torch.testing.assert_close(T.label_loss(logits, y), want)
    assert torch.allclose(T.distill_loss(logits, p), torch.zeros(2), atol=1e-6)


@needed
def test_group_dro_upweights_the_hard_group_within_the_clip():
    import torch

    from lenser import s3_train as T

    dro = T.GroupDRO(n_groups=4, eta=0.5, ema=5)
    g = torch.tensor([0, 0, 1, 1, 2, 2, 3, 3])
    for _ in range(200):
        dro.update(torch.tensor([0.1, 0.1, 0.2, 0.2, 0.3, 0.3, 5.0, 5.0]), g)
    w = dro.w
    assert abs(float(w.sum()) - 1.0) < 1e-9
    # the hard group takes what the clip allows; the easy groups sit at the lower clip 0.25 / G (up to the
    # renormalisation's rounding)
    assert int(w.argmax()) == 3
    np.testing.assert_allclose(w[:3].numpy(), 0.25 / 4, rtol=1e-6)
    pw = dro.weights_for(g)
    assert abs(float(pw.sum()) - 1.0) < 1e-6 and float(pw[6]) > float(pw[0])


@needed
def test_train_step_runs_and_learns_on_cpu(tiny):
    import torch

    from lenser import s3_stream as S
    from lenser import s3_train as T
    from lenser.sim import deeplense_like as dl

    folder, spec = tiny
    B = T.Bank.from_folder(folder)
    rec = S.Recipe.from_settings(dl.SimSettings.from_dict(spec["settings"]))
    prior = _prior()
    sc = T.CondScaler.from_prior(prior, rec, n=500)
    bs = T.BatchSpec(batch_size=12, clean_share=0.25, paired_share=0.5)
    ts = T.TrainSpec(steps=3, warmup_steps=1, batch=bs)
    torch.manual_seed(0)
    student, teacher = T.FiLMResNet18(pretrained=False), T.FiLMResNet18(n_cond=0, pretrained=False)
    opt = torch.optim.AdamW(student.parameters(), lr=1e-3, weight_decay=ts.weight_decay)
    amp = torch.amp.GradScaler("cuda", enabled=False)
    dro = T.GroupDRO()
    rng, gen = np.random.default_rng(0), torch.Generator().manual_seed(0)
    for step in range(3):
        batch = T.make_batch(B, rng, gen, prior, rec, None, bs, sc, 0.0, torch.device("cpu"), want_teacher=True)
        r = T.train_step(student, opt, amp, batch, dro, ts, teacher=teacher)
        assert np.isfinite(r["loss"])
    assert abs(float(dro.w.sum()) - 1.0) < 1e-9


@needed
@pytest.mark.skipif(importlib.util.find_spec("pyHalo") is None, reason="needs the halo extra")
def test_bank_with_line_of_sight_needs_and_uses_its_foreground_bank(tmp_path):
    import torch

    from lenser import s3_train as T
    from lenser.sim import bank

    settings = {"num_pix": 16, "pix_scale": 0.2, "vortex_n": 4, "n_sub": 3, "noise": False, "psf_fwhm": 0.2,
                "pyhalo_los_normalization": 1.0}
    spec = {"settings": settings, "world": {}, "base_seed": 9, "split_id": 0, "n_lenses": 2, "shard_size": 2,
            "r0_share": 0.0}
    bank.build(spec, tmp_path / "t", log=lambda *_: None)
    with pytest.raises(ValueError):
        T.Bank.from_folder(tmp_path / "t")
    bank.build(dict(spec, kind="foreground"), tmp_path / "f", log=lambda *_: None)
    bank.build(dict(spec, kind="foreground", base_seed=10), tmp_path / "f2", log=lambda *_: None)
    with pytest.raises(ValueError):
        T.Bank.from_folder(tmp_path / "t", fg_folder=tmp_path / "f2")
    B = T.Bank.from_folder(tmp_path / "t", fg_folder=tmp_path / "f")
    _, an = B.maps(np.array([0, 1]), np.array([2, 0]), torch.device("cpu"))
    assert an["fg"].shape == (2, 2, 16, 16) and an["fg"].abs().max() > 0
    C = T.Bank.from_folder(tmp_path / "t", fg_folder=tmp_path / "f", cache=tmp_path / "cache")
    _, ac = C.maps(np.array([0, 1]), np.array([2, 0]), torch.device("cpu"))
    assert torch.equal(ac["fg"], an["fg"])


@needed
def test_lens_split_preserves_old_ids_and_separates_all_shifted_cells():
    import torch
    from lenser import s3_train as T

    g = torch.arange(T.N_GROUPS)
    plain = np.ones(len(g), bool)
    assert torch.equal(T.lens_groups(g, plain), g)
    shifted = g[g % 3 != 0]
    separated = T.lens_groups(shifted, np.zeros(len(shifted), bool))
    assert torch.equal(separated, torch.arange(27, 45))
    with pytest.raises(ValueError):
        T.lens_groups(g, ~plain)
    pair = T.lens_groups(torch.tensor([1, 1]), np.array([True, False]))
    dro = T.GroupDRO(n_groups=T.N_LENS_GROUPS)
    dro.update(torch.tensor([.1, 2.]), pair)
    w = dro.weights_for(pair)
    assert w[1] > w[0] and w.sum().item() == pytest.approx(1.)
