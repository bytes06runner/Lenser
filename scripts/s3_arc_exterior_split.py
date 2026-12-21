"""D-381. Cross exterior signal subtraction and exterior noise on a frozen fit."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_information_path as H

P, D, M = H.P, H.D, H.M
PATH = ROOT/'results/p6/s3_arc_exterior_split_v1.json'
PIN = 'a16d46097bdb3dd472093fced18bd81cd984590a'
ARMS = ('held','response','noise','residual')


def inputs():
    plan, jobs, seed = H.inputs()
    parent = D.read_results(H.PATH)
    sha = D.file_sha256(H.PATH)
    if (sha != D.B.D.committed_sha(PIN, str(H.PATH.relative_to(ROOT)))
            or not parent['results']['complete'] or D.B.D.archive(parent,H.__file__,seed)!=plan):
        raise ValueError('invalid path parent')
    plan.update(information_sha256=sha, switches=list(ARMS))
    return plan, list(zip(jobs,parent['results']['rows'],strict=True)), seed


def cross(values, var, e, h, op, projected=None, cov=None):
    if np.any(e&h) or not np.all(var>0) or not np.isfinite(var).all():
        raise ValueError('invalid masks or noise')
    x = values[h]
    y = op@values[e]
    direct = np.diag(var[h])
    combined = direct+(op*var[e])@op.T
    only_response = np.column_stack((x[:,:-1]-y[:,:-1],x[:,-1]))
    only_noise = np.column_stack((x[:,:-1],x[:,-1]-y[:,-1]))
    mats = dict(held=H.gram(x,direct),response=H.gram(only_response,direct),
                noise=H.gram(only_noise,combined),residual=H.gram(x-y,combined))
    validate(mats)
    return {k:P.packed(v) for k,v in mats.items()}


def validate(mats):
    # Last coordinate is a realized noise sample and changes across b.
    for lo,hi in [('held','noise'),('response','residual')]:
        a = mats[lo][:-1,:-1]
        delta = a-mats[hi][:-1,:-1]
        scale = np.sqrt(np.maximum(np.diag(a),1e-12))
        if np.linalg.eigvalsh(delta/np.outer(scale,scale))[0] < -1e-7:
            raise ValueError('added noise increased ideal information')


def measure(item):
    job, prior = item
    row = H.replay(job,cross)
    if any(row[k]!=prior[k] for k in ('galaxy','scene','digest','stream')):
        raise ValueError('wrong scene')
    current, = row['records']
    old, = prior['records']
    if current['site']!=old['site']:
        raise ValueError('wrong site')
    for bank in P.MATRICES:
        for key in ('held','residual'):
            np.testing.assert_allclose(current['arms'][bank][key],old['arms'][bank][key],
                                       rtol=1e-7,atol=1e-8)
    return row


def split(q):
    base, response, noise, both = (q[k] for k in ARMS)
    a = ((base-response)+(noise-both))/2
    b = ((base-noise)+(response-both))/2
    np.testing.assert_allclose(a+b,base-both,rtol=1e-7,atol=1e-9)
    return a,b,both-response-noise+base


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,H.E.R.setup)
