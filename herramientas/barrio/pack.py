# Empaqueta el barrio generado: mapa/cv.json, mapa/cv2.json, calle/cv.json y js/cv.js; y calcula qué se oculta del Centro.
import os,sys,json,gzip,base64,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fuentes import *
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles as cdt,contains_xy,prepare
from pyproj import Transformer
OUT=os.environ.get('SALIDA','/home/claude/mvd2127');D=pickle.load(open(os.environ.get('SAL','/tmp/cv.pkl'),'rb'));E=1.3;OFF=np.array([450,-21.2,-280.])
ds=J(CV+'fuente_visor/dsF.json');r=J(CV+'reemplaza_centro.json');PER=Polygon(r['poligono_suelo']).buffer(0);prepare(PER)
zz=lambda d:((d<<1)^(d>>31)).astype(np.int64)
buf=[];meta=[]
def poner(zona,clave,lod,p,uv,c,I):
    I=np.asarray(I).ravel();u,inv=np.unique(I,return_inverse=True)
    pr=np.full(len(u),-1);orden=[];  # vértices en orden de uso: comprime mejor
    _,pri=np.unique(inv,return_index=True);od=np.argsort(pri);rk=np.empty_like(od);rk[od]=np.arange(len(od));inv=rk[inv];u=u[od]
    p=(np.asarray(p,float)[u]-OFF)*E;c=np.asarray(c)[u].astype(np.int64);o=p.min(0);A=np.maximum(p.max(0)-o,1e-3);qz=np.round((p-o)/A*65535).astype(np.int64)
    def col16(a):
        for j in range(a.shape[1]):
            v=a[:,j];d=np.diff(np.r_[0,v]);d=((d+32768)%65536)-32768;z=zz(d)&65535;yield (z&255).astype('u1');yield (z>>8).astype('u1')
    # el lector espera, por componente de todo el bloque, primero todos los bytes bajos y luego los altos
    def bloque(a):
        L=list(col16(a));buf.extend(L[0::2]);buf.extend(L[1::2])
    bloque(qz)
    if uv is not None:bloque(np.asarray(uv)[u].astype(np.int64))
    for j in range(3):buf.append((np.diff(np.r_[0,c[:,j]])&255).astype('u1'))
    z=zz(np.diff(np.r_[0,inv]));buf.extend([(z&255).astype('u1'),(z>>8&255).astype('u1'),(z>>16&255).astype('u1')])
    meta.append([int(zona),clave,int(lod),len(u),len(inv),[round(float(v),3) for v in o],[round(float(v),3) for v in A],1 if uv is not None else 0])
for z,k,l,p,uv,c,I in D['out']:poner(z,k,l,p,uv,c,I)
# suelo del barrio, en sectores
sR=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
from shapely.strtree import STRtree
tr0=STRtree([Polygon(w[2]).buffer(0) for w in ds['walls'][:2893]])
PAL={'calzada':(66,68,78),'manzanas':(84,80,88),'aceras':(122,116,120),'plazas':(120,110,106),'peatonales':(132,114,104),'muelles':(92,92,98),'cordones':(176,172,168),'costanera':(150,146,140),'marcas':(225,220,205),'gruas':(196,120,60)}
for arch in ('ciudad_vieja_terreno_calles.glb','integracion/referencias.glb'):
    for n,p,I,d,_ in glb(CV+arch):
        if 'agua' in n or 'arbolado' in n or 'referencias' in n and 'plazas' in n:continue
        k=n.split('_')[2];cc=np.tile(PAL.get(k,(130,128,128)),(len(p),1)).astype(float);rg=np.random.default_rng(5)
        cen=p[I].mean(1)
        if k in('manzanas','plazas'): # espacios abiertos del lado sur, lejos de los edificios: pasto
            p=p[I].reshape(-1,3);I=np.arange(len(p)).reshape(-1,3);cc=np.tile(PAL[k],(len(p),1)).astype(float)
            ve=np.array([a[2]>170 and not len(tr0.query(Point(a[0],a[2]),predicate='dwithin',distance=7)) for a in cen]);cc[np.repeat(ve,3)]=(66,88,56)
        s=np.floor(cen[:,0]/420).astype(int)*100+np.floor(cen[:,2]/420).astype(int)
        for q in np.unique(s):poner(3,'v'+k+str(q),0,p,None,cc.clip(0,255).astype('u1'),I[s==q])
