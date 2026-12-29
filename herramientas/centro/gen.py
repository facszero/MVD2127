# Datos livianos del Centro: js/centro.js (ruta, suelo, manzanas del menú) y mapa/centro2.json (carteles, cornisas, hologramas)
import numpy as np, json
from dec import raw
from ruta3 import h, Q, r, t, su, y, li, ld, cal, k, st, E, HW, G, X0, Z0
import ruta2 as R
OFF=np.array([450,-21.2,-280.]); N=len(Q); rg=np.random.default_rng(2127)
gm=lambda x,yy,z:[round(float((x-OFF[0])*E),1),round(float((yy-OFF[1])*E),1),round(float((z-OFF[2])*E),1)]
n=round(R.L*0+N*st*E/12);u=np.arange(n)*N/n;f=lambda a:np.interp(u,np.arange(N+1),np.r_[a,a[0]])
P=[gm(a,b,c) for a,b,c in zip(f(Q[:,0]),f(y),f(Q[:,1]))]
yaw=np.arctan2(t[:,0],t[:,1])
# suelo: grilla de 40 m
gx=np.arange(-700,1700,40);gz=np.arange(-800,520,40);S=[]
Gf=G.copy();nanv=np.nanmin(G)
import cv2
m=np.isnan(G);Gs=cv2.inpaint((np.clip(np.nan_to_num(G,nan=0)+25,0,50)*5).astype(np.uint8),m.astype(np.uint8),3,cv2.INPAINT_TELEA)/5-25
sue=''.join(chr(35+int(np.clip(round((Gs[min(int(z-Z0),1299),min(int(x-X0),2399)]+23)*2),0,88))) for z in gz for x in gx)
# manzanas del menú: celdas de 14 m giradas con la cuadrícula
ang=np.arctan(.0787);ca,sa=np.cos(ang),np.sin(ang);C=14;na,nb=150,92;cel=''
o=np.stack(np.meshgrid(np.arange(-6,6.1,3),np.arange(-6,6.1,3)),-1).reshape(-1,2)
for b in range(nb):
    for a in range(na):
        l=np.array([(a+.5)*C-650,(b+.5)*C-700])+o; q=np.stack([l[:,0]*ca+l[:,1]*sa,-l[:,0]*sa+l[:,1]*ca],1); hh=h(q); ok=hh>-50
        if ok.mean()<.72: cel+='#';continue
        c=q.mean(0); alto=np.median(hh[ok])-np.nan_to_num(R.g(Gs,c[None]))[0]; cel+=chr(36+int(np.clip(round(alto/1.2),2,88)))
