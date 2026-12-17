import sys,json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from cols import loc
from beams import segs
m=json.load(open(sys.argv[1])); pairs=[p.split(':') for p in sys.argv[3:]]
fig,axs=plt.subplots(1,len(pairs),figsize=(13*len(pairs),20))
if len(pairs)==1: axs=[axs]
for ax,(bs,cs) in zip(axs,pairs):
    for s in segs(loc(bs)):
        if s[0]=='H': ax.plot([s[2],s[3]],[s[1],s[1]],'0.75',lw=.4)
        elif s[0]=='V': ax.plot([s[1],s[1]],[s[2],s[3]],'0.75',lw=.4)
    for b in m['beams'][bs]:
        col='orange' if b.get('guess') else ('b' if b.get('inh') else 'g')
        if b['o']=='H': ax.plot([b['lo'],b['hi']],[b['c']]*2,color=col,lw=1)
        else: ax.plot([b['c']]*2,[b['lo'],b['hi']],color=col,lw=1)
        ax.text((b['lo']+b['hi'])/2 if b['o']=='H' else b['c'], b['c'] if b['o']=='H' else (b['lo']+b['hi'])/2, f"{b['name']} {b['b']}x{b['h']}",fontsize=4,rotation=0 if b['o']=='H' else 90,color=col)
    for c in m['cols'][cs]:
        ax.add_patch(Rectangle((c['x']-c['b']/2,c['y']-c['h']/2),c['b'],c['h'],color='r',alpha=.7))
        ax.text(c['x']+300,c['y']+300,c['name'],fontsize=5,color='r')
    ax.set_aspect('equal'); ax.set_title(f'{bs} beams + {cs} cols')
plt.savefig(sys.argv[2],dpi=110,bbox_inches='tight')
