import numpy as np
from scipy.optimize._numdiff import approx_derivative
from scipy.special import softmax

from scripts.s3_arc_choice import C


def test_gradient_and_include_no_halo():
    rng = np.random.default_rng(44)
    x = rng.normal(size=(6,9,5))
    y = np.arange(6)
    beta = rng.normal(size=6)
    value,gradient = C.objective(beta,x,y)
    np.testing.assert_allclose(gradient,approx_derivative(lambda b:C.objective(b,x,y)[0],beta),
                               atol=1.e-7)
    p = softmax(np.column_stack([np.zeros(len(x)),x@beta[1:]+beta[0]-np.log(x.shape[1])]),axis=1)
    np.testing.assert_allclose(value,-np.log(p[np.arange(len(y)),y]).sum()+beta[1:]@beta[1:]/2)


def test_choice_grid_permutation_and_single_exposure():
    rng = np.random.default_rng(47)
    x = rng.normal(size=(9,2,7,4))
    grid = rng.normal(size=(7,2))
    positions = rng.normal(size=(9,2))
    perm = rng.permutation(7)
    model = C.train(x,positions,grid)
    permuted = C.train(x[:,:,perm],positions,grid[perm])
    a = C.apply(model,x)
    np.testing.assert_allclose(a[0,1],C.apply(model,x[0,1]))
    np.testing.assert_allclose(a[:,:,perm],C.apply(permuted,x[:,:,perm]),atol=1.e-7)
