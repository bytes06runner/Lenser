import re

import pytest

from lenser import provenance


def _collect(repo, entry, **kw):
    args = dict(seed=1, config={"a": 1}, dataset_version="v0", entry_point=entry, repo_root=repo)
    args.update(kw)
    return provenance.collect(**args)


def test_collect_has_all_required_keys_and_valid_types(tmp_repo, entry):
    prov = _collect(tmp_repo, entry)
    assert provenance.missing_keys(prov) == []
    assert provenance.type_problems(prov) == []
    assert re.fullmatch(r"[0-9a-f]{40}", prov["git_commit"])
    assert prov["git_dirty"] is False
    assert prov["entry_point"]["path"] == "scripts/run.py"
    assert prov["entry_point"]["clean"] is True
    assert prov["packages"]["numpy"] is not None


def test_edited_tracked_file_is_dirty(tmp_repo, entry):
    (tmp_repo / "README").write_text("changed\n")
    assert _collect(tmp_repo, entry)["git_dirty"] is True


def test_untracked_results_file_is_not_dirty(tmp_repo, entry):
    (tmp_repo / "results").mkdir()
    (tmp_repo / "results" / "new.json").write_text("{}")
    assert _collect(tmp_repo, entry)["git_dirty"] is False


def test_untracked_code_file_is_dirty(tmp_repo, entry):
    (tmp_repo / "scripts" / "helper.py").write_text("x = 1\n")
    assert provenance.git_is_dirty(tmp_repo) is True


def test_uncommitted_entry_point_is_dirty(tmp_repo):
    (tmp_repo / "notes").mkdir()
    new = tmp_repo / "notes" / "new_eval.py"  # outside CODE_DIRS, still caught via entry_point
    new.write_text("print(1)\n")
    prov = _collect(tmp_repo, new)
    assert prov["entry_point"]["tracked"] is False
    assert prov["git_dirty"] is True


def test_env_variable_no_longer_overrides_commit(tmp_repo, entry, monkeypatch):
    monkeypatch.setenv("LENSER_GIT_COMMIT", "0" * 40)
    (tmp_repo / "README").write_text("changed\n")
    prov = _collect(tmp_repo, entry)
    assert prov["git_commit"] != "0" * 40
    assert prov["git_dirty"] is True


def test_config_hash_ignores_key_order():
    assert provenance.config_sha256({"a": 1, "b": 2}) == provenance.config_sha256({"b": 2, "a": 1})
    assert provenance.config_sha256({"a": 1}) != provenance.config_sha256({"a": 2})


@pytest.mark.parametrize("seed", [None, "1", 1.0, True])
def test_seed_must_be_int(tmp_repo, entry, seed):
    with pytest.raises(TypeError):
        _collect(tmp_repo, entry, seed=seed)


def test_dataset_version_required(tmp_repo, entry):
    with pytest.raises(ValueError):
        _collect(tmp_repo, entry, dataset_version="")


def test_type_problems_catch_placeholders(tmp_repo, entry):
    prov = _collect(tmp_repo, entry)
    fake = {k: None for k in provenance.REQUIRED_KEYS}
    fake["git_dirty"] = False
    assert len(provenance.type_problems(fake)) >= 5
    tampered = dict(prov, config={"a": 2})  # config edited, hash not updated
    assert "config_sha256 does not match config" in provenance.type_problems(tampered)


def test_missing_package_is_none():
    assert provenance.package_versions(["definitely-not-a-real-package-xyz"]) == {
        "definitely-not-a-real-package-xyz": None
    }


def test_fingerprint_handles_odd_names_and_dangling_symlinks(tmp_repo):
    assert provenance.worktree_fingerprint(tmp_repo) == "clean"
    (tmp_repo / "scripts" / "café.py").write_text("x = 1\n")
    (tmp_repo / "scripts" / "dangling.py").symlink_to(tmp_repo / "does-not-exist.py")
    first = provenance.worktree_fingerprint(tmp_repo)
    assert first.startswith("dirty:")
    (tmp_repo / "scripts" / "café.py").write_text("x = 2\n")
    assert provenance.worktree_fingerprint(tmp_repo) != first
