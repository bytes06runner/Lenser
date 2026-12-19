"""Independently solve the full source fit for selected D-255 candidates."""
from pathlib import Path
import sys
import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_probe_report as R
from lenser import provenance
from lenser.arc_dual import solve_light
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results
from lenser.source_grid import hats

P = R.D.P
PATH = ROOT/'results/p6/s3_arc_dual_v1.json'


def plan():
    return dict(pilot=file_sha256(R.PATH), settings=R.D.plan())


def verify(record, previous, tolerance):
    unit = max(1.,record['loss'])
    if not (0 <= record['gap'] <= tolerance*unit and record['min_dual'] >= 0
            and record['lower'] <= previous['loss'] + 1.e-9*unit
            and record['loss'] >= previous['loss']-previous['gap']-1.e-9*unit):
        raise ValueError('nonoverlapping numerical intervals')


def run(settings):
    doc = read_results(R.PATH)
    cfg,scans,maps,dist = R.validate(doc)
    grid = np.array(doc['results']['grid'])
    old = read_results(P.K.O.B.PATH)['results']
    row = old['rows'][cfg['cal_groups']+settings['pair']]
    P.setup(settings['config'],grid)
    images = []
    pair = P.S.measure(((row['id'][-1],row['galaxy']),False),
                       score=lambda model,image:images.append(image))
    if pair['images'][:2] != doc['results']['images']:
        raise ValueError('changed pixels')
    model = P.S.model
    penalty = P.L.gradient(model.n,model.cfg['smooth_width'])
    records = []
    for i,im in enumerate(images[:2]):
        (obs,w,u,v),digest = R.D.geometry(im)
        if digest != doc['results']['digests'][i]:
            raise ValueError('different main lens fit')
        winner = int(np.argmax(maps['profiled'][i]))
        near = dist<=cfg['localization']
        if not near.any():
            raise ValueError('no candidate near target')
        local = int(np.argmax(np.where(near,maps['profiled'][i],-np.inf)))
        rhs = np.r_[w*obs,np.zeros(penalty.shape[0])]
        for role,idx in [('null',None),('winner',winner),('nearby',local)]:
            dx,dy = (0.,0.) if idx is None else P.K.fields[idx]
            light = hats(u-dx,v-dy,model.n,model.step)
            design = sparse.vstack([sparse.diags(w)@P.K.blur@light,penalty],format='csr')
            solution,record = solve_light(design,rhs,model.cfg['initial_steps'],settings['tolerance'])
            # Cross-check blur and interpolation via a separate direct renderer.
            ray = P._sample(u-dx,v-dy,model.n,model.step,solution,solution,False)
            f = P.K.O.padded
            j = (f.n-model.f.n)//2
            pred = f.project(ray).reshape(f.n,f.n)[j:-j,j:-j].ravel()
            direct = (np.sum((w*(pred-obs))**2)+np.sum((penalty@solution)**2))/2
            np.testing.assert_allclose(direct,record['loss'],rtol=1.e-9)
            previous = scans[i]['null'] if idx is None else scans[i]['candidates'][idx]
            verify(record,previous,settings['tolerance'])
            records.append(dict(**record,exposure=i,role=role,index=idx,
                                previous=previous['loss'],prior_gap=previous['gap'],direct=direct))
            print(i,role,record,flush=True)
    return records


def main():
    meta = plan()
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=meta['settings']['config']['seed'],config=dict(meta,fingerprint=stamp),
        dataset_version='D-255 reference pair, independent constrained solve',entry_point=__file__,
        repo_root=ROOT,packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy','scikit-learn'))
    if p['git_dirty'] or PATH.exists():
        raise ValueError('clean code and fresh path required')
    records = run(meta['settings'])
    if stamp!=provenance.code_fingerprint(ROOT) or meta!=plan():
        raise ValueError('changed inputs')
    write_results(PATH,results=dict(records=records),provenance=p)


def validate(doc):
    import runpy
    pin = runpy.run_path(str(ROOT/'kaggle/jobs/p6_s3_arc_dual/launch.py'))['PINNED_COMMIT']
    src = doc['provenance']
    meta = plan()
    if (src['git_dirty'] or src['git_commit']!=pin or not src['entry_point']['clean'] or
            src['entry_point']['path']!='scripts/s3_arc_dual.py' or
            src['seed']!=meta['settings']['config']['seed'] or
            src['config']!=dict(meta,fingerprint=src['config']['fingerprint'])):
        raise ValueError('changed analysis')
    cfg,scans,maps,dist = R.validate(read_results(R.PATH))
    near = dist<=cfg['localization']
    if not near.any():
        raise ValueError('no candidate near target')
    expected = []
    for i,s in enumerate(maps['profiled']):
        expected.extend([(i,'null',None),(i,'winner',int(np.argmax(s))),
                         (i,'nearby',int(np.argmax(np.where(near,s,-np.inf))))])
    rows = doc['results']['records']
    if [(r['exposure'],r['role'],r['index']) for r in rows]!=expected:
        raise ValueError('changed candidates')
    for r in rows:
        scan = scans[r['exposure']]
        ref = scan['null'] if r['index'] is None else scan['candidates'][r['index']]
        if (r['previous']!=ref['loss'] or r['prior_gap']!=ref['gap'] or
                not 0<r['steps']<=cfg['initial_steps'] or
                not np.isfinite([r[k] for k in ['loss','gap','lower','direct','min_dual']]).all()):
            raise ValueError('changed reference or invalid solve')
        verify(r,ref,meta['settings']['tolerance'])
        np.testing.assert_allclose(r['direct'],r['loss'],rtol=1.e-9)
        np.testing.assert_allclose(r['loss']-r['lower'],r['gap'],rtol=0.,atol=1.e-9*max(1.,r['loss']))
    return rows


def report():
    rows = validate(read_results(PATH))
    print('# Independent constrained fit on previously examined images\n')
    print('Generated by `scripts/s3_arc_dual.py --report` from [the numerical replay]'
          '(../../results/p6/s3_arc_dual_v1.json) and [the original trial](P6_arc_probe.md). '
          'Winner and best nearby candidate use the original refitted scores. '
          'Loss includes smoothing. The interval uses the independently feasible dual and primal. '
          'All checks are conditional on numerical precision.\n')
    print('| Exposure | Fit | Index | Original loss | Independent lower | Independent upper | Gap | Direct discrepancy |')
    print('|---|---|---:|---:|---:|---:|---:|---:|')
    for r in rows:
        name = 'injected' if r['exposure'] else 'negative'
        print(f"| {name} | {r['role']} | {r['index']} | {r['previous']:.10f} | {r['lower']:.10f} | "
              f"{r['loss']:.10f} | {r['gap']:.3g} | {abs(r['direct']-r['loss']):.3g} |")
    print('\nThe original and independent numerical intervals overlap within tolerance. '
          'This checks selected optimizations for one galaxy. It does not validate a detection.')


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--report',action='store_true')
    if parser.parse_args().report:
        report()
    else:
        main()
