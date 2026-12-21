import numpy as np
import pytest

from scripts import s3_arc_noise_paths as N


@pytest.mark.parametrize('joint',[0.,2.,-1.])
def test_cross_terms_and_fixed_response(joint):
    e = np.array([True,False])
    u = np.array([[1.,2.,3.],[3.,5.,8.]])
    op = np.array([[joint]])
    packed = N.cross(np.ones((1,1)),u,np.array([2.,1.]),e,~e,op)
    for k,a in zip(N.ARMS,(0.,1.,joint-1.,joint),strict=True):
        x = np.array([3.-joint,5.-2*joint,8.-3*a])
        mat = N.H.M.R.unpack(packed[k],3)
        np.testing.assert_allclose(mat,np.outer(x,x)/(1.+2*a*a))
    independent = N.H.M.R.unpack(packed['independent'],2)
    np.testing.assert_allclose(independent,np.outer(x[:-1],x[:-1])/(3.+2*(joint-1.)**2))


def test_source_first_split_agrees_with_independent_joint_normal_equations():
    from scipy import sparse
    from lenser import arc_block
    rng = np.random.default_rng(872)
    x = rng.normal(size=(12,3))
    j = rng.normal(size=(12,2))
    var = rng.uniform(.5,2.,12)
    e = np.arange(12)<8
    h = ~e
    prior = np.diff(np.eye(3),axis=0)
    p = prior.T@prior
    y = rng.normal(size=12)
    _,cov,op,_ = arc_block.predict(sparse.csr_matrix(x),sparse.csr_matrix(j),
                                    sparse.csr_matrix(p),e,h,y,var)
    design = np.column_stack([x,j])
    penalty = np.pad(p,((0,2),(0,2)))
    rhs = design[e].T/var[e]
    joint = design[h]@np.linalg.solve(rhs@design[e]+penalty,rhs)
    source = x[h]@np.linalg.solve(rhs[:3]@x[e]+p,rhs[:3])
    s = N.prepare(sparse.csr_matrix(x),sparse.csr_matrix(p),e,h,y,var,op,cov).args[0]
    np.testing.assert_allclose(s,source)
    np.testing.assert_allclose(op-s,joint-source)


def test_report_separates_noise_coordinate_and_counterfactual():
    from scripts import s3_arc_noise_paths_report as T
    arms = {k:np.diag([1.,x,100.]) for k,x in zip(N.ARMS,[9.,2.,7.,4.])}
    arms['independent'] = np.diag([1.,3.])
    assert T.costs(arms,lambda a:a[-1,-1]) == [9.,2.,7.,4.,5.,0.,4.,3.]
