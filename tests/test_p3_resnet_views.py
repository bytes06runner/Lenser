import numpy as np
from scripts import p3_resnet_views as V


def test_all_square_symmetries_preserve_pixels_and_aggregate():
    x = np.arange(18).reshape(2, 3, 3)
    group = list(V.views(x))
    assert len({item.tobytes() for item in group}) == 8
    np.testing.assert_array_equal(x, group[0])
    for item in group:
        assert {a.tobytes() for a in V.views(item)} == {a.tobytes() for a in group}


def test_corrected_and_spoiled_are_distinct():
    y = np.arange(3)
    a = np.eye(3)[[0, 0, 1]]
    b = np.eye(3)[[1, 1, 2]]
    s = V.compare(a, b, y)
    assert s["corrected"] == 2 and s["spoiled"] == 1
