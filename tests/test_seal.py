import json

import pytest

from lenser.hashing import file_sha256
from lenser.seal import SealError, open_sealed_set, verify_seal, write_seal

from conftest import git


def _sealed_set(root):
    d = root / "sealed_R1"
    d.mkdir()
    (d / "images.npy").write_bytes(b"\x00\x01")
    (d / "labels.csv").write_text("0\n1\n")
    write_seal(d, "R1")
    return d


def _freeze(repo, model_bytes=b"weights"):
    """Commit prereg, tag it, then commit a frozen manifest and tag that."""
    (repo / "docs").mkdir(exist_ok=True)
    (repo / "docs" / "preregistration.md").write_text("plan\n")
    git(repo, "add", "docs")
    git(repo, "commit", "-q", "-m", "prereg")
    git(repo, "tag", "prereg-v1")
    (repo / "models").mkdir(exist_ok=True)
    model = repo / "models" / "resnet.pt"
    model.write_bytes(model_bytes)
    manifest = {"models": {"models/resnet.pt": file_sha256(model)}}
    (repo / "models" / "FROZEN_MANIFEST.json").write_text(json.dumps(manifest))
    git(repo, "add", "models/FROZEN_MANIFEST.json")
    git(repo, "commit", "-q", "-m", "freeze")
    git(repo, "tag", "models-frozen-v1")
    return model


def test_seal_round_trip(tmp_path):
    d = _sealed_set(tmp_path)
    assert verify_seal(d)["set_name"] == "R1"


def test_seal_detects_change_missing_and_extra(tmp_path):
    d = _sealed_set(tmp_path)
    (d / "labels.csv").write_text("0\n2\n")
    with pytest.raises(SealError, match="changed=\\['labels.csv'\\]"):
        verify_seal(d)
    (d / "labels.csv").unlink()
    (d / "sneaky.npy").write_bytes(b"x")
    with pytest.raises(SealError, match="missing=\\['labels.csv'\\] extra=\\['sneaky.npy'\\]"):
        verify_seal(d)


def test_cannot_seal_twice(tmp_path):
    d = _sealed_set(tmp_path)
    with pytest.raises(SealError, match="already"):
        write_seal(d, "R1")


def test_refuses_without_any_tags(tmp_repo, tmp_path):
    d = _sealed_set(tmp_path)
    with pytest.raises(SealError, match="prereg-v1"):
        open_sealed_set(d, tmp_repo)


def test_refuses_without_frozen_tag(tmp_repo, tmp_path):
    git(tmp_repo, "tag", "prereg-v1")
    d = _sealed_set(tmp_path)
    with pytest.raises(SealError, match="models-frozen-v1"):
        open_sealed_set(d, tmp_repo)


def test_opens_when_everything_holds(tmp_repo, tmp_path):
    _freeze(tmp_repo)
    d = _sealed_set(tmp_path)
    info = open_sealed_set(d, tmp_repo)
    assert list(info["frozen_models"]) == ["models/resnet.pt"]


def test_refuses_if_model_changed_after_freeze(tmp_repo, tmp_path):
    model = _freeze(tmp_repo)
    model.write_bytes(b"retrained after seeing the test set")
    with pytest.raises(SealError, match="differs"):
        open_sealed_set(_sealed_set(tmp_path), tmp_repo)


def test_refuses_if_manifest_only_edited_in_working_tree(tmp_repo, tmp_path):
    model = _freeze(tmp_repo)
    model.write_bytes(b"new")
    # Editing the manifest without a new tag must not help: it is read from the tag.
    (tmp_repo / "models" / "FROZEN_MANIFEST.json").write_text(
        json.dumps({"models": {"models/resnet.pt": file_sha256(model)}})
    )
    with pytest.raises(SealError, match="differs"):
        open_sealed_set(_sealed_set(tmp_path), tmp_repo)


def test_refuses_if_freeze_predates_prereg(tmp_repo, tmp_path):
    (tmp_repo / "models").mkdir()
    model = tmp_repo / "models" / "resnet.pt"
    model.write_bytes(b"w")
    (tmp_repo / "models" / "FROZEN_MANIFEST.json").write_text(
        json.dumps({"models": {"models/resnet.pt": file_sha256(model)}})
    )
    git(tmp_repo, "add", "models/FROZEN_MANIFEST.json")
    git(tmp_repo, "commit", "-q", "-m", "freeze first")
    git(tmp_repo, "tag", "models-frozen-v1")
    (tmp_repo / "prereg.md").write_text("plan written later\n")
    git(tmp_repo, "add", "prereg.md")
    git(tmp_repo, "commit", "-q", "-m", "prereg later")
    git(tmp_repo, "tag", "prereg-v1")
    with pytest.raises(SealError, match="not an ancestor"):
        open_sealed_set(_sealed_set(tmp_path), tmp_repo)
