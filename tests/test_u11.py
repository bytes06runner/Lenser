"""lenser.u11 (amendment A3; D-100): real-image preparation and label-free analyses, on synthetic inputs."""

import numpy as np
import pytest

from conftest import sim_extra
from lenser import u11 as U


@sim_extra
def test_sersic_light_fit_recovers_a_known_galaxy_and_ignores_the_arc_annulus():
    rng = np.random.default_rng(0)
    n, s = 188, 0.04
    truth = U._sersic_model(n, s, 0.1)([np.log(5.0), 0.9, 3.5, 0.1, -0.05, 0.02, -0.01, 0.0])
    c = (np.arange(n) - (n - 1) / 2) * s
    yy, xx = np.meshgrid(c, c, indexing="ij")
    arc = 0.4 * np.exp(-0.5 * ((np.hypot(xx, yy) - 1.2) / 0.05) ** 2) * (xx > 0)    # bright arc at theta_E = 1.2"
    sci = truth + arc + 0.02 + rng.normal(0, 0.01, (n, n))
    light, info = U.fit_sersic_light(sci, np.full((n, n), 1e4), s, theta_e=1.2)
    outside = np.abs(np.hypot(xx, yy) - 1.2) > 0.7
    assert np.max(np.abs(light - truth)[outside]) < 0.05 * truth.max()
    assert info["params"]["n_sersic"] == pytest.approx(3.5, abs=0.5) and abs(info["params"]["constant"] - 0.02) < 0.01
    resid = sci - light
    assert resid[np.abs(np.hypot(xx, yy) - 1.2) < 0.05].mean() > 0.1               # the arc survives the subtraction


@sim_extra
def test_model_input_has_the_r0_grid_and_range():
    img = np.random.default_rng(1).random((188, 188))
    x = U.to_model_input(img, 0.04, 188)
    assert x.shape == (150, 150) and x.dtype == np.float32 and x.min() == 0.0 and x.max() == 1.0
    big = np.random.default_rng(2).random((300, 300))
    big[0, 0] = 1e6                                                               # outside the 76-pixel field
    y = U.to_model_input(big, 0.1, 76, normalise="clip")
    assert y.shape == (150, 150) and 0.0 <= y.min() and y.max() <= 1.0
    with pytest.raises(ValueError):
        U.to_model_input(img, 0.04, 187)


def test_exclusions_look_only_at_the_central_radius():
    img, w = np.ones((188, 188)), np.ones((188, 188))
    assert U.excluded(img, w, 0.04) is None
    w2 = w.copy()
    w2[0, 0] = 0                                                                  # corner: outside 3 arcsec
    assert U.excluded(img, w2, 0.04) is None
    w2[94, 94] = 0
    assert "zero weight" in U.excluded(img, w2, 0.04)
    img2 = img.copy()
    img2[90, 100] = np.nan
    assert "non-finite" in U.excluded(img2, w, 0.04)


def test_dihedral_views_and_symmetry_bound():
    img = np.arange(16.0).reshape(4, 4)
    v = U.dihedral_views(img)
    assert v.shape == (8, 4, 4) and len({x.tobytes() for x in v}) == 8
    p = np.zeros((2, 8, 3))
    p[0, :, 1] = 0.9; p[0, :, 0] = 0.1                                            # image 0: always class 1, confident
    p[1, :6, 2] = 0.95; p[1, :6, 0] = 0.05; p[1, 6:, 0] = 0.97; p[1, 6:, 2] = 0.03   # image 1: 6 vs 2, confident
    r = U.symmetry_summary(p, threshold=0.9, labels=np.array([1, 0]))
    assert r["error_lower_bound"] == pytest.approx((0 + 2 / 8) / 2)
    assert r["share_confident_inconsistent"] == 0.5
    assert r["true_error_over_views"] == pytest.approx((0 + 6 / 8) / 2)
    assert r["true_error_over_views"] >= r["error_lower_bound"]


