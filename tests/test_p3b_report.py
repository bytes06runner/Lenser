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
    assert out[0].startswith("## title") and "p3b_information_pyhalo_v2.json" in out[0] and "SUPERSEDED" in out[2]
    clean = R.labelled(lambda p, d: ["## title", "body"], Path("results/p3b/other.json"), {})
    assert clean == ["## title — `other.json`", "body"]


def test_partly_superseded_variants_are_labelled_at_their_headings():
    from pathlib import Path
    body = ["## Info", "### Variant `R0` (overrides: `{}`)", "x", "### Variant `F5_pyhalo_sigma_0.01` (overrides: `{}`)"]
    out = R.labelled(lambda p, d: body, Path("results/p4/p4_design_severities_v3.json"), {})
    r0 = next(l for l in out if "`R0`" in l)
    f5 = next(l for l in out if "`F5_" in l)
    assert "SUPERSEDED" not in r0 and "SUPERSEDED" in f5


def test_committed_page_labels_every_superseded_variant_and_has_unique_h2(monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    text = R.render(REPO_ROOT)
    h2 = [l for l in text.splitlines() if l.startswith("## ")]
    assert len(h2) == len(set(h2))
    in_v3 = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_v3 = "p4_design_severities_v3.json" in line
        if in_v3 and line.startswith("### Variant `F5_"):
            assert "SUPERSEDED" in line


def test_cosmos_file_is_resolved_against_root(tmp_path, monkeypatch):
    """F15: the root holds only v2, the cwd only v1; the page must show v2."""
    import shutil
    root, cwd = tmp_path / "root", tmp_path / "cwd"
    for base, name in ((root, "cosmos_inventory_v2.json"), (cwd, "cosmos_inventory_v1.json")):
        (base / "results/p3b").mkdir(parents=True)
        shutil.copy(REPO_ROOT / "results/p3b" / name, base / "results/p3b" / name)
    monkeypatch.chdir(cwd)
    text = R.render(root)
    assert "`cosmos_inventory_v2.json`" in text and "cosmos_inventory_v1.json" not in text


def test_unknown_candidate_file_fails_closed(tmp_path, monkeypatch):
    from pathlib import Path

    import pytest
    (tmp_path / "results/p4").mkdir(parents=True)
    (tmp_path / "results/p4/p4_design_severities_v9.json").write_text("{}")
    monkeypatch.setattr(R, "DESIGN_CANDIDATES", [Path("results/p4/p4_design_severities_v9.json"), *R.DESIGN_CANDIDATES])
    with pytest.raises(R.ReportError):
        R.check_status(tmp_path)
