"""D-299. Separate threshold failure from wrong peaks without changing the detector."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_modes_report as M, s3_arc_chance as C


def breakdown(values,near,cut):
    pos = values.argmax(1)
    win = near[np.arange(len(near)),pos]
    alarm = values.max(1)>cut
    any_near = np.where(near,values,-np.inf).max(1)>cut
    parts = [win&alarm,~win&any_near,win&~alarm,~win&~any_near]
    np.testing.assert_array_equal(np.sum(parts,axis=0),1)
    return parts


def report():
    cfg,plan,groups,records = M.read()
    grid = np.tile(plan['meta']['grid'],(2,1))
    truth = np.array([r['position'] for r in groups['eval']])
    distance = np.linalg.norm(grid[None,:,:]-truth[:,None,:],axis=-1)
    near = distance<=cfg['localization']
    print('# What limits the angular search?\n')
    print('D-299 · [Paired development screen](P6_arc_modes.md). The same fixed cutoffs '
          'and original maps are used below. Supplied sites enter only after scoring.\n')
    print('Method | Hit | Nearby clears but loses | Nearby wins below cut | Neither | Control and injection both alarm | Same winning location')
    print('---|---:|---:|---:|---:|---:|---:')
    extra = []
    for k,cut in records['cal']['cuts'].items():
        neg = np.array([max(z['fits'][0][k]) for z in records['cal']['rows']])
        ev = np.array([[r[k] for r in z['fits']] for z in records['eval']['rows']])
        parts = breakdown(ev[:,1],near,cut)
        alarm = ev.max(-1)>cut
        peaks = ev.argmax(-1)
        repeated = (peaks[:,0]%int(len(grid)/2))==(peaks[:,1]%int(len(grid)/2))
        print(k+' | '+' | '.join(str(int(v.sum())) for v in [*parts,alarm.all(1),repeated]))
        ps = [C.chance(np.linalg.norm(grid[j]),cfg['annulus_arcsec'],cfg['localization'])
              for j in peaks[alarm[:,1],1]]
        # Deleting one calibration galaxy at fixed flag budget diagnoses order-statistic fragility.
        cuts = np.array([max(0.,np.sort(np.delete(neg,i))[-1-cfg['calibration_flags']]) for i in range(len(neg))])
        hits = [breakdown(ev[:,1],near,z)[0].sum() for z in np.unique(cuts)]
        extra.append(f'{k} | {sum(ps):.4f} | {C.tail(ps,int(parts[0].sum())):.4f} | '
                     f'{cuts.min():.4f}–{cuts.max():.4f} | {min(hits)}–{max(hits)}')
    print('\nNeither means the best nearby candidate is below or at the cutoff and loses to a '
          'distant candidate. The distant candidate may itself be below cutoff.\n')
    print('Method | Expected accidental overlaps | Count tail | Leave-one-out cutoff range | Hit range')
    print('---|---:|---:|---:|---:')
    print('\n'.join(extra))
    print('\nThe geometric reference redraws positions uniformly in the simulated annulus with '
          'alarm sites held fixed. Leave-one-out drops each calibration galaxy in turn at fixed '
          'flag budget. Neither calculation is a new decision rule or independent validation.')


if __name__=='__main__':
    report()
