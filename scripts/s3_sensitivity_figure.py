"""Visualise the position-only repeat with the middle forecast galaxy as an example."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_position_repeat as P


def draw(out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    if out.exists():
        raise FileExistsError(out)
    cfg, run, grid = P.R.replay(P.PATH)
    table,_,_ = P.analysis(cfg,run,grid)
    d = P.R.outcomes(cfg,run,grid)
    rows = run['rows'][cfg['cal_groups']:]
    maps = np.array([r['fits'][0]['expected'] for r in rows])
    index = np.argsort(np.median(maps,axis=1),kind='stable')[len(rows)//2]
    ink, muted, teal, gold = '#193247','#557081','#007966','#AF4A16'
    with plt.rc_context({'font.size':10,'text.color':ink,'axes.labelcolor':ink,
                         'axes.edgecolor':'#CCD8DE','xtick.color':muted,'ytick.color':muted}):
        fig = plt.figure(figsize=(12,5.9),facecolor='white')
        fig.text(.055,.92,'Where does the halo change the search?',fontsize=19,weight='bold')
        fig.text(.055,.86,f"{len(rows)} development galaxies  /  simulated lensing of COSMOS sources  /  one fixed filter",color=muted)
        ax = fig.add_axes([.06,.225,.32,.51])
        ax.set_aspect('equal')
        ax.set_title('Predicted response by position',weight='bold',pad=12,fontsize=12)
        ax.set_facecolor('#F5F8FA')
        artist = ax.scatter(*grid.T,c=maps[index],s=65,cmap='viridis',edgecolors='white',linewidths=.3)
        ax.scatter([0],[0],marker='+',s=65,color=ink)
        ax.set_ylabel('Offset (arcsec)')
        cax = fig.add_axes([.106,.156,.227,.018])
        fig.colorbar(artist,cax=cax,orientation='horizontal')
        fig.text(.22,.050,f"Example galaxy {rows[index]['galaxy']} · median-ranked map",ha='center',fontsize=9)
        ax = fig.add_axes([.54,.23,.41,.49])
        keys = list(table)
        y = np.arange(len(keys))
        arm = cfg['position_repeat']['arm']
        stats = d['arms'][arm]
        ax.set_title('Correctly placed guesses and alarms',weight='bold',pad=20,fontsize=12)
        data = [([table[k]['injected'] for k in keys],'With halo',teal),
                ([table[k]['control'] for k in keys],'Without halo',muted),
                (stats['hits'].sum(0),'With halo + alarm',gold)]
        for offset,(values,label,color) in enumerate(data):
            bars = ax.barh(y+(offset-1)*.23,values,.20,color=color,label=label)
            ax.bar_label(bars,padding=4,fontsize=9)
        ax.set_yticks(y,['Random area','Sharp edge','More compact'])
        ax.invert_yaxis()
        ax.margins(x=.16)
        ax.set_xlabel('Number of galaxies')
        ax.spines[['right','top','left']].set_visible(False)
        ax.tick_params(axis='y',length=0,pad=10)
        ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.2),frameon=False,fontsize=9)
        fig.text(.535,.047,f"Halo-free alarms anywhere in the image   {stats['negative'].sum()}/{len(rows)}",color=muted)
        fig.savefig(out,dpi=160)
        plt.close(fig)


if __name__=='__main__':
    draw(Path(sys.argv[1]))
