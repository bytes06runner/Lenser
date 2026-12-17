"""D-203. Plot verified matched calibration and its source-specific limits."""
import argparse
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.s3_matched_report import verified


def plot(out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    from scipy.stats import binomtest

    trial, cfg = verified()
    n = cfg['groups']
    current = trial['comparison']['current']['views']
    old = trial['evaluation']['views']
    navy, gray, teal, rust = '#102D48', '#536980', '#006F62', '#AD4B26'
    methods = [(current, 'pooled', gray, 'D', 'Common cutoff'),
               (old, 'split', rust, 's', 'Earlier split'),
               (current, 'split', teal, 'o', 'Recalibrated split')]
    rows = [('smooth','Smooth'), ('smooth_slope','Smooth, varied slope'),
            ('knots','Clumpy'), ('knots_slope','Clumpy, varied slope')]
    def mass(i):
        return f'$10^{{{np.log10(cfg["masses"][i]):.0f}}}$'
    with plt.rc_context({'font.size':11, 'text.color':navy, 'xtick.color':gray, 'ytick.color':navy,
                         'axes.spines.top':False, 'axes.spines.bottom':False,
                         'axes.spines.left':False, 'axes.spines.right':False}):
        fig = plt.figure(figsize=(12, 6.4))
        fig.text(.035,.918,'A different cutoff helps locate larger halos only on smooth sources',
                 weight='bold', size=16)
        fig.text(.035,.856, f'{n} simulated lens groups   /   Random positions in a ring   /   '
                 f'Location tolerance {cfg["localization"]} arcsec   /   Parent masses before truncation', color=gray)
        for i, (_, _, color, marker, name) in enumerate(methods):
            x = [.043,.28,.486][i]
            fig.add_artist(plt.Line2D([x],[.789],color=color,marker=marker,markersize=6,transform=fig.transFigure))
            fig.text(x+.015,.779,name,weight='bold',color=color)
        panels = [(f'A   Located at {mass(1)} M$_{{\\odot}}$', 1, 1.),
                  (f'B   Located at {mass(0)} M$_{{\\odot}}$', 0, .30),
                  ('C   False alarms', None, .30)]
        for j,(title, index, upper) in enumerate(panels):
            left = .216+.268*j
            ax = fig.add_axes([left,.214,.207,.445])
            fig.text(left-.005,.693,title,weight='bold')
            ax.set(xlim=(-.04*upper,1.08*upper),ylim=(3.5,-.5))
            ax.set_xticks(np.linspace(0.,upper,3 if j==0 else 4))
            ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
            ax.set_yticks(range(4),[r[1] for r in rows] if j==0 else ['']*4)
            ax.tick_params(length=0,pad=8)
            ax.grid(axis='x',color='#DCE5EB',lw=.8)
            ax.axhline(1.5,color='#DCE5EB',lw=1)
            for i,(key,_) in enumerate(rows):
                for m,(data,method,color,marker,_) in enumerate(methods):
                    r = data[key][method]
                    k = r['false'] if index is None else r['located'][index]
                    lo, hi = binomtest(k,n).proportion_ci(method='wilson')
                    if hi > upper:
                        raise ValueError('interval outside plot range')
                    y = i + (m-1)*.23
                    ax.hlines(y,lo,hi,color=color,lw=2,zorder=3)
                    ax.scatter(k/n,y,color=color,marker=marker,s=29,zorder=4)
                    ax.text(hi+.047*upper,y,str(k),va='center',size=9,color=color,weight='bold')
        fig.text(.035,.092,f'Counts out of {n} with marginal 95% Wilson intervals. Panels B and C use a narrower scale. '
                 'Rows share the same lenses.',size=10,color=gray)
        fig.text(.035,.043,'Both new rules had equal calibration flags. False alarms use images without an added halo. '
                 'Exploratory simulations only.',size=10,color=gray)
        with out.open('xb') as f:
            fig.savefig(f,dpi=155,format='png',facecolor='white')
        plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    plot(parser.parse_args().out)
