import numpy as np
from scipy import sparse
from scripts.s3_arc_footprint import partition


def test_blur_guard_excludes_pixels_shared_with_exterior():
    blur = sparse.csr_matrix([[1,0,0,0],[1,1,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1],[1,0,1,0]])
    masks = [np.arange(6)==i for i in (0,2,3,4)]
    regions,free = partition(blur,*masks)
    assert regions['shared_guard'][5] and free[5]
    assert regions['target_guard'][1] and not free[1]
