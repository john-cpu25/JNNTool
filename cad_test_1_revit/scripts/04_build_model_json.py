import sys,json,math
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from cols import loc
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
m=json.load(open(sys.argv[1]))
OX,OY=26616,13450
GX=[26616,34616,42616,50616,58616,66616]; GY=[13450,21450,29450,37450,45450,53450,61450,69450,78000]
T=lambda x,y:(round(x-OX,1),round(y-OY,1))
levels=[('JNN_Mong',-1500),('JNN_Tang 1',0),('JNN_Tang 2',4450),('JNN_Tang 3',7950),('JNN_Tang 4',11450),('JNN_Tang 5',14950),('JNN_Mai',20850)]
grids=[dict(name=str(i+1),x1=T(g,0)[0],y1=-6000,x2=T(g,0)[0],y2=T(0,78000)[1]+3000) for i,g in enumerate(GX)]
grids+=[dict(name='ABCDEFGHI'[i],x1=-3000,y1=T(0,g)[1],x2=T(66616,0)[0]+3000,y2=T(0,g)[1]) for i,g in enumerate(GY)]
colrange={'C1':('JNN_Mong','JNN_Tang 1'),'C2':('JNN_Tang 1','JNN_Tang 2'),'C3':('JNN_Tang 2','JNN_Tang 3'),'C4':('JNN_Tang 3','JNN_Tang 5'),'C5':('JNN_Tang 5','JNN_Mai')}
cols=[]
for sh,cs in m['cols'].items():
    for c in cs:
        x,y=T(c['x'],c['y']); cols.append(dict(mark=c['name'],x=x,y=y,b=c['b'],h=c['h'],base=colrange[sh][0],top=colrange[sh][1]))
blev={'B1':'JNN_Tang 1','B2':'JNN_Tang 2','B3':'JNN_Tang 3','B4':'JNN_Tang 4','B5':'JNN_Tang 5','B6':'JNN_Mai'}
beams=[]
for sh,bs in m['beams'].items():
    for b in bs:
        if b['o']=='H': p1=T(b['lo'],b['c']); p2=T(b['hi'],b['c'])
        else: p1=T(b['c'],b['lo']); p2=T(b['c'],b['hi'])
        if math.dist(p1,p2)<300: continue
        if b.get('guess') and not (150<=b['b']<=500): continue
        beams.append(dict(mark=b['name'] or '',x1=p1[0],y1=p1[1],x2=p2[0],y2=p2[1],b=int(b['b']),h=int(b['h']),level=blev[sh],guess=bool(b.get('guess'))))
# openings: crossing diagonals
def crosses(sh):
    L=loc(sh); D=[]
    for e in L:
        if e['L']=='NT-S_AXIS' and len(e['pts'])==2:
            a,b=e['pts']
            if abs(a[0]-b[0])>1000 and abs(a[1]-b[1])>500 and min(a[0],b[0])>20000: D.append((a,b))
    boxes=[]
    for i,(a,b) in enumerate(D):
        for c,d in D[i+1:]:
            s1=(b[1]-a[1])*(b[0]-a[0]); s2=(d[1]-c[1])*(d[0]-c[0])
            if s1*s2>=0: continue
            bb=(min(a[0],b[0],c[0],d[0]),min(a[1],b[1],c[1],d[1]),max(a[0],b[0],c[0],d[0]),max(a[1],b[1],c[1],d[1]))
            bx1=(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])); bx2=(min(c[0],d[0]),min(c[1],d[1]),max(c[0],d[0]),max(c[1],d[1]))
            if all(abs(u-v)<400 for u,v in zip(bx1,bx2)): boxes.append(box(*bb))
    return unary_union(boxes) if boxes else None
office=box(26616,13450,66616,21450); factory=box(26616,21450,66616,78000); annex=box(43316,9610,49916,13450)
slabdef={'B1':[('San van phong T1',office.union(annex),200,0),('San xuong T1',factory,250,0)],
 'B2':[('San van phong T2',office.union(annex),120,0)],
 'B3':[('San van phong T3',office,120,0),('San xuong T3',factory,150,50)],
 'B4':[('San van phong T4',office,120,0)],
 'B5':[('San van phong T5',office,120,0),('San xuong T5',factory,150,50)],
 'B6':[('San mai',office.union(factory),150,0)]}
slabs=[]
for sh,lst in slabdef.items():
    op=crosses(sh); print(sh,'openings',op.bounds if op is not None and op.geom_type=='Polygon' else (len(op.geoms) if op is not None else 0))
    for name,poly,th,off in lst:
        g=poly.difference(op) if op is not None else poly
        g=g.buffer(0)
        for P in (g.geoms if hasattr(g,'geoms') else [g]):
            if P.area<1e6: continue
            P=P.simplify(1)
            loops=[[T(x,y) for x,y in list(P.exterior.coords)[:-1]]]+[[T(x,y) for x,y in list(r.coords)[:-1]] for r in P.interiors]
            slabs.append(dict(name=name,level=blev[sh],thickness=th,offset=off,loops=loops))
out=dict(units='mm',origin_note='Goc toa do (0,0) = giao truc 1/A. Toa do CAD local cua moi to ban ve tru (26616,13450).',
         levels=[dict(name=n,elev=e) for n,e in levels],grids=grids,columns=cols,beams=beams,slabs=slabs)
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
print(len(cols),'cols',len(beams),'beams',len(slabs),'slabs')
