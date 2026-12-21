from copy import deepcopy

import numpy as np
import pytest

from scripts import s3_arc_bias_transfer as B


def pair(x,y):
    return B.moments(np.array(x,dtype=float),np.array(y,dtype=float),np.ones(len(x)))


@pytest.mark.parametrize('scale,direction,gain',[(1.,'+','+'),(2.,'+','tie'),
                                                    (3.,'+','-'),(-1.,'-','-')])
def test_direction_does_not_determine_gain(scale,direction,gain):
    x = np.array([2.,0.,-1.,3.])
    row = B.summarize(pair(x,x*scale))
    assert row[:2]==(direction,gain)
    assert row[2]==pytest.approx(np.sign(scale))
    assert row[3]==pytest.approx(abs(scale))
    assert row[6]==.25
    assert row[-2]==pytest.approx((2*scale-scale**2)*np.mean(x*x))
    assert row[-1]==pytest.approx((1+(1-scale)**2*np.mean(x*x))/(1+np.mean(x*x)))


def test_zero_cases_and_energy_closure():
    v = pair([1.,-2.,0.],[1.,2.,0.])
    np.testing.assert_allclose(v[3:7],np.array([1,4,16,4])/3)
    np.testing.assert_allclose(v[8:],np.ones(3)/3)
    assert B.summarize(pair([0.],[1.]))[:4] == ('undefined','-',None,None)
    assert B.summarize(pair([1.],[0.]))[:4] == ('undefined','tie',None,0.)
    with pytest.raises(ValueError):
        pair([1.],[np.nan])


def test_classification_requires_both_banks_and_every_omission():
    sites = {(1,d,a):pair([3.,-2.],[3.,-2.]) for d in range(2) for a in 'AB'}
    assert B.verdict(*B.group(sites))==(True,True)
    sites[1,0,'A'] = pair([1.],[3.])
    full,omit = B.group(sites)
    assert all(B.summarize(v)[1]=='+' for v in full.values())
    assert B.verdict(full,omit)==(True,False)
    assert B.summarize(omit[1,1,'A'])[1]=='-'
    sites[1,0,'A'] = pair([1.],[-1.])
    assert B.verdict(*B.group(sites))==(False,False)
    del sites[1,0,'B']
    with pytest.raises(ValueError):
        B.group(sites)


def test_archive_uses_opposite_fit_in_same_bank_and_rejects_swapped_anchors():
    _,_,stream,rows = B.inputs()
    sample = deepcopy(rows[0])
    got = B.extract(sample,stream)
    anchor = sample[1]['records'][0]['anchors'][1]
    for i,bank in enumerate(got['banks']):
        assert bank['other']==anchor['banks'][i]['native_bias'][1-i]
        np.testing.assert_allclose(bank['native'],sample[2]['records'][0]['orders'][i]['values']['bias'])
    reversed_banks = deepcopy(sample)
    for copy in reversed_banks[1]['records'][0]['anchors']:
        copy['banks'].reverse()
    with pytest.raises(AssertionError):
        B.extract(reversed_banks,stream)
    anchor['banks'][0]['native_bias'][1][0] += 1.
    with pytest.raises(AssertionError):
        B.extract(sample,stream)