def test_scores_and_agreement():
    z = np.array([[10.0, 0, 0], [0.1, 0, 0]])
    e = U.energy(z)
    assert e[0] < e[1]                                                            # confident = less unfamiliar
    rng = np.random.default_rng(3)
    f = np.r_[rng.normal(0, 1, (200, 4)), rng.normal(5, 1, (200, 4))]
    y = np.r_[np.zeros(200), np.ones(200)]
    m = U.MahalanobisScorer(f, y)
    near, far = m.score(rng.normal(0, 1, (50, 4))), m.score(rng.normal(20, 1, (50, 4)))
    assert U.auroc(far, near) == 1.0
    same = np.tile(np.array([[0.7, 0.2, 0.1]]), (3, 5, 1))
    assert np.allclose(U.mutual_information(same), 0.0)
    assert U.cohen_kappa([0, 1, 2, 1], [0, 1, 2, 1]) == 1.0 and U.cohen_kappa([0, 0, 1, 1], [0, 1, 0, 1]) == 0.0
    assert U.cohen_kappa([1, 1, 1], [1, 1, 1]) is None                            # 0/0: undefined (D-111, D-112)
    assert U.bootstrap_mean(np.array([1.0, np.nan, 3.0]), 50)["n_non_finite"] == 1


def test_euclid_reader_places_the_lens_light_model_on_the_full_grid(tmp_path):
    import io
    import zipfile

    pytest.importorskip("astropy")
    from astropy.io import fits

    vis = np.random.default_rng(4).random((300, 300))
    hdus = fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(vis, name="VIS_FLUX"), fits.ImageHDU(vis * 0 + 0.1, name="VIS_RMS")])
    b = io.BytesIO(); hdus.writeto(b)
    ll = fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(np.ones((150, 150)), name="VIS")])
    b2 = io.BytesIO(); ll.writeto(b2)
    zp = tmp_path / "lens.zip"
    with zipfile.ZipFile(zp, "w") as z:
        z.writestr("lens/L1/L1.fits", b.getvalue())
        z.writestr("lens/L1/result/lens_light.fits", b2.getvalue())
        z.writestr("lens/L2/L2.fits", b.getvalue())
    with zipfile.ZipFile(zp) as z:
        a = U.euclid_from_zip(z, "L1")
        assert np.allclose(a["vis"], vis) and np.all(a["lens_light"][75:225, 75:225] == 1.0)
        assert np.isnan(a["lens_light"][0, 0]) and U.euclid_from_zip(z, "L2")["lens_light"] is None
        assert U.euclid_from_zip(z, "L3") is None


def test_inference_views_match_the_protocol_views():
    from conftest import load_module

    inf = load_module("scripts/u11_infer.py", "u11_infer")
    X = np.random.default_rng(5).random((3, 6, 6))
    V = inf.view_stack(X)
    for i in range(3):
        assert np.array_equal(V[:, i], U.dihedral_views(X[i]))


def test_penultimate_features_are_the_last_linear_layer_input():
    torch = pytest.importorskip("torch")
    pytest.importorskip("torchvision")
    from conftest import load_module
    from lenser.models import build_model

    inf = load_module("scripts/u11_infer.py", "u11_infer2")
    torch.manual_seed(0)
    m = build_model("resnet18", pretrained=False)
    X = np.random.default_rng(6).random((5, 32, 32)).astype(np.float32)
    z, f = inf.logits_and_features(m, X, 0.5, 0.25, torch.device("cpu"), batch_size=2)
    assert z.shape == (5, 3) and f.shape == (5, 512)
    np.testing.assert_allclose(f @ m.fc.weight.detach().numpy().T + m.fc.bias.detach().numpy(), z, rtol=1e-4, atol=1e-4)


def test_unit_summary_on_a_constructed_ensemble():
    n = 40
    rng = np.random.default_rng(7)
    z = np.zeros((8, n, 3))
    z[:, :, 0] = 6.0                                        # every view says "no substructure", confidently
    z[:4, :10, 1] = 12.0                                    # first 10 images: half of the views say "cdm"
    s = U.unit_summary([z, z.copy()], threshold=0.9, n_boot=200, seed=1, labels=np.zeros(n, int))
    assert s["error_lower_bound"]["mean"] == pytest.approx(10 / 40 * 0.5)
    assert s["confident_inconsistent"]["mean"] == pytest.approx(10 / 40)
    assert s["symmetry"]["true_error_over_views"] == pytest.approx(10 / 40 * 0.5)
    assert s["mutual_information"]["mean"] == pytest.approx(0.0, abs=1e-9)    # identical members
    assert s["abstain_share"]["mean"] == 0.0 and s["confident_substructure_share"]["mean"] == pytest.approx(0.25)
    assert s["error_lower_bound"]["lo"] <= s["error_lower_bound"]["mean"] <= s["error_lower_bound"]["hi"]