# lector del paquete del Centro
C=json.load(open(OUT+'/mapa/centro.json'));B=np.frombuffer(gzip.decompress(base64.b64decode(C['b'])),'u1');k=0;TR=Transformer.from_crs(4326,32721,always_xy=True);o=ds['orig'];import norte;oc={q['gid'] for q in r['ocultar']}|{q[3] for q in D['nor']};HU=[]
for f in J(CE+'base_urbana/huellas.geojson')['features']:
    if f['properties']['gid'] in oc:
        for q in ([f['geometry']['coordinates']] if f['geometry']['type']=='Polygon' else f['geometry']['coordinates']):HU.append(Polygon([(e-o['este_m'],o['norte_m']-n) for e,n in (TR.transform(*a[:2]) for a in q[0])]).buffer(.3,join_style='mitre'))
UH=unary_union(HU);prepare(UH);un=lambda z:(z>>1)^-(z&1);quitar={};nq=0
for mi,(zo,cl,lo,n,m,oo,A,uv) in enumerate(C['meta']):
    def lee(c):
        global k
        a=B[k:k+n*c].astype(np.int64)|(B[k+n*c:k+2*n*c].astype(np.int64)<<8);k+=2*n*c;return (np.cumsum(un(a.reshape(c,n)),1)&65535).T
    q=lee(3);
    if uv:lee(2)
    col=(np.cumsum(B[k:k+3*n].reshape(3,n).astype(np.int64),1)&255).T;k+=3*n
    z=B[k:k+m].astype(np.int64)|(B[k+m:k+2*m].astype(np.int64)<<8)|(B[k+2*m:k+3*m].astype(np.int64)<<16);k+=3*m;I=np.cumsum(un(z)).reshape(-1,3)
    p=(np.array(oo)+q*np.array(A)/65535)/E+OFF
    if zo not in(1,2,3,4,5,7) or p[:,0].min()>62:continue
    T=p[I];cen=T.mean(1)
    if zo==3:
        ins=contains_xy(PER,T[:,:,0],T[:,:,2]);todo=ins.all(1);cerca=np.zeros(len(T),bool);bd=PER.boundary;prepare(bd)
        for t in np.where(~todo&(T[:,:,0].min(1)<-100))[0]:
            g=Polygon(T[t][:,[0,2]])
            if g.area<1e-6 or not g.intersects(PER):continue
            f=g.difference(PER)
            if f.area>g.area*.999:continue
            cerca[t]=1;N=np.cross(T[t][1]-T[t][0],T[t][2]-T[t][0]);
            if abs(N[1])<1e-9:continue
            for h in (f.geoms if hasattr(f,'geoms') else [f]):
                if h.geom_type!='Polygon' or h.area<.01:continue
                P=[];
                for s in cdt(h).geoms:
                    for x,zc in s.exterior.coords[:3]:P.append((x,T[t][0][1]-(N[0]*(x-T[t][0][0])+N[2]*(zc-T[t][0][2]))/N[1],zc))
                D.setdefault('cos',{}).setdefault(cl,[[],[]]);D['cos'][cl][0]+=P;D['cos'][cl][1]+=[col[I[t][0]]]*len(P)
        fu=todo|cerca
    elif zo==4:fu=contains_xy(PER,cen[:,0],cen[:,2])|(T[:,:,1].max(1)<-20.4) # el agua la pone el juego: un solo plano
    else:fu=contains_xy(UH,cen[:,0],cen[:,2])
    ix=np.where(fu)[0]
    if len(ix):
        R=np.split(ix,np.where(np.diff(ix)>1)[0]+1);quitar[mi]=[[int(a[0]),len(a)] for a in R];nq+=len(ix)
