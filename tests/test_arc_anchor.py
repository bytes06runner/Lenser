import numpy as np
from scipy import sparse
from scripts import s3_arc_anchor as A


def test_independent_augmented_solve_and_refit_use_only_exterior_inputs():
    rng = np.random.default_rng(114)
    keep = np.arange(20)<13
    held = np.arange(20)>14
    var = rng.uniform(.4, 3, len(keep))
    source = rng.normal(size=(20,5))
    lens = rng.normal(size=(20,2))*[.1,100.]
    prior = np.diff(np.eye(5),axis=0)
    mean = rng.normal(size=len(keep))
    counts = rng.normal(size=(2,keep.sum()))
    rhs = np.column_stack([mean[keep],counts.T])
    e = sparse.csr_matrix(source)
    reg = sparse.csc_matrix(prior.T @ prior)
    def exact(design):
        p = np.pad(prior,((0,0),(0,design.shape[1]-5)))
        full = np.vstack((design[keep]/np.sqrt(var[keep,None]),p))
        y = np.vstack((rhs/np.sqrt(var[keep,None]),np.zeros((len(p),rhs.shape[1]))))
        return design[held] @ np.linalg.lstsq(full,y,rcond=None)[0]
    joint = A.joint_predictions(e,sparse.csr_matrix(lens),reg,keep,held,var,rhs)
    A.F.close(joint,exact(np.c_[source,lens]))
    op = A.light(e,reg,keep,held,var,np.where(keep,mean,np.nan),counts)
    A.F.close(op @ rhs,exact(source))
    assert not np.allclose(joint,op @ rhs)


def test_light_peak_rescaling_changes_effective_regularization():
    rng = np.random.default_rng(10)
    src = sparse.csr_matrix(rng.normal(size=(15,4)))
    keep = np.arange(15)<10
    var = np.ones(15)
    mu = rng.normal(size=15)
    counts = rng.normal(size=(2,10))
    def solve(peak,penalty):
        return A.light(src*peak, sparse.eye(4)*penalty, keep, ~keep, var, mu, counts)
    assert not np.allclose(solve(2,1),solve(1,1))
    A.F.close(solve(2,4),solve(1,1))
