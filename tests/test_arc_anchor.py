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


def test_two_anchor_frozen_endpoints_and_signed_cancellation():
    from scripts.s3_arc_anchor_report import summary, classify, budget
    rng = np.random.default_rng(32)
    keep = np.arange(13)<8
    held = ~keep
    states = []
    mu = rng.normal(size=len(keep))
    for i in range(2):
        src = sparse.csr_matrix(rng.normal(size=(len(keep),4)))
        jac = sparse.csr_matrix(rng.normal(size=(len(keep),2)))
        var = rng.uniform(.1,2.,len(keep))
        prior = sparse.eye(4,format='csc')
        lower = np.eye(held.sum())
        states.append(dict(keep=keep,held=held,mean=mu,var=var,prior=prior,source=src,
                           peak=1.+i,jac=jac,lower=lower,templates=rng.normal(size=(5,4)),
                           state={'stream':i,'digest':str(i)}))
    counts = rng.normal(size=(2,keep.sum()))
    sd = rng.uniform(.4,1.4,len(keep))
    ops = []
    for s in states:
        design = np.c_[s['source'].toarray(),s['jac'].toarray()]
        e = design[keep]
        w = np.diag(1/s['var'][keep])
        ops.append(design[held] @ np.linalg.solve(e.T@w@e+np.diag([1]*4+[0]*2),e.T@w))
        s["op"] = ops[-1]
    native = A.F.cross(np.stack(ops),counts,mu[keep],mu[held],sd[keep],sd[held])
    native.update(site=4,pixels=5,banks=[],states=[s['state'] for s in states])
    for s in states:
        t = s['templates']
        cells = np.array(native['cells'])*sd[held] @ (t[:,1:]-t[:,:1])
        native['banks'].append(dict(cells=cells.tolist(),cost=[0.]*3))
    z = dict(site=4,digests=['0','1'],anchors=[A.anchor(s,states,native,(sd,counts)) for s in states])
    values,detail = summary(z,native)
    assert values.shape==(2,3,4)
    assert detail.shape==(2,3,7)
    for i,s in enumerate(states):
        for j,g in enumerate(states):
            design = g['source'].toarray()*s['peak']/g['peak']
            e = design[keep]
            w = np.diag(1/s['var'][keep])
            op = design[held] @ np.linalg.solve(e.T@w@e+np.eye(4),e.T@w)
            A.F.close(z['anchors'][i]['bias'][j],(mu[held]-op@mu[keep])/sd[held])
    A.F.close(budget([2.,2.],[1.,1.]),[4,1,-4,1])
    assert classify({(1,1):(np.stack([np.eye(4)[[0]*3],np.eye(4)[[1]*3]]),detail)})[1]=='mixed'
