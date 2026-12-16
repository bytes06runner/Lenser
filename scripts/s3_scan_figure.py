"""Render the D-196 held placement comparison from checked group counts."""
import argparse
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.s3_scan_evidence import load, report


def plot(out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    from scipy.stats import binomtest
    report()
    trial, meta, _ = load('placement')
    cfg = meta['plan']
    n = cfg['groups']
    mass = max(cfg['masses'])
    navy, teal, gray, orange = '#122E48', '#067969', '#50647B', '#AC442C'
    plt.rcParams.update({'font.size':11, 'text.color':navy, 'xtick.color':gray, 'ytick.color':navy,
                         'axes.spines.top':False, 'axes.spines.bottom':False,
                         'axes.spines.left':False, 'axes.spines.right':False})
    fig = plt.figure(figsize=(12, 5.65))
    fig.text(.035,.915, 'Locating an extended halo depends on the background galaxy',
             weight='bold', size=18)
    fig.text(.035,.849, f'Fixed thresholds  /  {n} independent simulated lenses  /  '
             f'Parent mass $10^{{{np.log10(mass):.0f}}}$ solar masses  /  '
             f'Location tolerance {cfg["localization"]} arcsec', color=gray)
    panels = [(0.219, 'A    Near a bright arc', 'peak'),
              (0.493, 'B    Random in a ring', 'area'),
              (0.767, 'C    False alarms', 'false')]
    views = ['smooth', 'smooth_slope', 'knots', 'knots_slope']
    names = ['Smooth', 'Smooth, varied slope', 'Clumpy', 'Clumpy, varied slope']
    for j,(left, title, key) in enumerate(panels):
        ax = fig.add_axes([left,.28,.198,.435])
        fig.text(left-.009, .757, title, weight='bold', size=12)
        ax.set(xlim=(-.035,1.025), ylim=(3.5,-.5))
        ax.set_xticks([0,.5,1.])
        ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
        ax.set_yticks(range(4), names if j==0 else ['']*4)
        ax.tick_params(length=0, pad=8)
        ax.grid(axis='x', color='#DCE5EB', lw=.8)
        ax.axhline(1.5, color='#DCE5EB', lw=.9)
        for i, v in enumerate(views):
            row = trial['evaluation'][v]['joint']
            measures = [(row['false'],0.,orange,'o')] if j==2 else [
                (row[key]['located'],-.139,teal,'o'), (row[key]['brightest'],.139,gray,'D')]
            for rate, offset, color, marker in measures:
                x, count = rate['rate'], rate['hits']
                lo, hi = binomtest(count, n).proportion_ci(method='wilson')
                np.testing.assert_allclose(rate['ci'], [lo, hi])
                ax.hlines(i+offset, lo, hi, lw=2.15, color=color, zorder=3)
                ax.scatter(x, i+offset, color=color, marker=marker, s=40, zorder=4)
                ax.text(hi+.042, i+offset, str(count), va='center', fontsize=10,
                        color=color, weight='bold')
    fig.text(.035,.158, '●  Search', color=teal, weight='bold')
    fig.text(.147,.158, '◆  Brightest pixel, same flags', color=gray, weight='bold')
    fig.text(.42,.158, '●  Flag on a matched image without an added halo', color=orange, weight='bold')
    fig.text(.035,.088, f'Labels show counts out of {n}. Lines show 95% Wilson intervals. '
             'Panels A and B count only flags near the injected position.', fontsize=10, color=gray)
    fig.text(.035,.041, 'Panel C uses the same negative for both placements. Rows are matched views of the same groups. Development simulations only.',
             fontsize=10, color=gray)
    with out.open('xb') as f:
        fig.savefig(f, dpi=155, format='png', facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    plot(parser.parse_args().out)
