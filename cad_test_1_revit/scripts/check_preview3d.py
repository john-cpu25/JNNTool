import json,sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
m=json.load(open(sys.argv[1])); E={l['name']:l['elev'] for l in m['levels']}
fig=plt.figure(figsize=(16,12)); ax=fig.add_subplot(111,projection='3d')
for s in m['slabs']:
    z=E[s['level']]+s['offset']
    ax.add_collection3d(Poly3DCollection([[(x,y,z) for x,y in s['loops'][0]]],alpha=.12,facecolor='c',edgecolor='0.6',lw=.3))
for b in m['beams']:
    z=E[b['level']]; ax.plot([b['x1'],b['x2']],[b['y1'],b['y2']],[z,z],color='orange' if b['guess'] else 'b',lw=.6)
for c in m['columns']:
    ax.plot([c['x']]*2,[c['y']]*2,[E[c['base']],E[c['top']]],'r',lw=1.2)
ax.set_box_aspect((40,68,22)); ax.view_init(25,-60); ax.set_title('Preview mo hinh (do: cot, xanh: dam, cam: dam doan kich thuoc, cyan: san)')
plt.savefig(sys.argv[2],dpi=110,bbox_inches='tight')
