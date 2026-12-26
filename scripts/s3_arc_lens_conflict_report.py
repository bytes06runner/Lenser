"""D-418. Isolate which scene components change feasible residual intervals."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_bound_report as B

F, C, table, line = B.F, B.C, B.table, B.line
PAIRS = C.L.PAIRS
MAIN = tuple(k+k[1] for k in F.FULL)
HYBRID = tuple(k+('I' if k[1]=='C' else 'C') for k in F.FULL)


def components(z):
    control,x = F.maps(z)
    terms = {}
    for p,f,d in product(range(2),repeat=3):
        code = ''.join('CI'[i] for i in (p,f,d))
        h,m = z[2,d].copy(),z[p,f].copy()
        C.close(h+m,x[code[:2]]+(h-z[2,f]))
        terms[code] = h,m,control
    return terms


def prepare():
    # Pin and construct all diagnostic terms before the spatial metadata is read.
    raw = {}
    for batch in range(2*len(PAIRS)):
        path = C.C.path(batch)
        if C.D.file_sha256(path)!=C.D.B.D.committed_sha(C.PIN,str(path.relative_to(ROOT))):
            raise ValueError('unverified batch')
        doc = C.D.read_results(path)
        name = doc['provenance']['config']['pair414']
        for row in doc['results']['rows']:
            z, = row['records']
            key = z['site'],name
            if key in raw:
                raise ValueError('duplicate site')
            raw[key] = components(C.average(z['exposures'])[0])
    return raw


def inputs():
    raw = prepare()
    rows,ref = B.inputs()
    index = {}
    for r in rows:
        for name in PAIRS:
            site,j = r['site'],r['j']
            z = C.average(r['cross'][name])[0]
            control,maps = F.maps(z)
            for code,(h,m,c) in raw.pop((site,name)).items():
                np.testing.assert_array_equal(c,control)
                np.testing.assert_array_equal(h,maps['H'+code[2]])
                np.testing.assert_array_equal(m,z['CI'.index(code[0]),'CI'.index(code[1])])
                if code in MAIN:
                    P = maps[code[:2]]
                    C.P.Q.check_order(h+m,P)
                    C.close(F.position(h+m,r)['gap'],F.position(P,r)['gap'])
                for clear in (False,True):
                    key = (site,name,code,clear)
                    planes = list(B.constraints(h,m,c,j,clear,f'{site} {name}'))
                    if code in ('CCC','III') and planes!=ref[site,name,code[:2],clear]:
                        raise ValueError('changed D-417 constraints')
                    index[key] = planes
    if raw:
        raise ValueError('unused sites')
    return rows,index


def groups(rows):
    near = [r for r in rows if r['near']]
    for omit in [None,*sorted({r['galaxy'] for r in near})]:
        sites = [r['site'] for r in near if r['galaxy']!=omit]
        for names in (PAIRS,*[(p,) for p in PAIRS]):
            yield ('Nearby' if omit is None else f'Omit {omit}'),sites,names
    for r in rows:
        yield r['site'],[r['site']],PAIRS
        if r['near']:
            for name in PAIRS:
                yield r['site'],[r['site']],(name,)


def report(rows,index):
    print('# D-418 · Which substitution changes the residual bounds?\n')
    print('[Protocol](../research/P6_arc_lens_conflict.md) · [Bounds](P6_arc_lens_bound.md)\n')
    print('Development simulations. P supplies the prediction, F the smooth filter and D '
          'the direct halo filter. C means control fit and I injected fit. The no-halo '
          'reference always uses the control fit. Fractions scale the smooth score in both '
          'scenes. Nearest beats zero and all rivals. Clear also beats all control trials. '
          'Best gap is the maximum of the minimum gap. Strict bounds are rounded.\n')
    for title,note,codes in [
            ('Same filter for both terms','III is original. CII changes the prediction. '
             'ICC changes the whole filter. CCC changes both.',MAIN),
            ('Separate direct filter','These artificial combinations isolate score '
             'components. They do not correspond to a fitted detector.',HYBRID)]:
        table(title,note+' LP requires a resolved positive best gap to pass. Constant '
              'blockers make the interval empty regardless of the other constraints.',
              ['Group','Pairs','PFD','Rule','Interval','LP','Best gap','Lower',
               'Lower source','Upper','Upper source','Constant blocker'])
        for group,sites,names in groups(rows):
            for clear in (False,True):
                for code in codes:
                    planes = [p for site in sites for name in names
                              for p in index[site,name,code,clear]]
                    line(group,','.join(names),code,'Clear' if clear else 'Nearest',
                         *B.bound_row(planes))


if __name__=='__main__':
    report(*inputs())
