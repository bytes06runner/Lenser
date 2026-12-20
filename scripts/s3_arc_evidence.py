"""D-321. Archive-only comparison using D-320 image-side products."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_overlap_report as R
from lenser import arc_evidence as E
D = R.D
PATH = ROOT/'results/p6/s3_arc_evidence_v1.json'


def inputs():
    plan,_,seed,entries = R.rows()
    plan['overlap'] = D.file_sha256(R.A.PATH)
    plan['lens_prior'] = dict(unit=0.5,absent=0.5)
    return plan,seed,entries


def evaluate(entries):
    out = []
    for key,group,z,old in entries:
        arms = {}
        for arm in ('base','light'):
            v = z['arms'][arm]
            arms[arm] = E.score(*E.image_products(v),v['n'],v['logdet'])
        orig = old['directions'][0]['arms']['high']
        np.testing.assert_allclose(arms['base']['scores']['base'],orig['scores'],atol=1.e-7)
        np.testing.assert_allclose(arms['base']['loss']['base'],orig['loss'],atol=1.e-7)
        out.append(dict(key=list(key),group=group,arms=arms))
    return out


def main():
    if PATH.exists():
        raise FileExistsError(PATH)
    plan,seed,entries = inputs()
    stamp = D.provenance.code_fingerprint(ROOT)
    meta = D.provenance.collect(seed=seed,config=dict(plan,fingerprint=stamp),entry_point=__file__,
        dataset_version='D-320 fixed development products',repo_root=ROOT)
    if meta['git_dirty']:
        raise ValueError('dirty producer')
    rows = evaluate(entries)
    if stamp!=D.provenance.code_fingerprint(ROOT) or plan['overlap']!=D.file_sha256(R.A.PATH):
        raise ValueError('changed inputs')
    D.write_results(PATH,results=dict(rows=rows),provenance=meta)


if __name__=='__main__':
    main()
