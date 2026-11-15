import re

import pytest

from lenser import provenance


def test_collect_has_all_required_keys(tmp_repo):
    prov = provenance.collect(seed=1, config={"a": 1}, dataset_version="v0", repo_root=tmp_repo)
    assert provenance.missing_keys(prov) == []
    assert re.fullmatch(r"[0-9a-f]{40}", prov["git_commit"])
    assert prov["git_dirty"] is False
    assert prov["packages"]["numpy"] is not None


def test_dirty_tree_is_detected(tmp_repo):
    (tmp_repo / "README").write_text("changed\n")
    prov = provenance.collect(seed=1, config={}, dataset_version="v0", repo_root=tmp_repo)
    assert prov["git_dirty"] is True


def test_untracked_files_do_not_count_as_dirty(tmp_repo):
    (tmp_repo / "new_results.json").write_text("{}")
    assert provenance.git_is_dirty(tmp_repo) is False


def test_env_commit_override(monkeypatch, tmp_path):
    monkeypatch.setenv("LENSER_GIT_COMMIT", "a" * 40)
    assert provenance.git_commit(tmp_path) == "a" * 40
    assert provenance.git_is_dirty(tmp_path) is False


def test_config_hash_ignores_key_order():
    assert provenance.config_sha256({"a": 1, "b": 2}) == provenance.config_sha256({"b": 2, "a": 1})
    assert provenance.config_sha256({"a": 1}) != provenance.config_sha256({"a": 2})


@pytest.mark.parametrize("seed", [None, "1", 1.0, True])
def test_seed_must_be_int(tmp_repo, seed):
    with pytest.raises(TypeError):
        provenance.collect(seed=seed, config={}, dataset_version="v0", repo_root=tmp_repo)


def test_dataset_version_required(tmp_repo):
    with pytest.raises(ValueError):
        provenance.collect(seed=0, config={}, dataset_version="", repo_root=tmp_repo)


def test_missing_package_is_none():
    assert provenance.package_versions(["definitely-not-a-real-package-xyz"]) == {
        "definitely-not-a-real-package-xyz": None
    }
