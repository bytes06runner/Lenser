"""D-433. Paired scoring and coverage using pinned exterior-only predictions."""
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_detail as J

D,U,X = J.D,J.U,J.X
MODES = J.A.MODES
PRODUCER = '780a6e3acc5548818d12b4696f32fa2b4020a5bc'
PIN = '6f406f1b8a129b712f2d71ae30e8ea642d9cb308'


def read():
    spec = yaml.safe_load(X.CONFIG.read_text())
    cfg = yaml.safe_load(J.CONFIG.read_text())
    rows = {}
    for batch in range(2*spec['shards']):
        part,scene = divmod(batch,2)
        src = J.path(batch)
        if D.file_sha256(src)!=D.B.D.committed_sha(PIN,str(src.relative_to(ROOT))):
            raise ValueError('changed batch')
        doc = D.read_results(src)
        seed = doc['provenance']['seed']
        base,parent = U.P.archive(part,spec,seed)
        expected = J.config(dict(parent,part=part,parent407=D.file_sha256(X.path(part)),
                                  steps411=list(U.STEPS)),batch)
        if (D.B.D.archive(doc,J.__file__,seed)!=expected or not doc['results']['complete']
                or doc['provenance']['git_commit']!=PRODUCER):
            raise ValueError('wrong provenance')
        refs = [b for b in base if b['scene']==scene]
        for row,ref in zip(doc['results']['rows'],refs,strict=True):
            z, = row['records']
            a, = ref['records']
            key = row['galaxy'],z['site']
            if (row['galaxy']!=ref['galaxy'] or row['scene']!=scene
                    or z['site']!=a['site'] or z['original']!=a['identity']
                    or scene in rows.setdefault(key,{})):
                raise ValueError('wrong scene')
            draws = [v for name in spec['repeats'] for v in a['streams'][name]]
            if len(draws)!=len(spec['repeats'])*spec['exposures_per_repeat']:
                raise ValueError('incomplete exposure group')
            for draw,old in zip(z['draws'],draws,strict=True):
                if draw['identity']!={k:old[k] for k in ('key','image','normals','exterior')}:
                    raise ValueError('wrong exposure')
                if (not 0<draw['rank']<=sum(z['sizes'][1:]) or min(z['sizes'])<=0
                        or draw['df']['Native']!=0):
                    raise ValueError('wrong geometry or rank')
                for d,fold in zip((2,1),draw['folds'],strict=True):
                    if (not 0<=fold['covered']<=fold['size']==z['sizes'][d]
                            or not -1e-10<=fold['mean_overlap']<=1+1e-10):
                        raise ValueError('wrong validation support')
                    scores = np.array([fold['risk'][m] for m in MODES])
                    if scores.shape!=(len(MODES),2) or not np.isfinite(scores).all() or (scores[:,0]<0).any():
                        raise ValueError('invalid losses')
            rows[key][scene] = z
    for pair in rows.values():
        p,q = pair[0],pair[1]
        if any(p[k]!=q[k] for k in ('axis','masks','sizes','source_step','sky','original')):
            raise ValueError('unpaired masks')
        for x,y in zip(p['draws'],q['draws'],strict=True):
            if any(x['identity'][k]!=y['identity'][k] for k in ('key','normals')):
                raise ValueError('unpaired noise')
    return cfg,rows


def coverage(pair,cfg):
    fractions = np.array([[[f['covered']/f['size'] for f in row['folds']]
                          for row in pair[scene]['draws']] for scene in (0,1)])
    worst = fractions.min(axis=(0,2))
    ok = worst>=cfg['minimum_view_fraction']
    return int(ok.sum()),len(ok),float(worst.min()),bool(ok.mean()>=cfg['minimum_paired_fraction'])


def disk(pair):
    risk = np.array([[[[f['risk'][m] for m in MODES] for f in draw['folds']]
                      for draw in pair[scene]['draws']] for scene in (0,1)])
    return risk.mean(axis=1)


def aggregate(disks):
    galaxies = sorted({g for g,_ in disks})
    if len(galaxies)<2:
        raise ValueError('insufficient galaxies')
    means = np.array([np.mean([z for (g,_),z in disks.items() if g==gal],axis=0)
                      for gal in galaxies])
    return galaxies,means


def improves(scores,tol):
    base = scores[:-1]
    delta = base-scores[-1]
    scale = np.maximum(1,np.maximum(abs(base),abs(scores[-1])))
    return delta>tol*scale


def line(*cells):
    print(' | '.join(f'{v:.10g}' if isinstance(v,(float,np.floating)) else str(v) for v in cells))