def test_analysis_script_end_to_end_on_synthetic_outputs(tmp_repo, entry, tmp_path):
    import hashlib

    from conftest import REPO_ROOT, load_module
    from lenser import provenance
    from lenser.results_io import read_results, write_results

    an = load_module("scripts/u11_analyse.py", "u11_analyse")
    rng = np.random.default_rng(8)
    files = {}

    def put(key, **arrays):
        p = tmp_path / (key.replace("/", "__") + ".npz")
        np.savez(p, **arrays)
        files[key] = {"path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}

    for arch in ("resnet18", "resnet18_pt", "vit_tiny"):
        for s in (0, 1):
            tag = f"{arch}__s{s}"
            yv = np.repeat(np.arange(3), 30)
            put(f"r0val/{tag}", logits=rng.normal(0, 1, (90, 3)) + 3 * np.eye(3)[yv], features=rng.normal(0, 1, (90, 4)) + yv[:, None],
                labels=yv)
            for sample, n in (("H1/primary", 12), ("H0/primary", 8)):
                put(f"{sample}/{tag}", ids=np.array(["J0946+1006"] + [f"X{i}" for i in range(n - 1)]),
                    logits_views=rng.normal(0, 2, (8, n, 3)), features=rng.normal(3, 1, (n, 4)))
            # every model gives class 1 to every image: Cohen's kappa is 0/0 and must be stored as None (D-111)
            put(f"H1n/primary/{tag}", ids=np.array([f"N{i}" for i in range(5)]),
                logits_views=np.tile(np.array([0.0, 9.0, 0.0]), (8, 5, 1)), features=rng.normal(3, 1, (5, 4)))
            put(f"E1/primary/{tag}", ids=np.array([f"E{i}" for i in range(10)]),
                logits_views=rng.normal(0, 2, (8, 10, 3)), features=rng.normal(3, 1, (10, 4)))
            put(f"E0/primary/{tag}", ids=np.array([f"E{i}" for i in range(12)]),
                logits_views=rng.normal(0, 2, (8, 12, 3)), features=rng.normal(3, 1, (12, 4)))
            for r in ("R0", "R4a", "R4b", "F7_hst_f160w", "F7_euclid_vis"):
                put(f"rung/{r}/{tag}", labels=np.repeat(np.arange(3), 5), lens=np.arange(15),
                    logits_views=rng.normal(0, 2, (8, 15, 3)), features=rng.normal(0, 1, (15, 4)))
    prov = provenance.collect(seed=0, config={}, dataset_version="t", entry_point=entry, repo_root=tmp_repo)
    write_results(tmp_path / "prepared.json", results={"E1m_ids": ["E1", "E4", "E7"]}, provenance=prov)
    prepared = {"path": str(tmp_path / "prepared.json"),
                "sha256": hashlib.sha256((tmp_path / "prepared.json").read_bytes()).hexdigest()}
    write_results(tmp_path / "infer.json", results={"files": files, "prepared": prepared}, provenance=prov)
    pfiles = {}                                  # P5-style logits on two sealed rungs (abstention on every rung)
    for rung in ("R0", "F1_psf_0.2"):
        for arch in ("resnet18", "resnet18_pt", "vit_tiny"):
            for s in (0, 1):
                p = tmp_path / f"p5_{rung}_{arch}_{s}.npz"
                np.savez(p, logits=rng.normal(0, 2, (15, 3)), labels=np.repeat(np.arange(3), 5), lens=np.arange(15))
                pfiles[f"{rung}/{arch}__s{s}"] = {"path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    write_results(tmp_path / "predict.json", results={"files": pfiles}, provenance=prov)
    out = tmp_path / "analysis.json"
    an.main([str(REPO_ROOT / "configs/u11_protocol_v1.yaml"), str(tmp_path / "infer.json"), str(out), "--allow-dirty",
             "--predict", str(tmp_path / "predict.json")])
    r = read_results(out)["results"]
    assert set(r["thresholds"]) == {"resnet18_scratch", "resnet18_pt", "vit_tiny"}
    assert "H1/primary" in r["samples"] and "rung/R0" in r["rungs"]
    assert "true_error_over_views" in r["rungs"]["rung/R0"]["vit_tiny"]["symmetry"]
    assert "H1/primary vs H0/primary|vit_tiny" in r["ood_auroc"] and "H1/primary" in r["context"]
    assert all(v["kappa"] is None and v["agreement"] == 1.0 for v in r["kappa"]["H1n/primary"].values())
    assert ["kappa", "H1n/primary", "resnet18_pt|resnet18_scratch", "kappa"] in r["undefined"]
    assert len(r["undefined"]) == 3                                               # only the 0/0 kappas
    # D-112: per member, the E1m sub-sample, abstention on every rung, recorded inputs
    assert set(r["members"]["H1/primary"]) == {f"{a}__s{s}" for a in ("resnet18", "resnet18_pt", "vit_tiny") for s in (0, 1)}
    assert r["subsamples"]["E1m/primary"]["n_images"] == 3 and r["samples"]["E1m/primary"]["vit_tiny"]["n_images"] == 3
    assert "E1m/primary vs rung/F7_euclid_vis|vit_tiny" in r["ood_auroc"]
    assert set(r["abstention_all_rungs"]) == {"R0", "F1_psf_0.2"}
    assert r["abstention_all_rungs"]["R0"]["vit_tiny"]["n_members"] == 2
    assert set(r["inputs"]) == {"infer", "prepared", "predict"}
    # D-113: E0m controls of the E1m lenses, the pair E1m vs E0m, per-member OOD and every-rung abstention
    assert r["subsamples"]["E0m/primary"]["n_images"] == 3
    assert "E1m/primary vs E0m/primary|vit_tiny" in r["ood_auroc"]
    assert "E1m/primary vs E0m/primary|vit_tiny__s1" in r["members_ood_auroc"]
    assert set(r["members_ood"]["H1/primary"]) == set(r["members"]["H1/primary"])
    assert set(r["members_abstention_all_rungs"]["R0"]) == {f"{a}__s{s}" for a in ("resnet18", "resnet18_pt", "vit_tiny") for s in (0, 1)}
    with pytest.raises(SystemExit, match="non-finite value"):
        an.check_finite({"a": [1.0, float("inf")]})
    with pytest.raises(SystemExit, match="never overwritten"):
        an.main([str(REPO_ROOT / "configs/u11_protocol_v1.yaml"), str(tmp_path / "infer.json"), str(out)])


def test_hst_member_choice_prefers_the_combined_sky_cell_cutout(tmp_path):
    import io
    import zipfile

    pytest.importorskip("astropy")
    from astropy.io import fits

    def fits_bytes(v):
        b = io.BytesIO()
        fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(np.full((4, 4), v), name="SCI"),
                      fits.ImageHDU(np.ones((4, 4)), name="WHT")]).writeto(b)
        return b.getvalue()

    zp = tmp_path / "t.zip"
    with zipfile.ZipFile(zp, "w") as z:
        z.writestr("hst_cutout_skycell-b_acs_wfc_f814w.fits", fits_bytes(2.0))
        z.writestr("hst_cutout_skycell-a_acs_wfc_f814w.fits", fits_bytes(1.0))
        z.writestr("hst_combined_skycells-x_acs_wfc_f814w.fits", fits_bytes(3.0))
        z.writestr("hst_cutout_skycell-a_wfc3_ir_f160w_coarse.fits", fits_bytes(9.0))
    assert U.hst_from_zip(zp, "_acs_wfc_f814w.fits")[0][0, 0] == 3.0
    assert U.hst_from_zip(zp, "_wfc3_ir_f160w.fits") is None                 # the coarse product does not match
    zp2 = tmp_path / "t2.zip"
    with zipfile.ZipFile(zp2, "w") as z:
        z.writestr("hst_cutout_skycell-b_acs_wfc_f814w.fits", fits_bytes(2.0))
        z.writestr("hst_cutout_skycell-a_acs_wfc_f814w.fits", fits_bytes(1.0))
    assert U.hst_from_zip(zp2, "_acs_wfc_f814w.fits")[0][0, 0] == 1.0       # first in name order
