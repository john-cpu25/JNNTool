import sys,json,re,collections,math
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from cols import loc
GX=[26616,34616,42616,50616,58616,66616]
GY=[13450,21450,29450,37450,45450,53450,61450,69450,78000]
SZ=re.compile(r'(\d+)\s*[xX]\s*(\d+)')
def parse(t):
    t=t.strip().replace('. ','.'); m=re.match(r'^([0-9]+\.\s*[0-9A-Z]+|[A-Z]+[0-9]+[A-Z]*)',t)
    name=m.group(1) if m else t
    s=SZ.search(t); return name,((int(s.group(1)),int(s.group(2))) if s else None)
def run():
    namesize={}; COLS={}; log=[]
    for sh in ['C1','C2','C3','C4','C5']:
        for e in loc(sh):
            if e['t']=='TEXT':
                n,s=parse(e['txt'])
                if s and re.match(r'^C\d+$',n): namesize[n]=s
    for sh in ['C1','C2','C3','C4','C5']:
        L=loc(sh)
        P=[p for e in L if e['t']=='DIMENSION' and e.get('m',0)<6000 for p in e['pts']]
        tags=[e for e in L if e['t']=='TEXT' and re.match(r'^C\d+',e['txt'].strip())]
        out=[]
        for t in tags:
            n,s=parse(t['txt']); s=s or namesize.get(n); tx,ty=t['pts'][0]
            Q=[p for p in P if math.hypot(p[0]-tx,p[1]-ty)<4500]
            xs=sorted(set(round(p[0],1) for p in Q)); ys=sorted(set(round(p[1],1) for p in Q))
            def pairs(vals,w,ref):
                c=[((a+b)/2) for a in vals for b in vals if abs(b-a-w)<3]
                return sorted(c,key=lambda v:abs(v-ref))
            best=None
            for wx,wy in {(s[0],s[1]),(s[1],s[0])}:
                px=pairs(xs,wx,tx); py=pairs(ys,wy,ty)
                if px and py:
                    d=math.hypot(px[0]-tx,py[0]-ty)
                    if best is None or d<best[0]: best=(d,px[0],py[0],wx,wy)
            if best and best[0]<3500:
                _,cx,cy,wx,wy=best
            else:
                # fallback: one axis or grid
                wx,wy=s
                px=pairs(xs,wx,tx) or pairs(xs,wy,tx); py=pairs(ys,wy,ty) or pairs(ys,wx,ty)
                gx=min(GX,key=lambda g:abs(g-tx)); gy=min(GY,key=lambda g:abs(g-ty))
                def face(vals,ref,w,g):
                    if not vals: return g
                    v=min(vals,key=lambda a:abs(a-ref))
                    return v+w/2 if ref>=v else v-w/2
                if px and abs(px[0]-tx)<3500: cx=px[0]
                else: cx=face(xs,tx,wx,gx)
                if py and abs(py[0]-ty)<3500: cy=py[0]
                else: cy=face(ys,ty,wy,gy)
                log.append((sh,n,'fallback',round(tx),round(ty),'->',round(cx),round(cy)))
            out.append(dict(name=n,x=round(cx,1),y=round(cy,1),b=wx,h=wy))
        # dedupe
        ded=[]
        for c in out:
            if not any(abs(c['x']-d['x'])<100 and abs(c['y']-d['y'])<100 for d in ded): ded.append(c)
            else: log.append((sh,c['name'],'dup',c['x'],c['y']))
        COLS[sh]=ded; print(sh,len(tags),'tags ->',len(ded),'cols')
    for l in log: print(' LOG',l)
    FIX=[((27116,57250),(26816,57250)),((30616,57050),(30616,57250)),((39516,9810),(43516,9810))]
    for sh,cs in COLS.items():
        for c in cs:
            for (a,b),(x,y) in FIX:
                if abs(c['x']-a)<60 and abs(c['y']-b)<60: c['x'],c['y']=x,y
            if c['name']=='C12' and c['x']>45000: c['x'],c['y']=49716,9810
            if c['name']=='C13' and abs(c['y']-21575)<400: c['x'],c['y']=68991,21575
    return COLS,namesize
if __name__=='__main__':
    C,ns=run(); json.dump(dict(GX=GX,GY=GY,cols=C,colsizes=ns),open(sys.argv[1],'w'))
