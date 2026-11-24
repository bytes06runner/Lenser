import json
import shutil

import pytest

from lenser.hashing import file_sha256
from lenser.seal import SealError, frozen_model_path, open_sealed_set, verify_seal, write_seal

from conftest import REPO_ROOT, commit_all, git


@pytest.fixture
def repo(tmp_repo):
    """tmp repo using the project's real .gitignore (data and model files stay untracked)."""
    shutil.copy(REPO_ROOT / ".gitignore", tmp_repo / ".gitignore")
    commit_all(tmp_repo, "gitignore")
    return tmp_repo


def _sealed_set(repo, name="R1"):
    d = repo / "data" / "sealed" / name
    d.mkdir(parents=True)
    (d / "images.npy").write_bytes(b"\x00\x01")
    (d / "labels.csv").write_text("0\n1\n")
    write_seal(d, name)
    return d


def _prereg(repo):
    (repo / "docs").mkdir(exist_ok=True)
    (repo / "docs" / "preregistration.md").write_text("plan\n")
    commit_all(repo, "prereg + seals")
    git(repo, "tag", "prereg-v1")


def _freeze(repo, model_bytes=b"weights", manifest_paths=None):
    (repo / "models").mkdir(exist_ok=True)
    model = repo / "models" / "resnet.pt"
    model.write_bytes(model_bytes)
    models = manifest_paths or {"models/resnet.pt": file_sha256(model)}
    (repo / "models" / "FROZEN_MANIFEST.json").write_text(json.dumps({"models": models}))
    commit_all(repo, "freeze")
    git(repo, "tag", "models-frozen-v1")
    return model


def _ready(repo):
    d = _sealed_set(repo)
    _prereg(repo)
    model = _freeze(repo)
    return d, model


def test_gitignore_commits_seal_but_not_data(repo):
    d = _sealed_set(repo)
    _prereg(repo)
    tracked = git(repo, "ls-files").split()
    assert "data/sealed/R1/SEAL.json" in tracked
    assert "data/sealed/R1/images.npy" not in tracked
    assert "data/sealed/R1/labels.csv" not in tracked


def test_seal_round_trip(repo):
    assert verify_seal(_sealed_set(repo))["set_name"] == "R1"


def test_seal_detects_change_missing_and_extra(repo):
    d = _sealed_set(repo)
    (d / "labels.csv").write_text("0\n2\n")
    with pytest.raises(SealError, match="changed=\\['labels.csv'\\]"):
        verify_seal(d)
    (d / "labels.csv").unlink()
    (d / "sneaky.npy").write_bytes(b"x")
    with pytest.raises(SealError, match="missing=\\['labels.csv'\\] extra=\\['sneaky.npy'\\]"):
        verify_seal(d)


def test_nested_seal_named_file_is_hashed_and_ds_store_ignored(repo):
    d = _sealed_set(repo)
    (d / ".DS_Store").write_bytes(b"finder")
    verify_seal(d)  # Finder metadata does not break the seal
    (d / "sub").mkdir()
    (d / "sub" / "SEAL.json").write_text("{}")
    with pytest.raises(SealError, match="sub/SEAL.json"):
        verify_seal(d)


def test_malformed_seal_raises_seal_error(repo):
    d = repo / "data" / "sealed" / "bad"
    d.mkdir(parents=True)
    (d / "SEAL.json").write_text('{"set_name": "bad"}')
    with pytest.raises(SealError, match="files"):
        verify_seal(d)


def test_cannot_seal_twice(repo):
    d = _sealed_set(repo)
    with pytest.raises(SealError, match="already"):
        write_seal(d, "R1")


def test_refuses_without_any_tags(repo):
    with pytest.raises(SealError, match="prereg-v1"):
        open_sealed_set(_sealed_set(repo), repo)


def test_refuses_without_frozen_tag(repo):
    d = _sealed_set(repo)
    _prereg(repo)
    with pytest.raises(SealError, match="models-frozen-v1"):
        open_sealed_set(d, repo)


def test_opens_when_everything_holds(repo):
    d, _ = _ready(repo)
    info = open_sealed_set(d, repo)
    assert list(info["frozen_models"]) == ["models/resnet.pt"]
    assert frozen_model_path("models/resnet.pt", info, repo).name == "resnet.pt"


