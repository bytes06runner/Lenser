"""Show the change from simulated clumps to observed source morphologies."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.s3_joint_report import replay


def plot(out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    from scipy.stats import binomtest

    (trial, cfg), (transfer, tc), _ = replay()
    a, b = trial['evaluation']['views'], transfer['evaluation']
    n, m = cfg['groups'], tc['groups']
    rows = [('Smooth', a['smooth'], n), ('Clumpy', a['knots'], n),
            ('Clumpy, varied slope', a['knots_slope'], n),
            ('Smooth twin', b['cosmos_twin'], m), ('COSMOS galaxy', b['cosmos'], m)]
    navy, gray, teal = '#102D48', '#536980', '#006F62'
    with plt.rc_context({'font.size':11,'text.color':navy,'xtick.color':gray,'ytick.color':navy,
                         'axes.spines.top':False,'axes.spines.bottom':False,
                         'axes.spines.left':False,'axes.spines.right':False}):
        fig = plt.figure(figsize=(12.7,7.0))
        fig.text(.035,.926,'Joint fitting helps with simulated knots but fails on Hubble galaxy shapes',
                 weight='bold',size=16)
        fig.text(.035,.869,'Random halo positions   /   Fixed cutoffs   /   All lensing and added halos are simulated',
                 color=gray)
        for x,color,marker,label in [(.045,gray,'D','Earlier search'),(.266,teal,'o','Joint fit with full source gradient')]:
            fig.add_artist(plt.Line2D([x],[.808],color=color,marker=marker,markersize=6,transform=fig.transFigure))
            fig.text(x+.015,.799,label,weight='bold',color=color)
        panels = [('A   Larger halo',1),('B   Smaller halo',0),('C   False alarms',None)]
        for j,(title,index) in enumerate(panels):
            left=.195+.269*j
            ax = fig.add_axes([left,.221,.197,.470])
            fig.text(left-.007,.725,title,weight='bold',size=12)
            ax.set(xlim=(-.04,1.07),ylim=(4.5,-.5))
            ax.set_xticks([0,.5,1])
            ax.xaxis.set_major_formatter(PercentFormatter(xmax=1,decimals=0))
            ax.set_yticks(range(len(rows)),[r[0] for r in rows] if j==0 else ['']*len(rows))
            ax.tick_params(length=0,pad=8)
            ax.grid(axis='x',color='#DCE5EB',lw=.8)
            ax.axhline(2.5,color='#A5B4C0',lw=1)
            for i,(_,table,total) in enumerate(rows):
                for arm,offset,color,marker in [('reference',-.15,gray,'D'),('source',.15,teal,'o')]:
                    stats = table[arm]
                    k = stats['false'] if index is None else stats['located'][index]
                    lo,hi = binomtest(k,total).proportion_ci(method='wilson')
                    y = i+offset
                    ax.hlines(y,lo,hi,color=color,lw=2,zorder=3)
                    ax.scatter(k/total,y,color=color,marker=marker,s=32,zorder=4)
                    ax.text(hi+.04,y,f'{k}/{total}',va='center',size=9,color=color,weight='bold')
        low,high=cfg['masses']
        fig.text(.035,.119,f'A and B require a flag within {cfg["localization"]} arcsec of the halo. '
                 f'Parent masses before truncation are {high:.0e} and {low:.0e} solar masses, respectively.',size=10,color=gray)
        fig.text(.035,.074,'Lines show marginal 95% Wilson intervals. Rows above the divider share simulated lenses. '
                 'The lower rows share Hubble sources.',size=10,color=gray)
        fig.text(.035,.029,'Panel C uses matched halo-free images. See the tables for all controls and the smooth, varied-slope condition.',
                 size=10,color=gray)
        with out.open('xb') as f:
            fig.savefig(f,dpi=155,format='png',facecolor='white')
        plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    plot(parser.parse_args().out)