for cl,(P,c) in D.get('cos',{}).items():poner(3,'cos'+cl,0,np.array(P),None,np.array(c),np.arange(len(P)))
print('Centro: triangulos ocultos',nq,'costura',{k:len(v[0])//3 for k,v in D.get('cos',{}).items()})
# capa 2127
for con in(True,False):
    L=[f for f in D['fut'] if (f[1] is not None)==con];p=np.array([f[0] for f in L],float).reshape(-1,3);uv=np.round(np.array([f[1] for f in L]).reshape(-1,2)*65535).astype('u2') if con else None;c=np.repeat(np.array([f[2] for f in L]),4,0);n=len(L);poner(8 if con else 9,'vtorres',0,p,uv,c,(np.arange(n)[:,None]*4+[0,1,2,0,2,3]).ravel())
b=gzip.compress(np.concatenate(buf).tobytes(),9,mtime=0);json.dump({'v':1,'vivos':[],'meta':meta,'b':base64.b64encode(b).decode()},open(OUT+'/mapa/cv.json','w'),separators=(',',':'));print('mapa/cv.json MB',round(len(b)*4/3e6,2),'mallas',len(meta),'tri',sum(m[4] for m in meta if m[2]==0)//3)
g=lambda x,y,z:[round(float(v),1) for v in (np.array([x,y,z])-OFF)*E]
# carrera: eje y altura de la pista
S=np.array(J(CV+'integracion/perfil_circuito.json')['xyz']);S=S[:-1] if np.linalg.norm(S[0]-S[-1])<.5 else S;S[:,1]-=2.35
n=len(S);t=np.roll(S,-6,0)-np.roll(S,6,0);a=np.unwrap(np.arctan2(t[:,2],t[:,0]));kv=np.abs(np.roll(a,-10)-np.roll(a,10));kv=np.minimum(kv,abs(kv-2*np.pi));cost=np.array([np.roll(kv,-(i-20))[:110].max()+np.abs(np.diff(np.roll(S[:,1],-(i-20))[:110])).max()*.6 for i in range(n)]);i0=int(cost.argmin());S=np.roll(S,-i0,0);print('largada en',S[0].round(),'curva',cost.min().round(3))
seg=np.linalg.norm(np.diff(np.r_[S,S[:1]],axis=0),axis=1);L=seg.sum();s=np.r_[0,np.cumsum(seg)];w=np.arange(0,L,9.23);Q=np.stack([np.interp(w,s,np.r_[S[:,j],S[0,j]]) for j in range(3)],1)
RUTA=[g(*q) for q in Q]
# altura gruesa del suelo (grilla de 40 m) y volúmenes del menú
fi=ds['floor_info'];FL=D['fl'];gx=np.arange(-2320,-80,40);gz=np.arange(-920,880,40)
def suelo(x,z):
    u=np.clip((x-fi['x0'])/4,0,fi['nx']-1.001);v=np.clip((z-fi['z0'])/4,0,fi['nz']-1.001);i,j=int(u),int(v);return FL[j,i]
STR=''.join(chr(35+int(np.clip(round((suelo(x,z) if PER.contains(Point(x,z)) else -23)+23)*2,0,88))) for z in gz for x in gx).replace('\\','[')
from shapely.strtree import STRtree
W=[w for w in ds['walls'][:2893]];PW=[Polygon(w[2]).buffer(0) for w in W];tr=STRtree(PW);na,nb,CE_=150,120,14;rot=.4;ca,sa=np.cos(rot),np.sin(rot);cel=''
for b_ in range(nb):
    for a_ in range(na):
        u,v=(a_+.5)*CE_-1050,(b_+.5)*CE_-840;x,z=u*ca-v*sa-900,u*sa+v*ca+40;pt=Point(x,z);js=tr.query(pt,predicate='dwithin',distance=2)
        cel+='#' if not len(js) else chr(36+int(np.clip(round((max(W[j][1] for j in js)-suelo(x,z))/1.2),2,88)))
STR=STR.replace('"','!');cel=cel.replace('\\','[').replace('"','!')
open(OUT+'/js/cv.js','w').write(f'''// Ciudad Vieja real: datos generados por herramientas/barrio/pack.py.
// Alturas LiDAR 2024 y catastro: Intendencia de Montevideo e IDE Uruguay. Calles: © colaboradores de OpenStreetMap.
// Mismo origen que js/centro.js: los dos mapas encajan sin moverlos.
export const RUTA = {json.dumps(RUTA,separators=(',',':'))};
const S = {json.dumps(STR)}, M = {json.dumps(cel)};
export function suelo(x, z) {{ // altura del terreno, grilla de 40 m
  const a = Math.min({len(gx)-1.001}, Math.max(0, (x / {E} + {OFF[0]-gx[0]}) / 40)), b = Math.min({len(gz)-1.001}, Math.max(0, (z / {E} + {OFF[2]-gz[0]}) / 40)), i = a | 0, j = b | 0, u = a - i, v = b - j, g = (p, q) => S.charCodeAt(q * {len(gx)} + p) - 35;
  return ((g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v) / 2 * {E} + {round((-23-OFF[1])*E,2)};
}}
export const GIRO = {-rot};
export function* celdas() {{ // volúmenes para la maqueta del menú
  const N = {na}, K = {nb}, u = new Uint8Array(N * K), v = (a, b) => a < N && b < K && !u[b * N + a] ? M.charCodeAt(b * N + a) - 36 : 0;
  for (let b = 0; b < K; b++) for (let a = 0; a < N; a++) {{
    const c = v(a, b); if (c < 1) continue; let w = 1, d = 1; const ok = (x, y) => v(x, y) > 0 && Math.abs(v(x, y) - c) < 7;
    while (w < 3 && ok(a + w, b)) w++; while (d < 3 && Array.from({{ length: w }}, (_, i) => ok(a + i, b + d)).every(Boolean)) d++;
    let t = 0; for (let y = 0; y < d; y++) for (let x = 0; x < w; x++) {{ t += v(a + x, b + y); u[(b + y) * N + a + x] = 1; }}
    const p = (a + w / 2) * {CE_} - 1050, q = (b + d / 2) * {CE_} - 840; yield [(p * {ca:.6f} - q * {sa:.6f} - {900+OFF[0]}) * {E}, (p * {sa:.6f} + q * {ca:.6f} + {40-OFF[2]}) * {E}, w * {CE_*E:.1f} - 1.5, t / (w * d) * 1.2 * {E}, d * {CE_*E:.1f} - 1.5];
  }}
}}
''')
# carteles, cornisas y hologramas (unidades de juego)
rg=np.random.default_rng(7);H=[]
for i in range(40,len(S),230):
    for sg in rg.permutation([1,-1]):
        a,b=S[i],S[(i+1)%len(S)];dx,dz=b[0]-a[0],b[2]-a[2];m=np.hypot(dx,dz);x,z=a[0]-dz/m*46*sg,a[2]+dx/m*46*sg
        if not PER.contains(Point(x,z)):continue
        js=tr.query(Point(x,z),predicate='dwithin',distance=14);top=max([W[j][1] for j in js],default=suelo(x,z));H.append([*g(x,max(top+16,a[1]+20),z),round(float(np.arctan2(dx,dz)+np.pi),3),int(rg.integers(4))]);break
json.dump({'carteles':[[k,*g(x,y,z),round(s*E,1),round(ry,3),i] for k,x,y,z,s,ry,i in D['cart']],'cornisas':[[*g(*c[:3]),*g(*c[3:6]),c[6]] for c in D['corn']],'holos':H},open(OUT+'/mapa/cv2.json','w'),separators=(',',':'))
# manejo libre: suelo fino, muros, perímetro común, peatones, tránsito y nombres
wc=J(CE+'fuente_visor/dsF.json')['walls'];qui=[i for i,w in enumerate(wc) if Polygon(w[2]).buffer(0).area and Polygon(w[2]).buffer(0).intersection(UH).area/Polygon(w[2]).buffer(0).area>.6]
ob=J(CV+'base_urbana/objetos.json');tr2=LineString([(p[0],p[2]) for p in ds['traj']]);mu=[w for w in ds['walls'][:2893]]+[list(q[:3]) for q in D['nor']]+[ds['walls'][i] for i,n in ob if n in('estanque','fuente','banco','farol') and Polygon(ds['walls'][i][2]).distance(tr2)>2.3]
EJC=[LineString([norte._l(q) for q in l]) for f in J(CV+'base_urbana/ejes.geojson')['features'] for l in ([f['geometry']['coordinates']] if f['geometry']['type']=='LineString' else f['geometry']['coordinates'])]
bor=unary_union([box(-330,-331,1292,258),PER.buffer(-1.2),norte.preparar(EJC,PER)[1]]).buffer(.01);bor=bor if bor.geom_type=='Polygon' else max(bor.geoms,key=lambda q:q.area);bor=Polygon(bor.exterior).simplify(.6)
TIL={'ESCOLLERA SARANDI':'ESCOLLERA SARANDÍ','LAS BOVEDAS':'LAS BÓVEDAS','SARANDI':'SARANDÍ','RINCON':'RINCÓN','PEREZ CASTELLANO':'PÉREZ CASTELLANO','JUAN CARLOS GOMEZ':'JUAN CARLOS GÓMEZ','BARTOLOME MITRE':'BARTOLOMÉ MITRE','ITUZAINGO':'ITUZAINGÓ','COLON':'COLÓN','GUARANI':'GUARANÍ','SOLIS':'SOLÍS','FRANCISCO DE ALZAIBAR':'ALZÁIBAR','YACARE':'YACARÉ','CIRCUNVALACION DURANGO':'PLAZA ZABALA','CAMACUA':'CAMACUÁ','PARANA':'PARANÁ','PAYSANDU':'PAYSANDÚ','RBLA 25 DE AGOSTO DE 1825':'RBLA 25 DE AGOSTO','RBLA FRANKLIN D ROOSEVELT':'RBLA ROOSEVELT','ING JUAN MONTEVERDE':'JUAN MONTEVERDE'}
R1=lambda L:[[round(float(x),1),round(float(z),1)] for x,z in L]
json.dump({'fi':fi,'suelo':base64.b64encode(np.round(FL*100).astype('<i2').tobytes()).decode(),'norte':{'x0':norte.G0[0],'z0':norte.G0[1],'nx':norte.G0[2],'nz':norte.G0[3],'b':base64.b64encode(np.round(norte.FN*100).astype('<i2').tobytes()).decode()},'muros':[[round(w[0],1),round(w[1],1),[[round(x,2),round(z,2)] for x,z in w[2]]] for w in mu],'quitarMuros':qui,'quitar':quitar,'pol':R1(PER.exterior.coords[:-1]),'borde':R1(bor.exterior.coords[:-1]),'lineas':D['lin'],'rutas':D['rut'],'nombres':[[a,b,TIL.get(n,n)] for a,b,n in D['nom']],'traj':[[round(p[0],1),round(p[2],1)] for p in ds['traj']]},open(OUT+'/calle/cv.json','w'),separators=(',',':'),ensure_ascii=False)
print('muros',len(mu),'quitados',len(qui),'borde',len(bor.exterior.coords),bor.bounds,[ (f,round(os.path.getsize(OUT+'/'+f)/1e6,2)) for f in('mapa/cv.json','mapa/cv2.json','calle/cv.json','js/cv.js')],'holos',len(H),'pista',round(L*E))
