# Empaqueta Parque Rodó: mapa/rod.json, mapa/rod2.json, calle/rod.json y js/rod.js
import os,sys,json,gzip,base64,pickle;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ)
from base import *
OUT=os.environ.get('SALIDA','/home/claude/mvd2127');D=pickle.load(open(AQ+'/gen.pkl','rb'));SU=pickle.load(open(AQ+'/suelo.pkl','rb'));FL=SU['FL'];gX,gZ,gNX,gNZ=SU['g'];E=1.3;OFF=np.array([450.,-21.2,-280.]);BUF={'':[]};META={'':[]};DOS=set();zz=lambda d:((d<<1)^(d>>31)).astype(np.int64)
def suelo(x,z):
    u=np.clip((np.asarray(x)-gX)/4,0,gNX-1.001);v=np.clip((np.asarray(z)-gZ)/4,0,gNZ-1.001);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j
    return (FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b
def poner(zona,clave,lod,p,uv,c,I):
    # el detalle fino que tiene versión liviana va aparte, por zonas de 520 m: el juego lo baja al acercarse
    a=''
    if lod==0 and (zona,clave) in DOS:x,_,z=np.asarray(p,float).reshape(-1,3).mean(0);i_,j_=min(2,int((x+1040)//520)),min(5,int((z+2080)//520));a='%d_%d'%(max(i_,1) if j_>2 else i_,j_)
    buf=BUF.setdefault(a,[]);meta=META.setdefault(a,[])
    I=np.asarray(I).ravel();c=np.asarray(c).astype(np.int64);p=(np.asarray(p,float)-OFF)*E
    # vértices repetidos: se unen los que comparten posición, textura y color
    K=np.c_[np.round(p*100).astype(np.int64),(np.asarray(uv).astype(np.int64) if uv is not None else np.zeros((len(p),0),int)),c];_,pri0,inv0=np.unique(K,axis=0,return_index=True,return_inverse=True);inv0=inv0.ravel();I=pri0[inv0[I]]
    u,inv=np.unique(I,return_inverse=True);_,pri=np.unique(inv,return_index=True);od=np.argsort(pri);rk=np.empty_like(od);rk[od]=np.arange(len(od));inv=rk[inv];u=u[od]
    p=p[u];c=c[u];o=p.min(0);A=np.maximum(p.max(0)-o,1e-3);qz=np.round((p-o)/A*65535).astype(np.int64)
    def bloque(a):
        L=[]
        for j in range(a.shape[1]):
            d=np.diff(np.r_[0,a[:,j]]);d=((d+32768)%65536)-32768;z=zz(d)&65535;L+=[(z&255).astype('u1'),(z>>8).astype('u1')]
        buf.extend(L[0::2]);buf.extend(L[1::2])
    bloque(qz)
    if uv is not None:bloque(np.asarray(uv)[u].astype(np.int64))
    for j in range(3):buf.append((np.diff(np.r_[0,c[:,j]])&255).astype('u1'))
    z=zz(np.diff(np.r_[0,inv]));buf.extend([(z&255).astype('u1'),(z>>8&255).astype('u1'),(z>>16&255).astype('u1')]);meta.append([int(zona),clave,int(lod),len(u),len(inv),[round(float(v),3) for v in o],[round(float(v),3) for v in A],1 if uv is not None else 0])
DOS={(z,k) for z,k,l,*_ in D['out'] if l==1}
for z,k,l,p,uv,c,I in D['out']:poner(z,k,l,p,uv,c,I)
for n,p,I,c in SU['mallas']:
    if n=='agua':
        poner(14,'v%d'%len(META['']),0,p,None,c,I);continue
    c=np.round(255*(np.where(c<90,c*1.35,c)/255.)**2.0).clip(0,255).astype('u1') # a luz lineal: de día el sol la lava
    cen=p[I].mean(1);s=np.floor(cen[:,0]/520).astype(int)*100+np.floor(cen[:,2]/520).astype(int)
    for q in np.unique(s):poner(3,'v'+n+str(q),0,p,None,c,I[s==q])
VIV=[]
for k_,(piv,tp,vel,rum,p,uv,c,neon,ex) in enumerate(D['viv']): # piezas que giran: se guardan alrededor de su eje
    if tp=='t':VIV.append([0,0,0,tp,1,0,int(ex[0]),round(float(ex[1])*E,2)])
    else:VIV.append([*[round(float(v),2) for v in (np.array(piv)-OFF)*E],tp,round(vel,3),round(-rum,4)]+([round(float(ex[0])*E,2),round(float(ex[1]),2)] if ex else []))
    if len(p):poner(18,'V%d'%k_,0,p+OFF,uv,c,(np.arange(len(p)//4)[:,None]*4+[0,1,2,0,2,3]).ravel())
    if neon:p=np.array([f[0] for f in neon],float).reshape(-1,3);poner(19,'V%d'%k_,0,p+OFF,None,np.repeat(np.array([f[1] for f in neon]),4,0),(np.arange(len(p)//4)[:,None]*4+[0,1,2,0,2,3]).ravel())
CEL={}
for f in D['fut']:c=np.mean(f[0],0);CEL.setdefault((f[1] is not None,int(c[0]//400),int(c[2]//400)),[]).append(f)
for (con,cx,cz),L in sorted(CEL.items()):
    p=np.array([f[0] for f in L],float).reshape(-1,3);uv=np.round(np.array([f[1] for f in L]).reshape(-1,2)*65535).astype('u2') if con else None;c=np.repeat(np.array([f[2] for f in L]),4,0);n=len(L);poner(8 if con else 9,'v%d_%d'%(cx,cz),0,p,uv,c,(np.arange(n)[:,None]*4+[0,1,2,0,2,3]).ravel())
import glob
for f in glob.glob(OUT+'/mapa/rod_*.json'):os.remove(f)
def guardar(n,buf,**k):
    b=gzip.compress(np.concatenate(buf).tobytes(),9,mtime=0);f='/mapa/rod'+n+'.json';json.dump({'v':1,**k,'b':base64.b64encode(b).decode()},open(OUT+f,'w'),separators=(',',':'));print(f,'MB',round(os.path.getsize(OUT+f)/1e6,2),'mallas',len(k['meta']),'tri',sum(m[4] for m in k['meta'])//3)
DET=[]
for a in sorted(k for k in BUF if k):
    M=META[a];lo=np.min([m[5] for m in M],0);hi=np.max([np.array(m[5])+m[6] for m in M],0);DET.append(['_'+a,*[round(float(v)) for v in(lo[0],lo[2],hi[0],hi[2])]]);guardar('_'+a,BUF[a],meta=M)
guardar('',BUF[''],vivos=VIV,meta=META[''],det=DET)
g=lambda x,y,z:[round(float(v),1) for v in (np.array([x,y,z])-OFF)*E]
S=np.load(AQ+'/traza.npy');seg=np.linalg.norm(np.diff(np.r_[S,S[:1]],axis=0),axis=1);L=seg.sum();s=np.r_[0,np.cumsum(seg)];w=np.arange(0,L,9.23);RUTA=[g(*[np.interp(t,s,np.r_[S[:,j],S[0,j]]) for j in range(3)]) for t in w]
gx=np.arange(-1060,1140,40);gz=np.arange(-2040,1960,40)
STR=''.join(chr(35+int(np.clip(round((float(suelo(x,z))+23)*1.6),0,88))) for z in gz for x in gx).replace('\\','[').replace('"','!')
W=D['muros'];PW=[Polygon(m[2]).buffer(0) for m in W];tr=STRtree(PW);na,nb,CE=112,244,14;rot=0.;cel='';x0,z0=-790,-1700
for b_ in range(nb):
    for a_ in range(na):
        x,z=x0+(a_+.5)*CE,z0+(b_+.5)*CE;js=tr.query(Point(x,z),predicate='dwithin',distance=2);cel+='#' if not len(js) else chr(36+int(np.clip(round((max(W[j][1] for j in js)-float(suelo(x,z)))/1.2),2,88)))
cel=cel.replace('\\','[').replace('"','!')
open(OUT+'/js/rod.js','w').write(f'''// Parque Rodó y punta del faro reales: datos generados por herramientas/parquerodo/pack_rod.py.
// Alturas y ortofoto: IDE Uruguay. Parcelas: Dirección Nacional de Catastro. Calles, senderos y monumentos: © colaboradores de OpenStreetMap.
export const RUTA = {json.dumps(RUTA,separators=(',',':'))};
const S = {json.dumps(STR)}, M = {json.dumps(cel)};
export function suelo(x, z) {{ // altura del terreno, grilla de 40 m
  const a = Math.min({len(gx)-1.001}, Math.max(0, (x / {E} + {OFF[0]-gx[0]}) / 40)), b = Math.min({len(gz)-1.001}, Math.max(0, (z / {E} + {OFF[2]-gz[0]}) / 40)), i = a | 0, j = b | 0, u = a - i, v = b - j, g = (p, q) => S.charCodeAt(q * {len(gx)} + p) - 35;
  return ((g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v) / 1.6 * {E} + {round((-23-OFF[1])*E,2)};
}}
export const GIRO = 0;
export function* celdas() {{ // volúmenes para la maqueta del menú
  const N = {na}, K = {nb}, u = new Uint8Array(N * K), v = (a, b) => a < N && b < K && !u[b * N + a] ? M.charCodeAt(b * N + a) - 36 : 0;
  for (let b = 0; b < K; b++) for (let a = 0; a < N; a++) {{
    const c = v(a, b); if (c < 1) continue; let w = 1, d = 1; const ok = (x, y) => v(x, y) > 0 && Math.abs(v(x, y) - c) < 7;
    while (w < 3 && ok(a + w, b)) w++; while (d < 3 && Array.from({{ length: w }}, (_, i) => ok(a + i, b + d)).every(Boolean)) d++;
    let t = 0; for (let y = 0; y < d; y++) for (let x = 0; x < w; x++) {{ t += v(a + x, b + y); u[(b + y) * N + a + x] = 1; }}
    yield [((a + w / 2) * {CE} + {x0-OFF[0]}) * {E}, ((b + d / 2) * {CE} + {z0-OFF[2]}) * {E}, w * {CE*E:.1f} - 1.5, t / (w * d) * 1.2 * {E}, d * {CE*E:.1f} - 1.5];
  }}
}}
''')
rg=np.random.default_rng(7);H=[]
for i in range(60,len(S),230):
    for sg in rg.permutation([1,-1]):
        a,b=S[i],S[(i+1)%len(S)];dx,dz=b[0]-a[0],b[2]-a[2];m=np.hypot(dx,dz);x,z=a[0]-dz/m*46*sg,a[2]+dx/m*46*sg
        if not PER.contains(Point(x,z)) or z>-150 or SUDP.distance(Point(x,z))<90:continue # la costa, el golf y el faro van sin hologramas
        js=tr.query(Point(x,z),predicate='dwithin',distance=14);top=max([W[j][1] for j in js],default=float(suelo(x,z)));H.append([*g(x,max(top+16,a[1]+20),z),round(float(np.arctan2(dx,dz)+np.pi),3),int(rg.integers(4))]);break
H+=[[*g(x,y,z),1.2*k,k] for x,z,y,k in D['holos']]
json.dump({'carteles':[[k,*g(x,y,z),round(s_*E,1),round(ry,3),i] for k,x,y,z,s_,ry,i in D['cart']],'cornisas':[[*g(*k[:3]),*g(*k[3:6]),k[6]] for k in D['corn']],'holos':H,'vias':[dict(p=[[*g(*k[:3]),*[round(float(a),2) for a in k[3:]]] for k in w['p']],v=[round(float(a)*E,1) for a in w['v']],pausa=int(w['pausa']),espera=w['espera'],vaiven=w['vaiven']) for w in D['vias']]},open(OUT+'/mapa/rod2.json','w'),separators=(',',':'))
# manejo libre: suelo fino recortado al perímetro
bx=PER.bounds;i0,i1=int((bx[0]-44-gX)//4),int((bx[2]+44-gX)//4)+1;j0,j1=int((bx[1]-44-gZ)//4),int((bx[3]+44-gZ)//4)+1;FF=FL[j0:j1,i0:i1];fi=dict(x0=gX+4*i0,z0=gZ+4*j0,paso=4,nx=i1-i0,nz=j1-j0)
TIL={}
R1=lambda L:[[round(float(x),1),round(float(z),1)] for x,z in L];bor=PER.buffer(-1.2).intersection(unary_union([SU['tierra'],SUDP,PIERL.buffer(5.6,cap_style='square',join_style=2)]).buffer(-.8)).buffer(-2.).buffer(2.).simplify(.5)
bor=max(bor.geoms,key=lambda q:q.area) if hasattr(bor,'geoms') else bor;bor=Polygon(bor.exterior).simplify(.6)
json.dump({'solo':1,'puente':D['pte'],'nombre':'Parque Rodó','calado':[[*map(lambda k:round(k,1),sP(-60,-10)),*map(lambda k:round(k,1),sP(50,0)),97],[-580,-664,-360,-812,8]],'vuelo':54,'fi':fi,'suelo':base64.b64encode(np.round(FF*100).astype('<i2').tobytes()).decode(),'muros':[[round(float(a),1),round(float(b),1),[[round(x,2),round(z,2)] for x,z in Polygon(c).simplify(.12).exterior.coords[:-1]]] for a,b,c in W],'pol':R1(PER.exterior.coords[:-1]),'borde':R1(bor.exterior.coords[:-1]),'lineas':D['lin'],'rutas':D['rut'],'nombres':[[a,b_,TIL.get(n,n)] for a,b_,n in D['nom']],'traj':D['traj'],'salidas':D['sal']},open(OUT+'/calle/rod.json','w'),separators=(',',':'),ensure_ascii=False)
print('muros',len(W),'borde',len(bor.exterior.coords),{f:round(os.path.getsize(OUT+'/'+f)/1e6,2) for f in('mapa/rod2.json','calle/rod.json','js/rod.js')},'holos',len(H),'pista',round(L*E))
