"""Offline tests for scripts/p2_source_check.py (no network; astropy part skipped if absent)."""

import math

import numpy as np
import pytest
import yaml

from conftest import REPO_ROOT, load_module

sc = load_module("scripts/p2_source_check.py", "p2_source_check")


def test_find_pattern_reports_line_numbers():
    text = "a = 1\nself.image_real = self.image_model + self.image_model\nb = 2\n"
    assert sc.find_pattern(text, r"self\.image_real\s*=\s*self\.image_model\s*\+\s*self\.image_model") == [2]
    assert sc.find_pattern(text, r"nothing") == []


def test_count_list_items():
    text = "x = 1\narr = [2,3, 5 ,7,]\n"
    assert sc.count_list_items(text, r"^arr = \[([^\]]*)\]") == 4
    assert sc.count_list_items("no list", r"^arr = \[([^\]]*)\]") is None


def test_theta_e_point_mass_scales_as_sqrt_mass():
    d = 1.0e25
    t1 = sc.theta_e_point_mass(1.0e40, d, 2 * d, d)
    t4 = sc.theta_e_point_mass(4.0e40, d, 2 * d, d)
    assert t4 == pytest.approx(2 * t1)


def test_theta_e_point_mass_known_value():
    # theta_E^2 = 4GM/c^2 * D_LS/(D_L D_S); choose D_L = D_S = 2 D_LS = 2 D
    G, c, M, D = 6.67430e-11, 299792458.0, 2.0e41, 3.0e25
    expected = math.sqrt(4 * G * M / c**2 * D / (4 * D * D)) * 180 / math.pi * 3600
    assert sc.theta_e_point_mass(M, 2 * D, 2 * D, D) == pytest.approx(expected)


def test_power_law_sampler_matches_analytic_median():
    # For dN/dm ~ m^beta, the CDF is (m^(b+1) - lo^(b+1)) / (hi^(b+1) - lo^(b+1)) with b = beta.
    rng = np.random.default_rng(0)
    beta, lo, hi = -1.9, 1e6, 1e10
    m = sc.sample_power_law(rng, 200_000, lo, hi, beta)
    assert m.min() >= lo and m.max() <= hi
    k = beta + 1
    median = (lo**k + 0.5 * (hi**k - lo**k)) ** (1 / k)
    assert np.median(m) == pytest.approx(median, rel=0.02)


def test_shallower_slope_gives_heavier_subhalos():
    s = {b: np.median(sc.sample_power_law(np.random.default_rng(1), 50_000, 1e6, 1e10, b)) for b in (-0.9, -1.9)}
    assert s[-0.9] > 10 * s[-1.9]


def test_mass_function_summary_keys():
    out = sc.mass_function_summary(np.array([1e6, 1e8, 1e9, 1e10]), [1e8, 1e9])
    assert set(out["fraction_above"]) == {"1e+08", "1e+09"}
    assert out["fraction_above"]["1e+08"] == pytest.approx(0.5)


def test_config_is_well_formed():
    cfg = yaml.safe_load((REPO_ROOT / "configs/p2_source_check.yaml").read_text())
    assert len(cfg["deeplensesim"]["commit"]) == 40
    for name, (rel, regex) in cfg["deeplensesim"]["patterns"].items():
        assert rel in cfg["deeplensesim"]["files"], name
        sc.find_pattern("", regex)  # every regex compiles
    assert all(link["url"].startswith("https://") for link in cfg["links"])


def test_einstein_radius_section_runs_offline_if_astropy_present():
    pytest.importorskip("astropy")
    cfg = yaml.safe_load((REPO_ROOT / "configs/p2_source_check.yaml").read_text())
    out = sc.check_einstein_radius(cfg["einstein_radius"])
    # luminosity distances are larger than angular-diameter ones, so DeepLenseSim's radius is smaller
    assert out["theta_E_deeplensesim_arcsec"] < out["theta_E_angular_diameter_arcsec"]


def test_numeric_config_values_are_numbers_not_strings():
    # PyYAML (YAML 1.1) reads "1.0e12" as a string; the config must use "1.0e+12".
    cfg = yaml.safe_load((REPO_ROOT / "configs/p2_source_check.yaml").read_text())
    for section in ("einstein_radius", "subhalo_mass_function"):
        for key, value in cfg[section].items():
            vals = value if isinstance(value, list) else [value]
            assert all(isinstance(v, (int, float)) for v in vals), (section, key, value)


def test_mass_function_section_accepts_string_numbers():
    cfg = {"seed": 3, "n_draws": 1000, "m_min": "1.0e6", "m_max": "1.0e10",
           "slope_code": -0.9, "slope_docstring": -1.9, "thresholds_msun": ["1.0e8"]}
    out = sc.check_mass_function(cfg)
    assert out["slope_code"]["median_msun"] > out["slope_docstring"]["median_msun"]


# ---------------- p2_report ----------------

rp2 = load_module("scripts/p2_report.py", "p2_report")


def test_committed_p2_evidence_page_is_up_to_date(monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    assert rp2.main(["--check"]) == 0


def test_p2_report_rejects_unexplained_patterns(monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    from lenser.results_io import read_results
    doc = read_results(rp2.SOURCE)
    doc["results"]["deeplensesim"]["patterns"]["new_unexplained"] = {"file": "x", "regex": "y", "found": False, "lines": []}
    with pytest.raises(rp2.ReportError):
        rp2.render(doc)


def test_p2_report_inventory_section_renders():
    doc = {"provenance": {"git_commit": "a" * 40, "git_dirty": False},
           "results": {"source": {"kaggle_ref": "x/y", "kaggle_licence_field": "unknown"},
                       "archive": {"path": "d.zip", "bytes": 10, "sha256": "f" * 64},
                       "manifest": {"path": "data/manifests/m.sha256", "n_lines": 2, "sha256": "e" * 64},
                       "n_files": 2, "total_bytes": 20, "n_refused_pickle": 0,
                       "shapes": {"(4, 4)": 2}, "dtypes": {"float64": 2},
                       "duplicates_within_split": {"train": 0}, "duplicates_across_splits": {},
                       "counts": {"train/no": 2}, "value_range": {"train/no": {"min": 0.0, "max": 1.0}},
                       "corner_std": {"train/no": {"n": 2, "median": 0.1, "fraction_exactly_zero": 0.0}}}}
    text = "\n".join(rp2.render_inventory(doc))
    assert "x/y" in text and "| train/no | 2 |" in text and "none" in text