def table(title,note,*labels):
    print(f'\n## {title}\n\n{note}\n')
    line(*labels)
    line(*(['---']*len(labels)))


def report():
    cfg,rows = read()
    print('# D-433 · Reciprocal exterior prediction\n')
    print('[Protocol](../research/P6_arc_detail.md) · [Audit](../audits/P6_arc_detail_review.md)\n')
    print('Development simulations only. Native is the fold-specific conditional baseline. '
          'No original search pixels were scored. A and B are repeated noise pairs on '
          'the same galaxies. The two directions share their base fit.')
    table('Coverage','Matched draws require adequate overlap in both directions of both '
          'scenes. Minimum is the smallest fraction of supported pixels in any view. '
          'The strip axis is an index from zero. RMS is the prior before blur.',
          'Galaxy','Disk','Axis','F','Positive side','Negative side','Length (arcsec)','RMS (counts)',
          'Matched draws','Minimum','Pass')
    passed = []
    for (g,s),pair in sorted(rows.items()):
        z = pair[0]
        good,total,minimum,ok = coverage(pair,cfg)
        passed.append(ok)
        line(g,s,z['axis'],*z['sizes'],z['source_step']*cfg['length_source_steps'],
             z['sky']*cfg['detail_rms_sky_units'],f'{good}/{total}',minimum,ok)
    totals = [coverage(pair,cfg) for pair in rows.values()]
    draws = [v for pair in rows.values() for r in pair.values() for v in r['draws']]
    folds = [z for draw in draws for z in draw['folds']]
    print(f'\n{sum(passed)}/{len(rows)} disks pass. '
          f'{sum(x[0] for x in totals)}/{sum(x[1] for x in totals)} matched draws qualify. '
          f'{len(draws)} fits, {len(folds)} directional folds, '
          f'{sum(z["size"] for z in folds)} pixel evaluations. Repeated pixels are dependent.')
    table('Detail flexibility','Mean retained columns per view and incremental effective degrees '
          'of freedom across scenes and draws. Same marginal detail covariance in both arms.',
          'Galaxy','Disk','Rank',*MODES)
    for (g,s),pair in sorted(rows.items()):
        stats = [[d['rank'],*[d['df'][m] for m in MODES]] for z in pair.values() for d in z['draws']]
        line(g,s,*np.mean(stats,axis=0))
    disks = {key:disk(pair) for key,pair in rows.items()}
    labels = [m+' '+loss for m in MODES for loss in ('MSE','NLL')]
    table('Fold scores','Draw averages on all validation pixels. MSE in counts squared, '
          'joint negative log density (NLL) in nats per pixel. Lower is better for both. '
          'The direction names the donor first.','Galaxy','Disk','Scene','Direction',*labels)
    for (g,s),risk in sorted(disks.items()):
        for i,scene in enumerate(('Control','Injection')):
            for j,direction in enumerate(('Positive to negative','Negative to positive')):
                line(g,s,scene,direction,*risk[i,j].ravel())
    gals,means = aggregate(disks)
    table('Scene and galaxy averages','Equal weight within each level. No coverage pruning.',
          'Group','Scene',*labels)
    for g,m in zip([*gals,'All'],[*means,means.mean(axis=0)],strict=True):
        for scene,risk in zip(('Control','Injection','Both'),[*m,m.mean(axis=0)],strict=True):
            line(g,scene,*risk.mean(axis=0).ravel())
    overall = means.mean(axis=(0,1,2))
    table('Relative changes','Descriptive changes on unrounded aggregates. '
          'Positive is lower error for Shared. The gate below uses absolute gains with '
          'a scaled tolerance.', 'Comparator','MSE reduction (%)','NLL reduction (nats per pixel)')
    for m,values in zip(MODES[:-1],overall[:-1],strict=True):
        reduction = values-overall[-1]
        line(m,100*reduction[0]/values[0] if values[0]>0 else 'N/A',reduction[1])
    table('Decision','Gains are comparator minus Shared, before rounding. Positive favors '
          'Shared. Pass requires all gains above tolerance in that row.',
          'Omit',*[s+' gain' for s in labels[:4]],'Pass')
    checks = []
    for omit in (None,*gals):
        scores = means[[g!=omit for g in gals]].mean(axis=(0,1,2))
        checks.append(bool(improves(scores,cfg['change_tolerance']).all()))
        line(omit if omit is not None else 'None',*(scores[:-1]-scores[-1]).ravel(),checks[-1])
    print(f'\nCoverage passes = {all(passed)}. Prediction passes = {all(checks)}. '
          f'Advance to localization screen = {all(passed) and all(checks)}.')


if __name__=='__main__':
    report()
