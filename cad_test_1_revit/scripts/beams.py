import sys,json,re,collections,math
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from cols import loc
from ext2 import parse
def segs(L):
    S=[]
    for e in L:
        if e['L'] in('NT-S_BEAM','NT-S_BEAM HIDEN') and e['t'] in('LWPOLYLINE','LINE'):
            P=e['pts']+([e['pts'][0]] if e.get('c') else [])
            for a,b in zip(P,P[1:]):
                if abs(a[1]-b[1])<2 and abs(a[0]-b[0])>50: S.append(('H',a[1],min(a[0],b[0]),max(a[0],b[0])))
                elif abs(a[0]-b[0])<2 and abs(a[1]-b[1])>50: S.append(('V',a[0],min(a[1],b[1]),max(a[1],b[1])))
                elif math.hypot(a[0]-b[0],a[1]-b[1])>300: S.append(('D',a,b))
    return S
def beams(sh):
    L=loc(sh); S=segs(L)
    labels=[]
    for e in L:
        if e['t']=='TEXT' and re.match(r'^\d\.\s*[XYB]',e['txt'].strip()):
            n,s=parse(e['txt']); labels.append(dict(n=n,s=s,x=e['pts'][0][0],y=e['pts'][0][1],v=abs((e.get('rot') or 0)-90)<5))
    ns={l['n']:l['s'] for l in labels if l['s']}
    out=[]
    for o in 'HV':
        ss=sorted([s for s in S if s[0]==o],key=lambda s:s[1])
        used=set()
        for i,a in enumerate(ss):
            found=[]
            for j in range(i+1,len(ss)):
                b=ss[j]; d=b[1]-a[1]
                if d<1: continue
                if d>610: break
                lo=max(a[2],b[2]); hi=min(a[3],b[3])
                if hi-lo>200: found.append((d,b,lo,hi))
            if found:
                for d,b,lo,hi in found:
                    blk=False
                    for c in ss:
                        if a[1]+0.5<c[1]<b[1]-0.5:
                            ov=min(hi,c[3])-max(lo,c[2])
                            if ov>0.5*(hi-lo): blk=True; break
                    if blk: continue
                    c=(a[1]+b[1])/2
                    out.append(dict(o=o,c=round(c,1),lo=round(lo,1),hi=round(hi,1),w=round(d)))
    # merge duplicates (same centerline overlapping)
    M=[]
    for bm in sorted(out,key=lambda b:(b['o'],b['c'],b['lo'])):
        if M and M[-1]['o']==bm['o'] and abs(M[-1]['c']-bm['c'])<5 and bm['lo']<=M[-1]['hi']+5 and abs(M[-1]['w']-bm['w'])<5:
            M[-1]['hi']=max(M[-1]['hi'],bm['hi'])
        else: M.append(dict(bm))
    # labels
    for bm in M:
        mid=(bm['lo']+bm['hi'])/2; cand=[]
        for l in labels:
            if l['v']!=(bm['o']=='V'): continue
            if bm['o']=='H': along,perp=l['x'],l['y']-bm['c']
            else: along,perp=l['y'],bm['c']-l['x']
            if bm['lo']-300<=along<=bm['hi'] and -200<perp<900: cand.append((abs(perp),l))
        if cand:
            l=min(cand,key=lambda c:c[0])[1]; bm['name']=l['n']; sz=l['s'] or ns.get(l['n'])
        else: bm['name']=None; sz=None
        if sz:
            bm['b'],bm['h']=sz
        else: bm['b'],bm['h']=bm['w'],None
    D=[s for s in S if s[0]=='D']
    return M,ns,D,L
if __name__=='__main__':
    for sh in ['B1','B2','B3','B4','B5','B6']:
        M,ns,D,_=beams(sh)
        nn=sum(1 for b in M if not b['name']); mism=[(b['name'],b['w'],b['b']) for b in M if b['name'] and abs(b['w']-b['b'])>5]
        print(sh,len(M),'beams; unlabeled',nn,'; width mismatch',len(mism),mism[:8],'; diag segs',len(D))