def test_resealing_after_tampering_is_caught(repo):
    d, _ = _ready(repo)
    (d / "labels.csv").write_text("0\n0\n")
    (d / "SEAL.json").unlink()
    write_seal(d, "R1")  # the on-disk seal now "matches" the tampered files...
    with pytest.raises(SealError, match="differs from the copy committed"):
        open_sealed_set(d, repo)  # ...but not the seal committed at the prereg tag


def test_seal_not_committed_at_prereg_is_refused(repo):
    _prereg(repo)
    d = _sealed_set(repo, "R9")  # sealed after the tag
    _freeze(repo)
    with pytest.raises(SealError, match="not committed at tag"):
        open_sealed_set(d, repo)


def test_refuses_if_model_changed_after_freeze(repo):
    d, model = _ready(repo)
    model.write_bytes(b"retrained after seeing the test set")
    with pytest.raises(SealError, match="differs"):
        open_sealed_set(d, repo)


def test_refuses_if_manifest_only_edited_in_working_tree(repo):
    d, model = _ready(repo)
    model.write_bytes(b"new")
    # Editing the manifest without a new tag must not help: it is read from the tag.
    (repo / "models" / "FROZEN_MANIFEST.json").write_text(
        json.dumps({"models": {"models/resnet.pt": file_sha256(model)}})
    )
    with pytest.raises(SealError, match="differs"):
        open_sealed_set(d, repo)


def test_frozen_model_path_refuses_unlisted_or_changed(repo):
    d, model = _ready(repo)
    info = open_sealed_set(d, repo)
    with pytest.raises(SealError, match="not in the frozen manifest"):
        frozen_model_path("models/other.pt", info, repo)
    model.write_bytes(b"swapped after opening")
    with pytest.raises(SealError, match="differs"):
        frozen_model_path("models/resnet.pt", info, repo)


@pytest.mark.parametrize("bad", ["../outside.pt", "/etc/passwd", "weights/resnet.pt"])
def test_manifest_paths_must_stay_in_models(repo, bad):
    d = _sealed_set(repo)
    _prereg(repo)
    _freeze(repo, manifest_paths={bad: "0" * 64})
    with pytest.raises(SealError, match="inside models/"):
        open_sealed_set(d, repo)


def test_refuses_prereg_and_freeze_on_same_commit(repo):
    d = _sealed_set(repo)
    (repo / "models").mkdir()
    model = repo / "models" / "resnet.pt"
    model.write_bytes(b"w")
    (repo / "models" / "FROZEN_MANIFEST.json").write_text(
        json.dumps({"models": {"models/resnet.pt": file_sha256(model)}})
    )
    commit_all(repo, "prereg and freeze together")
    git(repo, "tag", "prereg-v1")
    git(repo, "tag", "models-frozen-v1")
    with pytest.raises(SealError, match="same commit"):
        open_sealed_set(d, repo)


def test_refuses_if_freeze_predates_prereg(repo):
    d = _sealed_set(repo)
    _freeze(repo)
    (repo / "prereg.md").write_text("plan written later\n")
    commit_all(repo, "prereg later")
    git(repo, "tag", "prereg-v1")
    with pytest.raises(SealError, match="not an ancestor"):
        open_sealed_set(d, repo)


def test_shadow_ref_with_same_name_is_ignored(repo):
    """refs/prereg-v1 (not a tag) pointing at a later, tampered commit must not be used."""
    d, _ = _ready(repo)
    (d / "labels.csv").write_text("0\n0\n")
    (d / "SEAL.json").unlink()
    write_seal(d, "R1")
    shadow = commit_all(repo, "tampered and re-sealed")
    git(repo, "update-ref", "refs/prereg-v1", shadow)
    with pytest.raises(SealError, match="differs from the copy committed"):
        open_sealed_set(d, repo)


def test_branch_named_like_a_tag_does_not_count(repo):
    """With no real tag, a branch called refs/tags/prereg-v1 must not pass as the tag."""
    d = _sealed_set(repo)
    commit_all(repo, "seals")
    git(repo, "branch", "refs/tags/prereg-v1")  # creates refs/heads/refs/tags/prereg-v1
    with pytest.raises(SealError, match="pre-registration tag"):
        open_sealed_set(d, repo)


def test_annotated_tags_work(repo):
    d = _sealed_set(repo)
    (repo / "docs").mkdir()
    (repo / "docs" / "preregistration.md").write_text("plan\n")
    commit_all(repo, "prereg")
    git(repo, "tag", "-a", "prereg-v1", "-m", "pre-registration")  # annotated tag
    _freeze(repo)  # lightweight freeze tag
    assert open_sealed_set(d, repo)["prereg_tag"] == "prereg-v1"


