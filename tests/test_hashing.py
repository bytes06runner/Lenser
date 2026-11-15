import numpy as np
import pytest

from lenser.hashing import LeakageError, array_sha256, assert_disjoint, file_sha256, find_overlap


def test_array_hash_is_deterministic_and_layout_independent():
    a = np.arange(12, dtype=np.float32).reshape(3, 4)
    assert array_sha256(a) == array_sha256(a.copy())
    assert array_sha256(a) == array_sha256(np.asfortranarray(a))


def test_array_hash_sees_value_dtype_and_shape():
    a = np.zeros((2, 2), dtype=np.float32)
    b = a.copy()
    b[0, 0] = 1e-7
    assert array_sha256(a) != array_sha256(b)
    assert array_sha256(a) != array_sha256(a.astype(np.float64))
    assert array_sha256(a) != array_sha256(a.reshape(4, 1))


def test_file_hash_known_value(tmp_path):
    p = tmp_path / "f.bin"
    p.write_bytes(b"abc")
    assert file_sha256(p) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_disjoint_splits_pass():
    assert_disjoint({"train": ["a", "b"], "val": ["c"], "test": ["d"]})


def test_overlap_is_reported():
    splits = {"train": ["a", "b"], "val": ["c"], "test_R1": ["b", "z"]}
    assert find_overlap(splits) == {("test_R1", "train"): {"b"}}
    with pytest.raises(LeakageError, match="test_R1 & train"):
        assert_disjoint(splits)


def test_hash_overlap_catches_duplicated_image():
    rng = np.random.default_rng(0)
    imgs = rng.standard_normal((5, 8, 8))
    train = [array_sha256(x) for x in imgs[:3]]
    test = [array_sha256(x) for x in np.concatenate([imgs[2:3], imgs[3:]])]
    with pytest.raises(LeakageError):
        assert_disjoint({"train": train, "test": test})
