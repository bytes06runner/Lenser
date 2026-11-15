import pytest

from lenser.checkpoint import ChunkCheckpoint


def test_save_load_and_pending(tmp_path):
    ck = ChunkCheckpoint(tmp_path / "ck")
    ids = ["a", "b", "c"]
    assert ck.pending(ids) == ids
    ck.save("b", {"x": 1})
    assert ck.is_done("b")
    assert ck.load("b") == {"x": 1}
    assert ck.pending(ids) == ["a", "c"]


def test_survives_new_instance(tmp_path):
    ChunkCheckpoint(tmp_path).save("a", [1, 2])
    assert ChunkCheckpoint(tmp_path).pending(["a", "b"]) == ["b"]


@pytest.mark.parametrize("bad", ["../escape", "a/b", "", "a b"])
def test_rejects_bad_ids(tmp_path, bad):
    with pytest.raises(ValueError):
        ChunkCheckpoint(tmp_path).is_done(bad)


def test_failed_save_leaves_no_chunk(tmp_path):
    ck = ChunkCheckpoint(tmp_path)
    with pytest.raises(ValueError):
        ck.save("a", {"x": float("nan")})
    assert not ck.is_done("a")
    assert list(tmp_path.iterdir()) == []
