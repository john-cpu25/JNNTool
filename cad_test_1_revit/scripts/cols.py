import json,re,collections,sys
E=json.load(open(__import__('os').environ.get('JNN_ENTS','ents.json')))
SH={'C%d'%(i+1):(423674+118800*i,359726) for i in range(5)}
SH.update({'B%d'%(i+1):(423674+118800*i,233726) for i in range(6)})
def loc(sh):
    x0,y0=SH[sh]; R=[]
    for e in E:
        if all(x0<=p[0]<=x0+118800 and y0<=p[1]<=y0+84000 for p in e['pts']):
            d=dict(e); d['pts']=[[p[0]-x0,p[1]-y0] for p in e['pts']]; R.append(d)
    return R
SZ=re.compile(r'(\d+)\s*[xX]\s*(\d+)')
def columns(sh):
    L=loc(sh)
    dims=[e for e in L if e['t']=='DIMENSION' and e.get('m',0)<=1200]
    # union-find of dims sharing proximity
    n=len(dims); par=list(range(n))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for i in range(n):
        for j in range(i+1,n):
            if any(abs(a[0]-b[0])<1 and abs(a[1]-b[1])<1 for a in dims[i]['pts'] for b in dims[j]['pts']): par[f(i)]=f(j)
    G=collections.defaultdict(list)
    for i in range(n): G[f(i)].append(dims[i])
    tags=[e for e in L if e['t']=='TEXT' and re.match(r'^C\d+',e['txt'].strip())]
    cl=[]
    for g in G.values():
        P=[p for d in g for p in d['pts']]
        xs=[p[0] for p in P]; ys=[p[1] for p in P]
        cnt=collections.Counter((round(p[0]),round(p[1])) for p in P)
        cl.append(dict(bb=(min(xs),min(ys),max(xs),max(ys)),pts=P,shared=[k for k,v in cnt.items() if v>=2]))
    return cl,tags,L
if __name__=='__main__':
    for sh in ['C1','C2','C3','C4','C5']:
        cl,tags,_=columns(sh)
        print(sh,'clusters',len(cl),'tags',len(tags))
        sizes=collections.Counter((round(c['bb'][2]-c['bb'][0]),round(c['bb'][3]-c['bb'][1])) for c in cl)
        print(' ',sizes)
