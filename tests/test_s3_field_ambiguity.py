import numpy as np
import pytest

from scripts import s3_field_ambiguity as A


def test_nearest_uses_outside_and_faint_neighbors():
    coords = [[359.99,0], [0,0], [20,0], [20,0]]
    nearest, edge = A.distances(coords, [359.99,0], .005)
    np.testing.assert_allclose(nearest,[36,36,0,0],atol=1e-8)
    assert edge[0] > 0 > edge[1]
    with pytest.raises(ValueError):
        A.distances(coords[:1], [0,0], 1)


def test_full_flags_are_disjoint_and_bits_overlap():
    out = A.audit_flags([0,0,1,2,3,128])
    assert out["unflagged"] == 2 and sum(out["histogram"].values()) == 6
    assert out["warnings"]["1"] == out["warnings"]["2"] == 2
    assert out["warnings"]["128"] == 1
    for f in (-1, 1.5, 256, np.nan):
        with pytest.raises(ValueError):
            A.audit_flags([f])
