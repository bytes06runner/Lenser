from itertools import product

import numpy as np

from scripts import s3_arc_lens_conflict_report as R


def test_all_crosses_with_common_control():
    z = np.arange(12.).reshape(3,2,2)**2
    result = R.components(z)
    assert set(result)==set(R.MAIN+R.HYBRID) and len(result)==8
    for p,f,d in product('CI',repeat=3):
        h,m,c = result[p+f+d]
        np.testing.assert_array_equal(c,z[0,0])
        np.testing.assert_array_equal(h,z[2,int(d=='I')])
        np.testing.assert_array_equal(m,z[int(p=='I'),int(f=='I')])
        assert ((p+f+d) in R.MAIN)==(d==f)


def test_omissions_and_all_pairs():
    rows = [dict(site=str(i),galaxy=g,near=i<3) for i,g in enumerate('aabc')]
    groups = list(R.groups(rows))
    assert ('Omit a',['2'],R.PAIRS) in groups
    assert ('Omit b',['0','1'],('B',)) in groups
    assert ('Nearby',['0','1','2'],('A',)) in groups
    assert [g for g in groups if '3' in g[1]]==[('3',['3'],R.PAIRS)]