js=f"""// Centro real: datos generados por herramientas/centro/gen.py a partir de la maqueta de Fernando Cañete.
// Alturas LiDAR 2024 y catastro: Intendencia de Montevideo e IDE Uruguay. Calles: © colaboradores de OpenStreetMap.
// Unidades de juego (metros reales x {E}). Origen: {OFF.tolist()} en la maqueta (EPSG:32721 573203,446 E 6137040,063 N).
export const RUTA = {json.dumps(P,separators=(',',':'))};
const S = {json.dumps(sue)}, M = {json.dumps(cel)};
export function suelo(x, z) {{ // altura del terreno, grilla de 40 m
  const a = Math.min({len(gx)-1.001}, Math.max(0, (x / {E} + {OFF[0]-gx[0]}) / 40)), b = Math.min({len(gz)-1.001}, Math.max(0, (z / {E} + {OFF[2]-gz[0]}) / 40)), i = a | 0, j = b | 0, u = a - i, v = b - j, g = (p, q) => S.charCodeAt(q * {len(gx)} + p) - 35;
  return ((g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v) / 2 * {E} + {round((-23-OFF[1])*E,2)};
}}
export const GIRO = {round(float(ang),5)};
export function* celdas() {{ // volúmenes para la maqueta del menú: junta celdas vecinas de altura parecida
  const N = {na}, K = {nb}, u = new Uint8Array(N * K), v = (a, b) => a < N && b < K && !u[b * N + a] ? M.charCodeAt(b * N + a) - 36 : 0;
  for (let b = 0; b < K; b++) for (let a = 0; a < N; a++) {{
    const c = v(a, b); if (c < 1) continue; let w = 1, d = 1; const ok = (x, y) => v(x, y) > 0 && Math.abs(v(x, y) - c) < 9;
    while (w < 3 && ok(a + w, b)) w++; while (d < 3 && Array.from({{ length: w }}, (_, i) => ok(a + i, b + d)).every(Boolean)) d++;
    let t = 0; for (let y = 0; y < d; y++) for (let x = 0; x < w; x++) {{ t += v(a + x, b + y); u[(b + y) * N + a + x] = 1; }}
    const p = (a + w / 2) * {C} - 650, q = (b + d / 2) * {C} - 700; yield [(p * {ca:.6f} + q * {sa:.6f} - {OFF[0]}) * {E}, (-p * {sa:.6f} + q * {ca:.6f} + {-OFF[2]}) * {E}, w * {C*E:.1f} - 1.5, t / (w * d) * 1.2 * {E}, d * {C*E:.1f} - 1.5];
  }}
}}
"""
open('/home/claude/mvd2127/js/centro.js','w').write(js)
# carteles: [tipo, x, y, z, tamaño, giro, dibujo]
car=[];nw=lambda i,s:np.arctan2(-s*r[i,0],-s*r[i,1])
def alt(i,s,d): return float(h(Q[i]+r[i]*s*d))
for i in range(0,N,3):
    for s,lib in((-1,li),(1,ld)):
        L=lib[i]
        if cal[i] and 11<L<15.5 and y[i]<su[i]+16:
            top=min(alt(i,s,L+1.5),alt(i,s,L+3)); esp=top-(y[i]+4)
            if esp<9: continue
            q=rg.random()
            if q<.34:   # vertical, en bandera sobre la fachada
                hs=min(esp-1,rg.choice([9,11,14])); w=hs/4; b=y[i]+4+rg.random()*max(0,min(10,esp-hs-1)); p=Q[i]+r[i]*s*(L-.2-w/2)
                car.append(['V',*gm(p[0],b+hs/2,p[1]),round(hs*E,1),round(float(yaw[i]+np.pi),3),int(rg.integers(8))])
            elif q<.52: # horizontal, pegado a la fachada
                w=float(rg.choice([7,9,12])); p=Q[i]+r[i]*s*(L-1.05); b=y[i]+4.5+rg.random()*max(0,esp-w/2-3)
                car.append(['H',*gm(p[0],b+w/4,p[1]),round(w*E,1),round(float(nw(i,s)),3),int(rg.integers(16))])
        elif not cal[i] and i%9==0 and rg.random()<.6:  # azoteas, de frente al que viene
            d=rg.uniform(17,34); a=alt(i,s,d); p=Q[i]+r[i]*s*d
            if su[i]+6<a<y[i]+14: w=float(rg.choice([10,13,16])); car.append(['T',*gm(p[0],a+1.6+w/4,p[1]),round(w*E,1),round(float(yaw[i]+np.pi),3),int(rg.integers(16))])
# los carteles de la capa 2127 tienen prioridad: se sacan los del juego que queden encima
from scipy.spatial import cKDTree
fv=np.concatenate([np.array(m['p']).reshape(-1,3) for m in json.load(open('futuro.json')) if not m['live'] and m['uv']]); KF=cKDTree((fv-OFF)*E)
car=[c for c in car if KF.query([c[1],c[2],c[3]])[0]>c[4]*.5+6]
# cornisas de neón sobre volúmenes cercanos
from scipy.spatial import cKDTree
KT=cKDTree(Q);cor=[]
for y0,y1,p in raw['walls']:
    p=np.array(p);c=p.mean(0);d,i=KT.query(c)
    if d>55 or d<9 or y1<su[i]+13 or len(p)>9 or rg.random()>.42: continue
    if h(c)>y1+1.5: continue
    cc=int(rg.integers(5))
    for a,b in zip(p,np.roll(p,-1,0)):
        if np.hypot(*(b-a))<3: continue
        mi=(a+b)/2; j=KT.query(mi)[1]; nn=np.array([b[1]-a[1],a[0]-b[0]]); 
        if abs((Q[j]-mi)@nn)/np.hypot(*nn)<4: continue
        cor.append([*gm(a[0],y1+.15,a[1]),*gm(b[0],y1+.15,b[1]),cc])
hol=[]
for i in range(60,N,N//11):
    s=1 if len(hol)%2 else -1; d=30 if not cal[i] else L+13; d=30; p=Q[i]+r[i]*s*d; a=max(alt(i,s,d),alt(i,s,d+8),alt(i,s,d-8),y[i]+4); hol.append([*gm(p[0],a+16,p[1]),round(float(yaw[i]+np.pi),3),len(hol)%4])
json.dump({'carteles':car,'cornisas':cor,'holos':hol},open('/home/claude/mvd2127/mapa/centro2.json','w'),separators=(',',':'))
print('puntos',len(P),'carteles',{a:sum(c[0]==a for c in car) for a in 'VHT'},'cornisas',len(cor),'holos',len(hol),'js',len(js), 'z bbox',np.min(P,0),np.max(P,0))
