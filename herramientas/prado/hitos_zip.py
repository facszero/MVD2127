# Convierte las piezas del visor a triángulos en metros locales del Prado, por hito, con color, textura y versión liviana.
import sys,json,base64,pickle,io,numpy as np;sys.path.insert(0,'/home/claude/w/prado')
from escena import cargar
from shapely.geometry import Point,Polygon
from perimetro import PER,DX,DZ
r=cargar();f4=lambda s:np.frombuffer(base64.b64decode(s),'<f4');u4=lambda s:np.frombuffer(base64.b64decode(s),'<u4')
rgb=lambda h:np.array([(h>>16)&255,(h>>8)&255,h&255],float)
G={}
def tri(e):
    g=r['geo'][e['geo']];P=f4(g['P']).reshape(-1,3);I=u4(g['I']) if 'I' in g else np.arange(len(P),dtype='u4');U=f4(g['U']).reshape(-1,2) if 'U' in g else None;Cv=f4(g['C']).reshape(-1,3) if 'C' in g and e['vc'] else None
    M=f4(e['M']).reshape(-1,4,4).transpose(0,2,1);IC=f4(e['IC']).reshape(-1,3) if 'IC' in e else None;co=np.tile(rgb(e['col'] if e['col'] is not None else 0x6f8f9a),(len(I),1))
    if e.get('g'):
        for q in e['g']:co[q['start']:q['start']+q['count']]=rgb(e['cols'][q['materialIndex']])
    if Cv is not None:co=co*np.clip(Cv[I],0,1)**(1/2.2)
    out=[]
    for k in range(len(M)):
        p=P[I]@M[k][:3,:3].T+M[k][:3,3]
        if np.linalg.det(M[k][:3,:3])<0:p=p.reshape(-1,3,3)[:,::-1].reshape(-1,3)
        c=co*np.clip(IC[k],0,1)**(1/2.2) if IC is not None else co
        out.append((p,c,U[I] if U is not None else np.zeros((len(I),2))))
    return [np.concatenate(v) for v in zip(*out)]
E='fuera'
for e in r['out']:
    if 'geo' not in e or e['op']<.05 or e['nt']<1:continue
    p,c,u=tri(e);p=p.reshape(-1,3,3)+[DX,0,DZ]
    if not np.isfinite(p).all():continue
    cen=p.mean((0,1))
    if e['mono']<0 and e['n']>300:continue
    if not PER.buffer(60).contains(Point(cen[0],cen[2])):continue
    G.setdefault(e['mono'],[]).append(dict(p=p,c=c.reshape(-1,3,3),u=u.reshape(-1,3,2),map=e['map'],op=e['op'],ty=e['ty'],n=e['n'],det=e['det']))
pickle.dump(dict(G=G,mon=r['mon'],tex=r['tex']),open('zip.pkl','wb'))
if __name__=='__main__':
    T={k:sum(len(q['p']) for q in v) for k,v in G.items()};print('grupos',len(G),'tri',sum(T.values()),'sueltas',len(G.get(-1,[])),T.get(-1));tx={q['map'] for v in G.values() for q in v if q['map'] is not None};print('texturas',len(tx))
    from PIL import Image,ImageDraw
    L=sorted(tx);S=Image.new('RGB',(1600,((len(L)+9)//10)*160),'#444')
    for i,t in enumerate(L):
        d=r['tex'][t]
        if not d['u']:continue
        a=Image.open(io.BytesIO(base64.b64decode(d['u'].split(',')[1]))).convert('RGB');w,h=a.size;k=min(156/w,140/h);a=a.resize((max(1,int(w*k)),max(1,int(h*k))));S.paste(a,(i%10*160,i//10*160));ImageDraw.Draw(S).text((i%10*160,i//10*160+142),f"{t} {w}x{h} {d['rep']}",fill='yellow')
    S.save('/tmp/texp.png')
    for k,v in sorted(G.items(),key=lambda q:-T[q[0]])[:75]:
        if k<0:continue
        P=np.concatenate([q['p'] for q in v]).reshape(-1,3);lo,hi=P.min(0),P.max(0);print(k,[round(t) for t in (r['mon'][k][0],r['mon'][k][1])],'tri',T[k],'dim',(hi-lo).round(1),'y0',round(lo[1],1),'rango',r['mon'][k][2])
