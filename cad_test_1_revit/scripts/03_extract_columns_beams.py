import sys,json,math
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from beams import beams
from ext2 import run
COLS,colns=run()
BEAMS={}
for sh in ['B1','B2','B3','B4','B5','B6']:
    M,ns,D,L=beams(sh)
    M=[b for b in M if (b['c']>20000 if b['o']=='V' else b['lo']>20000)]
    # inherit labels on same line
    for b in M:
        if b['name']: continue
        same=[c for c in M if c['name'] and c['o']==b['o'] and abs(c['c']-b['c'])<5 and abs(c['w']-b['w'])<5]
        if same:
            c=min(same,key=lambda c:min(abs(c['lo']-b['hi']),abs(b['lo']-c['hi'])))
            b['name']=c['name']; b['b'],b['h']=c['b'],c['h']; b['inh']=1
    # remaining: guess depth from same width
    for b in M:
        if b['h'] is None:
            sw=[c['h'] for c in M if c['h'] and c['b']==b['w']]
            b['b']=b['w']; b['h']=max(set(sw),key=sw.count) if sw else max(400,2*b['w']); b['guess']=1
    BEAMS[sh]=M
json.dump(dict(cols=COLS,beams=BEAMS),open(sys.argv[1],'w'))
for sh,M in BEAMS.items(): print(sh,len(M),'guessed',sum(1 for b in M if b.get('guess')))
