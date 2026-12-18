"""Plot paired peak scores, sky positions and alarms on the same COSMOS scenes."""
import argparse
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_strength_report as R


def plot(out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Rectangle

    old, run, meta = R.replay()
    cfg = meta['long']
    cuts = dict(run['cuts'], original=old['cuts']['refit'])
    data = {}
    for arm in R.ARMS:
        if cuts[arm] <= 0:
            raise ValueError('need positive cutoff')
        points = []
        for g,previous in zip(run['rows'],old['rows'],strict=True):
            pair = previous['cosmos']['scores'] if arm=='original' else g['cosmos'][arm]
            f = R.S.events(pair,g['cosmos']['scene']['position'],cuts[arm],cfg['localization'])
            x,y = [r['refit']['score']/cuts[arm] for r in pair]
            points.append((x,y,f['near'],f['located'],f['false'],f['quiet']))
        data[arm] = np.array(points)
    top = max(1.35, max(x[:,:2].max() for x in data.values())+.085)
    ink, grey, teal, rust = '#103451','#64788D','#006D61','#AF482D'
    with plt.rc_context({'font.size':10,'axes.spines.right':False,'axes.spines.top':False,
                         'axes.edgecolor':'#BDC9D1','text.color':ink,'axes.labelcolor':ink,
                         'xtick.color':grey,'ytick.color':grey}):
        fig,axes = plt.subplots(1,3,figsize=(13,6.45))
        fig.subplots_adjust(left=.075,right=.975,top=.736,bottom=.243,wspace=.22)
        fig.text(.04,.915,'Does adding a small halo move the score past the cutoff?',size=18,weight='bold')
        fig.text(.04,.851,f"Same {cfg['groups']} COSMOS galaxy shapes in every panel   /   Simulated lenses, halos and noise   /   Each point is one image pair",size=11,color=grey)
        for ax,arm,title in zip(axes,R.ARMS,['Original fit','Longer fit with shared start','Smaller halo template'],strict=True):
            pts = data[arm]
            ax.set_aspect('equal')
            ax.set(xlim=(-.05,top), ylim=(-.05,top))
            ax.add_patch(Rectangle((0,1),1,top-1,color='#DFF2EB',zorder=-2))
            ax.plot([0,top],[0,top],color='#CCD5DE',lw=1.2,zorder=-1)
            ax.axvline(1,color=rust,lw=1.1,ls='--')
            ax.axhline(1,color=rust,lw=1.1,ls='--')
            for near,color,marker in [(0,grey,'o'),(1,teal,'D')]:
                q = pts[pts[:,2]==near]
                ax.scatter(q[:,0],q[:,1],s=42,marker=marker,c=color,edgecolors='white',lw=.6,alpha=.88,zorder=3)
            ax.set_title(title,color=ink,weight='bold',size=12,pad=13)
            ax.set_xticks(np.arange(0,top,.5))
            ax.set_yticks(np.arange(0,top,.5))
            loc,false,quiet = pts[:,3:].sum(0).astype(int)
            ax.text(.5,-.16,f'{loc} located   /   {false} false alarm{"s" if false!=1 else ""}   /   {quiet} quiet',ha='center',
                    transform=ax.transAxes,weight='bold',fontsize=10)
        axes[0].set_ylabel('With halo   /   cutoff')
        legend = [Line2D([],[],color=teal,marker='D',ls='',label=f"Within {cfg['localization']} arcsec and positive gain"),
                  Line2D([],[],color=grey,marker='o',ls='',label='Other pairs'),
                  Line2D([],[],color=rust,ls='--',label='Alarm cutoff')]
        fig.legend(handles=legend,ncol=3,frameon=False,loc='upper left',bbox_to_anchor=(.029,.845))
        fig.text(.515,.104,'Without halo   /   cutoff',ha='center',size=11)
        fig.text(.04,.036,'Green area marks an alarm only after adding the halo. Quiet hits also require a nearby position and completed fits on both images.',color=grey)
        with out.open('xb') as f:
            fig.savefig(f,dpi=135,format='png',facecolor='white')
        plt.close(fig)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    plot(parser.parse_args().out)
