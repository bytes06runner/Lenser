"""D-074: the information-limit configs for the SEALED ladder match the ladder and the pre-registration (§4).

Every ladder rung is covered exactly once; each variant renders with exactly its rung's simulator settings and the
ladder's seeds (so image i of class c is the sealed image i); subset sizes, line-of-sight samples and nuisance sets
are the pre-registered ones. Nothing is run here."""

from pathlib import Path

import pytest
import yaml

from conftest import REPO_ROOT, load_module, sim_extra

CONFIGS = sorted((REPO_ROOT / "configs").glob("p4_info_sealed_v1_*.yaml"))
LOS_N, LOS_M = 250, 128                    # D-065


@pytest.fixture(scope="module")
def ladder():
    from lenser import ladder as L

    return L.load_ladder(REPO_ROOT / "configs/p4_ladder_v1.yaml")


@pytest.fixture(scope="module")
def info():
    return load_module("scripts/p3_information.py", "p3_information_sealed_check")


def _cfg(path: Path) -> dict:
    return yaml.safe_load(path.read_text())


@sim_extra
def test_every_rung_exactly_once(ladder):
    seen = [r for p in CONFIGS for r in _cfg(p)["variants"]]
    assert sorted(seen) == sorted(ladder["rungs"])
    assert len(seen) == len(set(seen))


@sim_extra
@pytest.mark.parametrize("path", CONFIGS, ids=lambda p: p.stem)
def test_config_matches_ladder_and_preregistration(path, ladder, info):
    from lenser import information as I
    from lenser import ladder as L
    from lenser.registry import check_config_against_registry, load_registry

    cfg = _cfg(path)
    info.validate_config(cfg)
    check_config_against_registry({"name": cfg["name"], "base_seed": cfg["base_seed"],
                                   "splits": {cfg["split"]: {"split_id": cfg["split_id"]}}}, load_registry())
    assert (cfg["base_seed"], cfg["split"], cfg["split_id"], cfg["preset"]) == \
        (ladder["base_seed"], ladder["split"], ladder["split_id"], ladder["preset"])
    assert not cfg.get("overrides") and not ladder.get("overrides")
    assert cfg["prior_aware"] is True
    spec = ladder["information"]
    for name, ov in cfg["variants"].items():
        settings, vcfg, record, _ = info.variant_settings(cfg, ov)
        rung = L.rung(ladder, name)
        assert settings.to_dict() == rung.settings.to_dict(), name           # same images as the sealed set
        assert record == rung.record, name
        los = rung.settings.pyhalo_los_normalization > 0
        expected_n = LOS_N if los else (ladder["n_per_class"] if name in spec["all_images"] else
                                        spec["first_n_per_class"])
        assert int(cfg["n_per_class"]) == expected_n, name
        assert int(vcfg.get("los_samples", 0)) == (LOS_M if los else 0), name
        wanted = I.IMAGE_SOURCE_NUISANCE if name in spec["nuisance_image_source"] else I.DEFAULT_NUISANCE
        assert info._nuisance(cfg) == wanted, name
        assert int(cfg["refit_max_nfev"]) == int(spec["refit_max_nfev"])
    if "classes" in cfg:      # only for rungs that change nothing but the cdm class (F5): the rest equals R0
        assert cfg["classes"] == ["cdm"]
        for name in cfg["variants"]:
            s = L.rung(ladder, name).settings
            assert s.substructure_model == "pyhalo_cdm" and s.pyhalo_los_normalization == 0, name


def test_sealed_information_runs_need_the_prereg_tag(tmp_repo):
    """Re-audit 2026-11-21 M2: a sealed-set information config is refused before prereg-v1, allowed after;
    design runs (not paired with the ladder) are never refused."""
    import pytest

    from conftest import git, load_module

    mod = load_module("scripts/p3_information.py", "p3_information_guard")
    sealed = {"name": "p4_info_sealed_v1_a2", "pairs_with": "p4_ladder_v1_R0/test"}
    with pytest.raises(SystemExit, match="prereg-v1"):
        mod.require_prereg_tag_for_sealed(sealed, tmp_repo)
    mod.require_prereg_tag_for_sealed({"name": "design", "pairs_with": "p3_baselines_sim_v1/test"}, tmp_repo)
    git(tmp_repo, "tag", "prereg-v1")
    mod.require_prereg_tag_for_sealed(sealed, tmp_repo)


def test_every_sealed_information_config_is_guarded():
    import yaml

    from conftest import REPO_ROOT, load_module

    mod = load_module("scripts/p3_information.py", "p3_information_guard2")
    for f in sorted((REPO_ROOT / "configs").glob("p4_info_sealed_v1_*.yaml")):
        assert yaml.safe_load(f.read_text())["pairs_with"].startswith(mod.SEALED_PAIRING_PREFIX), f.name


def test_guard_cannot_be_bypassed_by_editing_the_pairing_text(tmp_repo):
    """Re-check 2026-11-21 row 18: the guard is keyed on the sealed random streams, not only on pairs_with."""
    import pytest
    import yaml

    from conftest import REPO_ROOT, load_module

    mod = load_module("scripts/p3_information.py", "p3_information_guard3")
    a1 = yaml.safe_load((REPO_ROOT / "configs/p4_info_sealed_v1_a1.yaml").read_text())
    for pw in (" p4_ladder_v1_R0/test", "something_else/test", ""):
        with pytest.raises(SystemExit, match="prereg-v1"):
            mod.require_prereg_tag_for_sealed(dict(a1, pairs_with=pw), tmp_repo)


def test_oracle_script_uses_the_same_guard_and_prefix_is_case_insensitive(tmp_repo):
    """D-085 check L-6, L-7: the oracle S/N script refuses sealed lenses before the tag; an upper-case pairing text or
    a config without pairs_with gets the guard's own message, not a KeyError."""
    import pytest

    from conftest import REPO_ROOT
    from lenser.registry import require_prereg_tag_for_sealed

    assert "require_prereg_tag_for_sealed(cfg" in (REPO_ROOT / "scripts/p3_oracle_snr.py").read_text()
    for cfg in ({"name": "x", "pairs_with": "P4_LADDER_v1_R0/test"}, {"name": "y", "base_seed": 20261201, "split_id": 4}):
        with pytest.raises(SystemExit, match="prereg-v1"):
            require_prereg_tag_for_sealed(cfg, tmp_repo)
    require_prereg_tag_for_sealed({"name": "z", "base_seed": "not a number"}, tmp_repo)  # design run, other stream
