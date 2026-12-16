"""Development figure from immutable public results, with per-group denominators."""
import argparse
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.s3_evidence import load, check_probs


def profile_values():
    profile, cfg, _ = load('profile')
    ref, _, digest = load('bending')
    if digest != cfg['parent']:
        raise ValueError('mismatched parent')
    views = ('repeat', 'galaxy', 'slope', 'both')
    check_probs(np.array(profile['features']), ref['fitted'], profile['methods'], views)
    n = cfg['plan']['groups']
    x = np.asarray(profile['features'])
    w = ref['fitted']['bending']
    z = (x[..., :19]-w['mean'])/w['scale']
    flags = (z @ np.array(w['weight']).T + w['bias']).argmax(-1)[:, :, 0] != 0
    groups = profile['methods']['bending']['both']['by_slope']
    fractions = []
    for i, slope in enumerate(cfg['plan']['slopes']):
        r = flags[-1, i::2]
        np.testing.assert_allclose(r.mean(), 1 - groups[str(slope)]['recall'][0])
        fractions.append((slope, int(r.sum()), len(r)))
    return n, [profile['changes']['bending']['accuracy'][v] for v in views], fractions


def plot(path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from scipy.stats import binomtest
    n, rows, rates = profile_values()
    navy, teal, orange, gray = '#17324A', '#087968', '#B7401F', '#425B70'
    plt.rcParams.update({'font.size':11, 'text.color':navy, 'xtick.color':gray,
                         'ytick.color':navy, 'axes.labelcolor':gray, 'axes.spines.top':False,
                         'axes.spines.right':False, 'axes.spines.left':False, 'axes.spines.bottom':False})
    fig = plt.figure(figsize=(12, 5.3))
    a, b = fig.add_axes([.17,.295,.365,.425]), fig.add_axes([.675,.295,.29,.425])
    fig.text(.04,.91,'How the main lens changes classifier performance', size=19, weight='bold')
    fig.text(.04,.845, f'Fixed models  /  {n} fresh simulated lens groups  /  Three balanced classes per condition', color=gray)
    fig.text(.04,.755, 'A    Accuracy gain over source features alone', weight='bold', size=12)
    fig.text(.586,.755, 'B    False alarms when both change', weight='bold', size=12)
    for ax in (a,b):
        ax.tick_params(length=0, pad=6)
        ax.grid(axis='x', color='#DDE5EB', linewidth=.8)
        ax.set_axisbelow(True)
    a.axvline(0, color=gray, lw=1.3)
    a.set_yticks(range(4), ['Repeat','New source','New slope','Both changed'])
    a.set_xticks([-5, 0, 5, 10, 15, 20, 25, 30])
    a.set(xlim=(-6,31), ylim=(3.55,-.55))
    a.set_xlabel('Change in percentage points', labelpad=11)
    for i, row in enumerate(rows):
        x = row['mean']*100
        lo, hi = np.array(row['ci'])*100
        col = teal if lo > 0 else navy
        a.hlines(i,lo,hi,color=col,lw=2.5)
        a.scatter(x, i, color=col, s=65, zorder=3)
        a.text(x, i-.2, f'{x:+.1f}', weight='bold', color=col, ha='center')
    b.set_xlim(-4,104)
    b.set_ylim(1.42,-.55)
    b.set_xticks(np.arange(0,101,20))
    b.set_yticks([0,1],[f'γ = {g:.2f}' for g, _, _ in rates])
    b.set_xlabel('Smooth lenses falsely flagged (%)', labelpad=11)
    for i, (_, hits, count) in enumerate(rates):
        lo, hi = np.array(binomtest(hits, count).proportion_ci(method='wilson'))*100
        x = 100*hits/count
        col = orange if i else navy
        b.hlines(i,lo,hi,color=col,lw=2.5)
        b.scatter(x, i, color=col, s=65, zorder=3)
        b.text(x, i-.15, f'{hits}/{count}', color=col, weight='bold', ha='right' if i else 'center')
    fig.text(.04,.116, 'A   Bending classifier minus the source baseline, with paired 95% bootstrap intervals across lens groups.', size=10, color=gray)
    fig.text(.04,.064, 'B   False flags by density slope γ, with 95% Wilson intervals. Larger γ means a steeper profile. Exploratory simulations only.', size=10, color=gray)
    with path.open('xb') as f:
        fig.savefig(f, dpi=165, format='png', facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    plot(parser.parse_args().out)
