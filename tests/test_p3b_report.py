"""Tests for scripts/p3b_report.py."""

from conftest import REPO_ROOT, load_module

R = load_module("scripts/p3b_report.py", "p3b_report")


def test_committed_p3b_page_is_up_to_date(monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    assert R.main(["--check"]) == 0


def test_power_section_renders():
    doc = {"results": {"alpha_holm_first_step": 0.0025,
                       "accuracy_halfwidth": {"1000": {"0.6": 0.0175, "0.8": 0.0142}},
                       "ece_noise_floor": {"1000": {"beta_5_1": {"median": 0.015, "q95": 0.021}}},
                       "mcnemar_power": {"1000": {"disc_0.1_delta_0.02": {"alpha": 0.93, "alpha_holm": 0.63}}}}}
    from pathlib import Path
    text = "\n".join(R.render_power(Path("results/p4/power_v1.json"), doc))
    assert "| 1000 | 0.0175 / 0.0142 | beta_5_1: 0.0150, 0.0210 |" in text
    assert "disc_0.1_delta_0.02: 0.93 / 0.63" in text


def test_superseded_files_are_labelled():
    from pathlib import Path
    out = R.labelled(lambda p, d: ["## title", "body"], Path("results/p3b/p3b_information_pyhalo_v2.json"), {})
    assert out[0] == "## title" and "SUPERSEDED" in out[2]
    clean = R.labelled(lambda p, d: ["## title", "body"], Path("results/p3b/other.json"), {})
    assert clean == ["## title", "body"]
