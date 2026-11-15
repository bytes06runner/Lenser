import pytest

from lenser.checkpoint import ChunkCheckpoint, StaleCheckpointError, make_stamp

STAMP = make_stamp(config_sha256="a" * 64, seed=0, git_commit="b" * 40, worktree="clean", dataset_version="v0")


def test_save_load_and_pending(tmp_path):
    ck = ChunkCheckpoint(tmp_path / "ck", STAMP)
    ids = ["a", "b", "c"]
    assert ck.pending(ids) == ids
    ck.save("b", {"x": 1})
    assert ck.is_done("b")
    assert ck.load("b") == {"x": 1}
    assert ck.pending(ids) == ["a", "c"]


def test_survives_new_instance(tmp_path):
    ChunkCheckpoint(tmp_path, STAMP).save("a", [1, 2])
    assert ChunkCheckpoint(tmp_path, STAMP).pending(["a", "b"]) == ["b"]


@pytest.mark.parametrize("field,value", [("config_sha256", "c" * 64), ("seed", 1), ("git_commit", "d" * 40), ("worktree", "dirty:x"), ("dataset_version", "v1")])
def test_stale_chunk_is_refused(tmp_path, field, value):
    ChunkCheckpoint(tmp_path, STAMP).save("a", 1)
    other = ChunkCheckpoint(tmp_path, dict(STAMP, **{field: value}))
    with pytest.raises(StaleCheckpointError):
        other.pending(["a"])


@pytest.mark.parametrize("bad", ["../escape", "a/b", "", "a b"])
def test_rejects_bad_ids(tmp_path, bad):
    with pytest.raises(ValueError):
        ChunkCheckpoint(tmp_path, STAMP).is_done(bad)


def test_failed_save_leaves_no_chunk(tmp_path):
    ck = ChunkCheckpoint(tmp_path, STAMP)
    with pytest.raises(ValueError):
        ck.save("a", {"x": float("nan")})
    assert not ck.is_done("a")
    assert list(tmp_path.iterdir()) == []