# ------------------------------------------------------------------ amendment A5: models of fixes 3 and 4


def _freeze_fixes(repo, model_bytes=b"fix weights", tag=True):
    from lenser.hashing import file_sha256 as sha

    (repo / "models" / "fix").mkdir(parents=True, exist_ok=True)
    m = repo / "models" / "fix" / "dann_resnet18_pt__s0.pt"
    m.write_bytes(model_bytes)
    (repo / "models" / "FIXES_MANIFEST.json").write_text(json.dumps({"models": {"models/fix/dann_resnet18_pt__s0.pt": sha(m)}}))
    commit_all(repo, "freeze fixes")
    if tag:
        git(repo, "tag", "fixes-frozen-v1")
    return m


def test_fix_models_open_only_after_their_own_later_tag(repo):
    from lenser.seal import fix_model_path, open_sealed_set_for_fixes

    d, _ = _ready(repo)
    with pytest.raises(SealError, match="does not exist"):
        open_sealed_set_for_fixes(d, repo)
    m = _freeze_fixes(repo)
    info = open_sealed_set_for_fixes(d, repo)
    assert fix_model_path("models/fix/dann_resnet18_pt__s0.pt", info, repo) == repo / "models/fix/dann_resnet18_pt__s0.pt"
    with pytest.raises(SealError, match="not in the fix manifest"):
        fix_model_path("models/resnet.pt", info, repo)
    m.write_bytes(b"retrained after the tag")
    with pytest.raises(SealError, match="differs"):
        fix_model_path("models/fix/dann_resnet18_pt__s0.pt", info, repo)
    with pytest.raises(SealError, match="differs"):
        open_sealed_set_for_fixes(d, repo)


def test_fix_tag_on_the_freeze_commit_is_refused(repo):
    from lenser.seal import open_sealed_set_for_fixes

    d, _ = _ready(repo)
    git(repo, "tag", "fixes-frozen-v1", "models-frozen-v1")
    with pytest.raises(SealError, match="strictly after"):
        open_sealed_set_for_fixes(d, repo)


def test_fix_model_path_needs_the_fix_checks(repo):
    from lenser.seal import fix_model_path

    d, _ = _ready(repo)
    with pytest.raises(SealError, match="open_sealed_set_for_fixes"):
        fix_model_path("models/fix/x.pt", open_sealed_set(d, repo), repo)


# ------------------------------------------------------------------ stage 2 (D-138)


def _stage2(repo, d):
    from lenser.hashing import file_sha256 as sha

    write_seal(d, "v2set")
    commit_all(repo, "v2 seals")
    git(repo, "tag", "prereg-v2")
    m = repo / "models" / "m5.pt"
    m.write_bytes(b"m5 weights")
    (repo / "models" / "FROZEN_MANIFEST_v2.json").write_text(json.dumps({"models": {"models/m5.pt": sha(m)}}))
    commit_all(repo, "freeze v2")
    git(repo, "tag", "models-frozen-v2")
    return m


def test_stage2_sets_open_only_after_both_stage2_tags(repo):
    from lenser.seal import open_sealed_set_stage2, stage2_model_path

    _ready(repo)
    d = repo / "data" / "sealed" / "v2set"
    d.mkdir(parents=True)
    (d / "images.npy").write_bytes(b"\x02")
    with pytest.raises(SealError, match="does not exist"):
        open_sealed_set_stage2(d, repo)
    m = _stage2(repo, d)
    info = open_sealed_set_stage2(d, repo)
    assert stage2_model_path("models/m5.pt", info, repo) == m
    assert frozen_model_path("models/resnet.pt", info, repo).name == "resnet.pt"     # stage-1 models still load
    m.write_bytes(b"retrained")
    with pytest.raises(SealError, match="differs"):
        stage2_model_path("models/m5.pt", info, repo)


def test_stage2_freeze_on_the_prereg_commit_is_refused(repo):
    from lenser.seal import require_stage2

    _ready(repo)
    d = repo / "data" / "sealed" / "v2set"
    d.mkdir(parents=True)
    (d / "images.npy").write_bytes(b"\x02")
    write_seal(d, "v2set")
    commit_all(repo, "v2 seals")
    git(repo, "tag", "prereg-v2")
    git(repo, "tag", "models-frozen-v2", "prereg-v2")
    with pytest.raises(SealError, match="strictly after"):
        require_stage2(repo)
