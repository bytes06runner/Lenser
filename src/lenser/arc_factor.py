"""Fixed-detector diagnostic for the D-277 matched cut maps."""
import numpy as np

ARMS = ('reference', 'noise', 'reconstruction', 'both')


def average(folds):
    return {k: np.mean([f['matched'][k] for f in folds], axis=0)
            for k in ('signal', 'cost', 'noise', 'baseline')}


def compare(parts, grid, pos, tol, fixed):
    """Always retain the injected term and cost. Re-select peak separately in every arm."""
    ref = np.asarray(parts['signal']) - parts['cost']
    noise, residual = np.asarray(parts['noise']), np.asarray(parts['baseline'])
    if (not len(grid) or ref.shape != (2*len(grid),) or noise.shape != ref.shape
            or residual.shape != ref.shape or not np.isfinite([ref,noise,residual]).all()):
        raise ValueError('invalid paired score maps')
    dist = np.tile(np.linalg.norm(grid-pos,axis=1),2)
    near = dist <= tol
    i,j = fixed
    if not (0 <= i < len(ref) and 0 <= j < len(ref) and near[i] and not near[j]):
        raise ValueError('incorrect fixed candidates')
    results = {}
    for key,scores in zip(ARMS,(ref,ref+noise,ref+residual,ref+noise+residual),strict=True):
        top = int(scores.argmax())
        a,b = [int(np.where(mask,scores,-np.inf).argmax()) for mask in (near,~near)]
        results[key] = dict(index=top,near=a,far=b,error=float(dist[top]),inside=bool(near[top]),
                            margin=float(scores[a]-scores[b]),fixed=float(scores[i]-scores[j]))
    def interaction(k):
        r,n,m,b = (results[key][k] for key in ARMS)
        return b-m-n+r
    np.testing.assert_allclose(interaction('fixed'),0.,atol=1.e-9)
    return dict(arms=results, interaction={k:interaction(k) for k in ('fixed','margin','error')})
