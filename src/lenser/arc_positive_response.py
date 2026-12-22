"""Finite nonnegative source response under a frozen lens and variance."""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu


def factor(k):
    return splu(k.tocsc(), permc_spec="MMD_AT_PLUS_A")


def active(k, rhs, start, limit=100, first=None):
    """Re-solve the quadratic on each face. Test both KKT conditions."""
    free = start > 0
    best, patience = len(rhs)+1, 3
    for iteration in range(1,limit+1):
        x = np.zeros_like(rhs, dtype=float)
        if free.any():
            solver = first if iteration==1 and first is not None else factor(k[free][:,free])
            x[free] = solver.solve(rhs[free])
        grad = k@x-rhs
        bad = (free & (x<0)) | (~free & (grad<0))
        count = bad.sum()
        if not count:
            if not np.isfinite(x).all():
                raise ValueError('nonfinite solution')
            return x, iteration
        if count < best:
            best, patience = count, 3
        elif patience:
            patience -= 1
        else:
            free[np.flatnonzero(bad)[-1]] ^= True
            continue
        free ^= bad
    raise ValueError('active set did not converge')


class Source:
    def __init__(self, state, e, h):
        if (e.dtype != bool or h.dtype != bool or (e & h).any() or
                not e.any() or not h.any() or state['peak'] <= 0):
            raise ValueError('invalid support')
        design = (state['design']*state['peak']).tocsr()
        self.H = design[h]
        self.w = 1/np.sqrt(state['var'][e])
        self.E = sparse.diags(self.w)@design[e]
        g = state['gradient']
        delta = g.T@g-state['prior']
        if delta.nnz and abs(delta.data).max() > 1e-10:
            raise ValueError('source penalty mismatch')
        # The checked grid gradient has only a constant null vector.
        if not np.linalg.norm(self.E@np.ones(design.shape[1])) > 0:
            raise ValueError('unanchored constant mode')
        self.matrix = sparse.vstack((self.E, g), format='csr')
        self.y = np.r_[self.w*state['data'][e],np.zeros(g.shape[0])]
        self.b = self.matrix.T@self.y
        self.K = (self.matrix.T@self.matrix).tocsc()
        self.lu = factor(self.K)
        self.original = state['coeff']/state['peak']
        self.x, self.steps = active(self.K, self.b, self.original)
        face = self.x>0
        self.first = factor(self.K[face][:,face]) if face.any() else None
        self.original_gap = self.check(self.original,self.y)[0]
        self.gap, self.lam, self.rem = self.check(self.x,self.y)
        self.norm(self.x-self.original, self.original_gap, self.gap)

    def check(self,x,y):
        g = self.matrix.T@(self.matrix@x-y)
        if min(x)<0 or not np.isfinite(g).all():
            raise ValueError('infeasible source')
        lam = np.where(x==0,np.maximum(0.,g),0.)
        r = g-lam
        z = self.lu.solve(r)
        if np.linalg.norm(self.K@z-r)>1e-7*max(1.,np.linalg.norm(r)):
            raise ValueError('unreliable gap')
        gap = float(r@z)/2
        if not 0<=gap<np.inf:
            raise ValueError('invalid gap')
        return gap, lam, r

    def norm(self,d,a,b):
        value = np.linalg.norm(self.matrix@d)
        if value>np.sqrt(2*a)+np.sqrt(2*b)+1e-7:
            raise ValueError('incompatible solutions')
        return float(value)

    def perturb(self, delta):
        dy = self.w*delta
        rhs = self.y.copy()
        rhs[:len(dy)] += dy
        db = self.E.T@dy
        xp, steps = active(self.K,self.b+db,self.x,first=self.first)
        gap, lam, rem = self.check(xp,rhs)
        if max(gap,self.gap)>1e-12:
            raise ValueError('inaccurate constrained solve')
        diff = xp-self.x
        signed = self.lu.solve(db)
        change = self.H@diff
        terms = self.H@self.lu.solve(np.column_stack((db,lam-self.lam,rem-self.rem)))
        np.testing.assert_allclose(terms.sum(axis=1),change,atol=1e-7,rtol=1e-7)
        np.testing.assert_allclose(signed,self.lu.solve(self.b+db)-self.lu.solve(self.b),
                                   atol=1e-7,rtol=1e-7)
        slack = float(diff@(db-self.K@diff))
        if slack < -1e-7*max(1.,float(diff@db)):
            raise ValueError('expansive metric projection')
        return change, xp, rhs, dict(gap=gap, steps=steps, slack=slack,
                 changed=int(np.count_nonzero((xp==0)!=(self.x==0))),
                 active=int(np.sum(xp==0)), residual=float(np.linalg.norm(terms[:,2])))
