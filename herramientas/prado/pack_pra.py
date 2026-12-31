# Empaqueta el Prado: mapa/pra.json, mapa/pra2.json, mapa/pra_carteles.webp, calle/pra.json y js/pra.js
import os,sys,json,gzip,base64,pickle;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ)
from base import *
OUT=os.environ.get('SALIDA','/home/claude/mvd2127');D=pickle.load(open(AQ+'/gen.pkl','rb'));SU=pickle.load(open(AQ+'/suelo.pkl','rb'));FL=SU['FL'];gX,gZ,gNX,gNZ=SU['g'];E=1.3;OFF=np.array([450,-21.2,-280.]);TOR=pickle.load(open(AQ+'/torres.pkl','rb'));D['out']+=TOR['out'];D['fut']+=TOR['fut'];D['muros']+=TOR['muros'];
# anillos de tránsito que rozan una pared: afuera (el último, el del viaducto, queda siempre)
_t=STRtree([Polygon(m[2]).buffer(0) for m in D['muros']]);_r=[r for r in D['rut'][:-1] if not len(_t.query(LineString(r+r[:1]).buffer(1.3),predicate='intersects'))];print('anillos quitados',len(D['rut'])-1-len(_r));D['rut']=_r+D['rut'][-1:];D['pte']['ruta']=len(_r)
BUF={'':[]};META={'':[]};DOS=set();zz=lambda d:((d<<1)^(d>>31)).astype(np.int64)
def suelo(x,z):
    u=np.clip((np.asarray(x)-gX)/4,0,gNX-1.001);v=np.clip((np.asarray(z)-gZ)/4,0,gNZ-1.001);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j
    return (FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b
import re;ZT=650
def ZK(k):
    i,j=map(int,re.match(r'[a-z]+(-?\d+)_(-?\d+)',k).groups());f=lambda i,t:(i+.5*np.sign(i))*t;return '%d_%d'%(int((f(i,130)+1300)//ZT),int((f(j,170)+2300)//ZT))
def poner(zona,clave,lod,p,uv,c,I):
    # el detalle fino que tiene versión liviana va aparte, por zonas de 520 m: el juego lo baja al acercarse
    a=''
    if (zona,clave) in DOS and lod<2:a=ZK(clave)+('m' if lod else '')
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
for z,k,l,p,uv,c,I in [o for o in D['out'] if len(o[6])]:poner(15 if z==7 else z,k,l,p,uv,c,I)
for n,p,I,c in SU['mallas']:
    c=np.round(255*(np.where(c<90,c*1.35,c)/255.)**2.0).clip(0,255).astype('u1') # a luz lineal: de día el sol la lava
    zo=14 if n=='agua' else 3;cen=p[I].mean(1);s=np.floor(cen[:,0]/520).astype(int)*100+np.floor(cen[:,2]/520).astype(int)
    for q in np.unique(s):poner(zo,'v'+n+str(q),0,p,None,c,I[s==q])
CEL={}
for f in D['fut']:c=np.mean(f[0],0);CEL.setdefault((f[1] is not None,int(c[0]//400),int(c[2]//400)),[]).append(f)
for (con,cx,cz),L in sorted(CEL.items()):
    p=np.array([f[0] for f in L],float).reshape(-1,3);uv=np.round(np.array([f[1] for f in L]).reshape(-1,2)*65535).astype('u2') if con else None;c=np.repeat(np.array([f[2] for f in L]),4,0);n=len(L);poner(8 if con else 9,'v%d_%d'%(cx,cz),0,p,uv,c,(np.arange(n)[:,None]*4+[0,1,2,0,2,3]).ravel())
import glob
for f in glob.glob(OUT+'/mapa/pra_*.json'):os.remove(f)
def guardar(n,buf,**k):
    b=gzip.compress(np.concatenate(buf).tobytes(),9,mtime=0);f='/mapa/pra'+n+'.json';json.dump({'v':1,**k,'b':base64.b64encode(b).decode()},open(OUT+f,'w'),separators=(',',':'));print(f,'MB',round(os.path.getsize(OUT+f)/1e6,2),'mallas',len(k['meta']),'tri',sum(m[4] for m in k['meta'])//3)
DET=[]
for a in sorted(k for k in BUF if k):
    M=META[a];lo=np.min([m[5] for m in M],0);hi=np.max([np.array(m[5])+m[6] for m in M],0);DET.append(['_'+a,*[round(float(v)) for v in(lo[0],lo[2],hi[0],hi[2])],1 if a[-1]=='m' else 0]);guardar('_'+a,BUF[a],meta=M)
guardar('',BUF[''],vivos=[],meta=META[''],det=DET)
g=lambda x,y,z:[round(float(v),1) for v in (np.array([x,y,z])-OFF)*E]
S=np.load(AQ+'/traza.npy');seg=np.linalg.norm(np.diff(np.r_[S,S[:1]],axis=0),axis=1);L=seg.sum();s=np.r_[0,np.cumsum(seg)];w=np.arange(0,L,9.23);RUTA=[g(*[np.interp(t,s,np.r_[S[:,j],S[0,j]]) for j in range(3)]) for t in w]
gx=np.arange(-1680,2320,40);gz=np.arange(-2680,1800,40)
STR=''.join(chr(35+int(np.clip(round((float(suelo(x,z))+23)*1.9),0,88))) for z in gz for x in gx).replace('\\','[').replace('"','!')
W=D['muros'];PW=[Polygon(m[2]).buffer(0) for m in W];tr=STRtree(PW);na,nb,CE=130,118,14;rot=0.;cel='';x0,z0=-700,-1260
for b_ in range(nb):
    for a_ in range(na):
        x,z=x0+(a_+.5)*CE,z0+(b_+.5)*CE;js=tr.query(Point(x,z),predicate='dwithin',distance=2);cel+='#' if not len(js) else chr(36+int(np.clip(round((max(W[j][1] for j in js)-float(suelo(x,z)))/1.2),2,88)))
cel=cel.replace('\\','[').replace('"','!')
open(OUT+'/js/pra.js','w').write(f'''// Prado real: datos generados por herramientas/prado/pack_pra.py.
// Alturas LiDAR 2024, catastro y arbolado: Intendencia de Montevideo e IDE Uruguay. Edificios importantes, agua y viaducto: modelo de Fernando Cañete.
export const RUTA = {json.dumps(RUTA,separators=(',',':'))};
const S = {json.dumps(STR)}, M = {json.dumps(cel)};
export function suelo(x, z) {{ // altura del terreno, grilla de 40 m
  const a = Math.min({len(gx)-1.001}, Math.max(0, (x / {E} + {OFF[0]-gx[0]}) / 40)), b = Math.min({len(gz)-1.001}, Math.max(0, (z / {E} + {OFF[2]-gz[0]}) / 40)), i = a | 0, j = b | 0, u = a - i, v = b - j, g = (p, q) => S.charCodeAt(q * {len(gx)} + p) - 35;
  return ((g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v) / 1.9 * {E} + {round((-23-OFF[1])*E,2)};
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
        if not PER.contains(Point(x,z)):continue
        js=tr.query(Point(x,z),predicate='dwithin',distance=14);top=max([W[j][1] for j in js],default=float(suelo(x,z)));H.append([*g(x,max(top+16,a[1]+20),z),round(float(np.arctan2(dx,dz)+np.pi),3),int(rg.integers(4))]);break
H+=[[*g(x,y,z),1.2*k,k] for x,z,y,k in D['holos']]
json.dump({'carteles':[[k,*g(x,y,z),round(s_*E,1),round(ry,3),i] for k,x,y,z,s_,ry,i in D['cart']],'cornisas':[[*g(*k[:3]),*g(*k[3:6]),k[6]] for k in D['corn']],'holos':H,'niebla':[[*g(x,y,z),round(r*E,1)] for x,y,z,r in D['nieb']]},open(OUT+'/mapa/pra2.json','w'),separators=(',',':'))
# manejo libre: suelo fino recortado al perímetro
bx=PER.bounds;i0,i1=int((bx[0]-44-gX)//4),int((bx[2]+44-gX)//4)+1;j0,j1=int((bx[1]-44-gZ)//4),int((bx[3]+44-gZ)//4)+1;FF=FL[j0:j1,i0:i1];fi=dict(x0=gX+4*i0,z0=gZ+4*j0,paso=4,nx=i1-i0,nz=j1-j0)
TIL={'AV MILLAN':'AVENIDA MILLÁN','AV AGRACIADA':'AVENIDA AGRACIADA','AV BUSCHENTAL':'AVENIDA BUSCHENTAL','LUCAS J OBES':'LUCAS OBES','CNO CASTRO':'CAMINO CASTRO','AV MARIA EUGENIA VAZ FERREIRA':'AVENIDA MARÍA EUGENIA VAZ FERREIRA','AV DR LUIS ALBERTO DE HERRERA':'AVENIDA LUIS ALBERTO DE HERRERA','AV JOAQUIN SUAREZ':'AVENIDA JOAQUÍN SUÁREZ','AV 19 DE ABRIL':'AVENIDA 19 DE ABRIL','AV LEON RIBEIRO':'AVENIDA LEÓN RIBEIRO','RAMON CACERES':'RAMÓN CÁCERES','CNO CARLOS MARIA DE PENA':'CAMINO CARLOS MARÍA DE PENA','PANTALEON SOTELO':'PANTALEÓN SOTELO','FELIX M OLMEDO':'FÉLIX OLMEDO','DR FELIX M OLMEDO':'DR FÉLIX OLMEDO','VALENTIN GOMEZ':'VALENTÍN GÓMEZ','AV JULIO RAUL MENDILAHARSU':'AVENIDA JULIO RAÚL MENDILAHARSU','AIGUA':'AIGUÁ','VALLE EDEN':'VALLE EDÉN','MAUA':'MAUÁ','RBLA COST MA ABELLA DE RAMIREZ':'RBLA MARÍA ABELLA DE RAMÍREZ','MARCELINO DIAZ Y GARCIA':'MARCELINO DÍAZ Y GARCÍA'};TIL_=lambda n:TIL.get(n,'AVENIDA '+n[3:] if n.startswith('AV ') else 'CAMINO '+n[4:] if n.startswith('CNO ') else n)
R1=lambda L:[[round(float(x),1),round(float(z),1)] for x,z in L];bor=PER.buffer(-1.2).simplify(.5)
_J=json.dumps({'solo':1,'puente':D['pte'],'nombre':'Prado','vuelo':54,'fi':fi,'suelo':base64.b64encode(np.round(FF*100).astype('<i2').tobytes()).decode(),'muros':[[round(float(a),1),round(float(b),1),[[round(x,2),round(z,2)] for x,z in Polygon(c).simplify(.12).exterior.coords[:-1]]] for a,b,c in W],'pol':R1(PER.exterior.coords[:-1]),'borde':R1(bor.exterior.coords[:-1]),'lineas':D['lin'],'rutas':D['rut'],'nombres':[[a,b_,TIL_(n)] for a,b_,n in D['nom']],'traj':D['traj'],'salidas':D['sal']},separators=(',',':'),ensure_ascii=False)
json.dump({'z':base64.b64encode(gzip.compress(_J.encode(),9,mtime=0)).decode()},open(OUT+'/calle/pra.json','w'))
print('muros',len(W),'borde',len(bor.exterior.coords),{f:round(os.path.getsize(OUT+'/'+f)/1e6,2) for f in('mapa/pra2.json','calle/pra.json','js/pra.js')},'holos',len(H),'pista',round(L*E))

from PIL import Image;Image.open(AQ+'/carteles.png').save(OUT+'/mapa/pra_carteles.webp',quality=82,method=6);print('atlas',os.path.getsize(OUT+'/mapa/pra_carteles.webp'))
