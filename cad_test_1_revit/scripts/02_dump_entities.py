import sys, json, ezdxf
from ezdxf import recover
doc,_=recover.readfile(sys.argv[1])
msp=doc.modelspace(); out=[]
def rec(e, path):
    t=e.dxftype(); L=e.dxf.layer.split('$0$')[-1]; d={'t':t,'L':L,'p':path}
    if t=='LWPOLYLINE': d['pts']=[list(map(lambda v:round(v,1),p[:2])) for p in e.get_points('xy')]; d['c']=bool(e.closed)
    elif t=='LINE': d['pts']=[[round(e.dxf.start.x,1),round(e.dxf.start.y,1)],[round(e.dxf.end.x,1),round(e.dxf.end.y,1)]]
    elif t=='CIRCLE': d['pts']=[[round(e.dxf.center.x,1),round(e.dxf.center.y,1)]]; d['r']=e.dxf.radius
    elif t in('TEXT','MTEXT'):
        d['txt']=e.dxf.text if t=='TEXT' else e.plain_text(); d['pts']=[[round(e.dxf.insert.x,1),round(e.dxf.insert.y,1)]]; d['h']=e.dxf.get('height',0) if t=='TEXT' else e.dxf.get('char_height',0); d['rot']=e.dxf.get('rotation',0)
    elif t=='DIMENSION':
        try: d['m']=round(e.get_measurement(),1)
        except: pass
        d['txt']=e.dxf.get('text','')
        d['pts']=[[round(e.dxf.defpoint2.x,1),round(e.dxf.defpoint2.y,1)],[round(e.dxf.defpoint3.x,1),round(e.dxf.defpoint3.y,1)]]
    elif t=='ATTRIB': d['txt']=e.dxf.text; d['pts']=[[round(e.dxf.insert.x,1),round(e.dxf.insert.y,1)]]
    else: return
    out.append(d)
def walk(ents,path):
    for e in ents:
        if e.dxftype()=='INSERT':
            for a in e.attribs: rec(a,path+[e.dxf.name])
            try: walk(list(e.virtual_entities()), path+[e.dxf.name])
            except Exception as ex: print('ERR',e.dxf.name,ex,file=sys.stderr)
        else: rec(e,path)
walk(msp,[])
json.dump(out,open(sys.argv[2],'w'))
print(len(out))
