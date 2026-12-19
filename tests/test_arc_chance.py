from itertools import product
import numpy as np
import pytest
from scipy.integrate import quad

from scripts.s3_arc_chance import disk_area,chance,tail


def test_annular_area_agrees_with_radial_integration():
    for d in (.7,1.,1.3,1.6):
        r = .3
        def density(s):
            return 2*s*np.arccos(np.clip((s*s+d*d-r*r)/(2*s*d),-1.,1.))
        result = quad(density,.65,1.55,points=[d-r,d+r])[0]
        assert chance(d,[.65,1.55],r)==pytest.approx(result/(np.pi*(1.55**2-.65**2)))
    assert disk_area(0,1,2)==pytest.approx(np.pi)
    assert disk_area(3,1,2)==0


def test_unequal_probabilities_match_enumeration():
    p = np.array([.13,.3,.5,.65])
    for k in range(5):
        expected = sum(np.prod(np.where(bits,p,1-p)) for bits in product((0,1),repeat=len(p)) if sum(bits)>=k)
        assert tail(p,k)==pytest.approx(expected)
    assert tail([],0)==1
