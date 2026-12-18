import numpy as np
from scipy.stats import norm
from scripts import s3_arc_known as K


def test_known_ratios_and_noise_expectation_against_exact_quadrature():
    means = np.array([[9.,0.,-1.],[4.,8.,5.],[7.,1.,3.]])
    truth = np.vstack([means,[2.,3.,1.]])
    sky = 1.6
    # A two-point rule integrates every quadratic exactly at the given moments.
    scale = np.sqrt(abs(truth)+sky**2)
    out = []
    for y in (truth-scale,truth+scale):
        ll = norm.logpdf(y[:,None],means,np.sqrt(abs(means)+sky**2)).sum(-1)
        out.append(ll[:,1:]-ll[:,:1])
        np.testing.assert_allclose(K.ratios(y,means,sky),out[-1])
    np.testing.assert_allclose(K.expected_ratios(truth,means,sky),np.mean(out,axis=0))
