"""scripts/p6_diagnosis.py (D-155): post hoc, descriptive table of M0, M5 and K1 per v2 rung."""
import importlib.util

from conftest import REPO_ROOT


def _mod():
    spec = importlib.util.spec_from_file_location("p6_diagnosis", REPO_ROOT / "scripts" / "p6_diagnosis.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_family_names():
    m = _mod()
    assert m.family("F3_lens_large") == "F3" and m.family("N1_lumpy_source") == "N1"
    assert m.family("N2_psf_0.3_noise_x3") == "N2" and m.family("R4a") == "R4a" and m.family("R0") == "R0"


def test_build_copies_inputs_and_labels_coverage():
    m = _mod()
    res = m.build(REPO_ROOT)
    rows = {r["rung"]: r for r in res["rows"]}
    assert rows["F3_lens_large"]["m5_coverage"] == "covered" and rows["F4_cosmos"]["m5_coverage"] == "unseen"
    assert "k1" in rows["F4_cosmos"] and "k1" not in rows["F4_cosmos_twin"]
    assert abs(res["m5_clean_training_share"] - 0.25 ** 3) < 1e-12
    page = m.page(res)
    assert page.startswith("# P6 diagnosis (POST HOC, descriptive)") and "F3_lens_large" in page
