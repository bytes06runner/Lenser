import numpy as np
from scipy import sparse
from scripts.s3_arc_origins import components, predict
from lenser.arc_search import profiled
from lenser.source_grid import hats
from test_s3_positive import fixture


def test_decomposition_reconstructs_gain_and_prior_sign():
    rng = np.random.default_rng(10)
    design = sparse.csr_matrix(rng.normal(size=(32,8)))
    prior = sparse.diags([2.]*6+[0.]*2)
    t,x = rng.normal(size=(32,9)), rng.normal(size=8)
    parts = dict(noise=rng.normal(size=32), mismatch=rng.normal(size=32))
    terms = components(parts,t,design,prior,x,2.)
    g,q = profiled(sum(parts.values()),t,design,prior,x)
    np.testing.assert_allclose(sum(terms.values()),(g-q/2)/4.,atol=1.e-11)


def test_alternative_ray_code_agrees_on_original_grid():
    _, model, x = fixture()
    x[12] = 0
    u,v,*_ = model.rays(x,np.zeros_like(model.fields[0]))
    expected = model.blur@(hats(u,v,model.n,model.step)@x[13:])
    np.testing.assert_allclose(predict(model.f,model,x),expected,atol=1.e-10)
