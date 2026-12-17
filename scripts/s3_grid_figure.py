"""Plot COSMOS positions and actual recovery on two distinct samples."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.s3_grid_report import replay, NAMES


def plot(path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    from scipy.stats import binomtest
    data,cfg = replay()
    updated,fresh = replay(True)
    rows = [(data,cfg,k) for k in ('baseline','source','detector')]
    rows.extend((updated,fresh,k) for k in ('baseline','source','detector','updated'))
    navy,grey,teal,red = '#102D48','#526980','#006F62','#AB432C'
    with plt.rc_context({'font.size':11,'text.color':navy,'xtick.color':grey,'ytick.color':navy,
                         'axes.spines.top':False,'axes.spines.bottom':False,
                         'axes.spines.left':False,'axes.spines.right':False}):
        fig = plt.figure(figsize=(13,7.4))
        fig.text(.035,.926,'Where the search points and which halos it detects',size=18,weight='bold')
        fig.text(.035,.868,'Hubble COSMOS galaxy shapes   /   Simulated lensing and halos   /   Separate galaxy samples above and below the line',color=grey)
        for x,color,marker,label in [(.04,grey,'D','Position within tolerance'),(.29,teal,'o','Also passed the cutoff'),(.55,red,'s','False alarm without a halo')]:
            fig.add_artist(plt.Line2D([x],[.806],color=color,marker=marker,markersize=6,transform=fig.transFigure))
            fig.text(x+.014,.799,label,color=color,weight='bold')
        for j,(title,index) in enumerate([('A   Smaller halo',0),('B   Larger halo',1),('C   False alarms',None)]):
            left = .207+.269*j
            ax = fig.add_axes([left,.183,.207,.518])
            fig.text(left-.006,.739,title,weight='bold',size=12)
            ax.set(xlim=(-.035,1.04),ylim=(len(rows)-.5,-.5))
            ax.set_xticks([0,.5,1])
            ax.xaxis.set_major_formatter(PercentFormatter(xmax=1,decimals=0))
            ax.set_yticks(range(len(rows)),[NAMES[k] for _,_,k in rows] if j==0 else ['']*len(rows))
            ax.tick_params(length=0,pad=8)
            ax.grid(axis='x',color='#DCE5EB',lw=.8)
            ax.axhline(2.5,color='#97ACBD',lw=1)
            for i,(d,settings,k) in enumerate(rows):
                n = settings['groups']
                a = d['evaluation']['views']['cosmos']['arms'][k]
                series = [(a['false'],0,red,'s')] if index is None else [
                    (a['near'][index],-.16,grey,'D'),(a['located'][index],.16,teal,'o')]
                for value,dy,color,marker in series:
                    lo,hi = binomtest(value,n).proportion_ci(method='wilson')
                    ax.hlines(i+dy,lo,hi,color=color,lw=2,zorder=3)
                    ax.scatter(value/n,i+dy,color=color,marker=marker,s=29,zorder=4)
                    ax.text(hi+.036,i+dy,f'{value}/{n}',va='center',color=color,fontsize=9,weight='bold')
        lo,hi = cfg['masses']
        fig.text(.035,.086,f"Parent masses before truncation are {lo:.0e} and {hi:.0e} solar masses. "
                 f"Tolerance is {cfg['localization']} arcsec. Lines show marginal 95% Wilson intervals.",size=10,color=grey)
        fig.text(.035,.042,'Compare methods within each sample. Cutoffs use the same total calibration flags across galaxy and smooth twin views.',size=10,color=grey)
        with path.open('xb') as f:
            fig.savefig(f,dpi=145,format='png',facecolor='white')
        plt.close(fig)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    plot(parser.parse_args().out)
