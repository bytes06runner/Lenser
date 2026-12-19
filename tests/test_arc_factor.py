import numpy as np
import pytest
from lenser.arc_factor import compare


def test_reselection_interaction_even_for_additive_maps():
    grid = np.array([[0,0],[2,0],[3,0]])
    terms = dict(signal=[2.,0,0,0,0,0],cost=np.zeros(6),
                 noise=[0.,3,0,0,0,0],baseline=[0.,0,4,0,0,0])
    r = compare(terms,grid,grid[0],.1,(0,2))
    assert r['interaction']['fixed']==0
    assert r['interaction']['margin']==3
    assert [a['index'] for a in r['arms'].values()]==[0,1,2,2]
    with pytest.raises(ValueError):
        compare(terms,grid,grid[0],.1,(1,0))
