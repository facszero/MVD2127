# Generador de barrio: viste los volúmenes medidos con fachadas, medianeras y azoteas usando el atlas del Centro.
import sys,os,time,zlib,collections,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fuentes import *
from shapely.geometry import Polygon,Point,LineString
from shapely.geometry.polygon import orient
from shapely.strtree import STRtree
from shapely import constrained_delaunay_triangles as cdt
from pyproj import Transformer
T0=time.time();d=J(CV+'fuente_visor/dsF.json');W=d['walls'];cu=J(CV+'base_urbana/cuerpos.json');ED={e['gid']:e for e in J(CV+'base_urbana/ciudad_vieja.json')['edificios']}
det={185608775,185774556,185597089} # Catedral, Cabildo y Club Uruguay vienen modelados en la maqueta
o=d['orig'];TR=Transformer.from_crs(4326,32721,always_xy=True)
ejes=[];nom=[]
for f in J(CV+'base_urbana/ejes.geojson')['features']:
    g=f['geometry']
    for l in ([g['coordinates']] if g['type']=='LineString' else g['coordinates']):
        ejes.append(LineString([(e-o['este_m'],o['norte_m']-n) for e,n in (TR.transform(*q[:2]) for q in l)]));nom.append(str(f['properties'].get('nombre','')))
# costura norte: se suman sus calles y se rehacen sus edificios
import norte
PER=Polygon(J(CV+'reemplaza_centro.json')['poligono_suelo']).buffer(0);_L,EXT=norte.preparar(ejes,PER)
for n_,l_ in _L:ejes.append(l_);nom.append(n_)
te=STRtree(ejes);NOR=norte.edificios(EXT,PER,set(ED));PX=PER.union(EXT)
for g_,h_,q_ in NOR:
    y_=[norte.suelo_n(*k) for k in q_.exterior.coords];W.append([min(y_)-.5,float(np.median(y_))+h_,[list(k) for k in q_.exterior.coords[:-1]]]);cu.append([len(W)-1,g_,'base',q_.area]);c_=q_.representative_point()
    ED[g_]=dict(gid=g_,nombre=None,zona='B',posicion_local=[c_.x,y_[0],c_.y],altura_modelo_m=h_)
P=[orient(Polygon(w[2]).buffer(0)) if Polygon(w[2]).buffer(0).geom_type=='Polygon' else None for w in W];cuer={i:(g,t) for i,g,t,a in cu}
I=[i for i in cuer if P[i] is not None and not P[i].is_empty];tr=STRtree([P[i] for i in I])
fi=d['floor_info'];FL=np.array(d['floor']).reshape(fi['nz'],fi['nx'])/100.
PER=Polygon(J(CV+'reemplaza_centro.json')['poligono_suelo']).buffer(0)
terr=[t for t in glb(CV+'ciudad_vieja_terreno_calles.glb')]
if os.path.exists('/tmp/fl.npy'):FL=np.load('/tmp/fl.npy')
else:
    A_=[t for t in terr if not any(k in t[0] for k in('agua','cordones','marcas','muro'))];o_=np.cumsum([0]+[len(t[1]) for t in A_]);PP=np.concatenate([t[1] for t in A_]);II=np.concatenate([t[2]+k for t,k in zip(A_,o_)])
    gx,gz=np.meshgrid(fi['x0']+4*np.arange(fi['nx']),fi['z0']+4*np.arange(fi['nz']));v_=alt(PP,II,np.c_[gx.ravel(),gz.ravel()]).reshape(FL.shape);FL=np.where(np.isnan(v_),FL,v_);np.save('/tmp/fl.npy',FL)
def suelo(x,z):
    if -272<x<108 and z<-290 and not PER.contains(Point(x,z)):return norte.suelo_n(x,z)
    u=min(max((x-fi['x0'])/4,0),fi['nx']-1.001);v=min(max((z-fi['z0'])/4,0),fi['nz']-1.001);i,j=int(u),int(v);a,b=u-i,v-j
    return (FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b
circ=LineString([(p[0],p[2]) for p in J(CV+'integracion/perfil_circuito.json')['xyz']])
G=collections.defaultdict(lambda:[[],[],[]]);sec='';lod=0;FRE=[];LUZ=[];CART=[];CORN=[];stats=collections.Counter()
for _j in range(fi['nz']):
    for _i in range(fi['nx']):
        _x,_z=fi['x0']+4*_i,fi['z0']+4*_j
        if abs(_x+449.3)<12.6 and 444<_z<470 and (_z<455.2 or np.hypot(_x+449.3,_z-455.2)<14):FL[_j,_i]=max(FL[_j,_i],-12.95)
def q(a,b,c,e,t,col,u=(0,1),v=(0,1)): # abajo-izq, abajo-der, arriba-der, arriba-izq
    X=G[sec,lod];X[0].append((a,b,c,e));k,r=t%8,t//8;m=.03
    U0,U1=(k+m+u[0]*(1-2*m))/8,(k+m+u[1]*(1-2*m))/8;V0,V1=(r+1-m-v[0]*(1-2*m))/8,(r+1-m-v[1]*(1-2*m))/8
    X[1].append(((U0,V0),(U1,V0),(U1,V1),(U0,V1)));X[2].append(col if isinstance(col[0],tuple) else (col,)*4)
class Cara: # plano de una pared: s hacia la derecha vista desde afuera, y arriba, n hacia afuera
    def __init__(s,a,b):
        s.L=np.hypot(b[0]-a[0],b[1]-a[1]);s.o=b;s.r=((a[0]-b[0])/s.L,(a[1]-b[1])/s.L);s.n=(-s.r[1],s.r[0])
    def p(s,x,y,n=0):return (s.o[0]+s.r[0]*x+s.n[0]*n,y,s.o[1]+s.r[1]*x+s.n[1]*n)
    def r4(s,x0,x1,y0,y1,t,col,n=0,**k):
        if x1-x0>.02 and y1-y0>.02:q(s.p(x0,y0,n),s.p(x1,y0,n),s.p(x1,y1,n),s.p(x0,y1,n),t,col,**k)
    def caja(s,x0,x1,y0,y1,n1,col,t=2,n0=0,lados=1,abajo=1):
        s.r4(x0,x1,y0,y1,t,col,n1);q(s.p(x0,y1,n1),s.p(x1,y1,n1),s.p(x1,y1,n0),s.p(x0,y1,n0),t,col)
        if abajo:q(s.p(x0,y0,n0),s.p(x1,y0,n0),s.p(x1,y0,n1),s.p(x0,y0,n1),t,osc(col,.7))
        if lados:
            q(s.p(x0,y0,n0),s.p(x0,y0,n1),s.p(x0,y1,n1),s.p(x0,y1,n0),t,osc(col,.85));q(s.p(x1,y0,n1),s.p(x1,y0,n0),s.p(x1,y1,n0),s.p(x1,y1,n1),t,osc(col,.85))
def osc(c,k):return tuple(min(255,int(a*k)) for a in c)
def hx(s):return tuple(bytes.fromhex(s))
PAL=[hx(s) for s in 'e9dfc8 dccba6 cfb98f e3d3b8 d8c3b4 c9a792 e8e4da cfd0c6 b9c0b4 d6b98a c98f6d b4a79a dfd9c9 c7b7a0 a9b3b5 e6d6a8 d2a58c bcae8f'.split()]
PIE=[hx(s) for s in 'c9c2b2 b8b2a6 d3cbb8 a8a299'.split()];MAD=[hx(s) for s in '6b4630 4c5a45 7a5136 3f4c57 5b3a30 88806f'.split()];TOL=[hx(s) for s in 'c8d6b0 ffffff b8cce0 ffd9b0 d0d0d0'.split()]
# nombre: planta baja, piso, modulo, ventana(ancho, alto), tejas de ventana, muro, adornos
TIPO={'patricia':(4.6,4.3,3.0,1.15,2.75,(20,8),2,'reja cornisa marco pretil'),'estandar':(4.7,4.3,3.1,1.25,2.9,(8,12),2,'balcon cornisa marco pretil'),'eclectico':(5,4.4,2.9,1.2,2.8,(12,8),2,'balcon cornisa fronton balaustrada pilastra'),
'nouveau':(4.8,4.1,3.3,1.7,2.8,(22,10),2,'balcon cornisa marco pretil'),'deco':(4.3,3.4,2.7,1.5,2.0,(20,14),2,'pilastra faja pretil'),'racional':(4.0,3.0,3.4,2.5,1.5,(14,16),2,'faja pretil'),'oficina60':(4.3,3.3,2.6,2.35,2.3,(18,20),2,'parteluz pretil'),
'banco':(5.6,4.3,3.4,1.6,3.0,(12,20),1,'pilastra cornisa marco balaustrada'),'hormigon':(4.2,3.2,3.0,2.3,1.7,(14,18),41,'losa pretil'),'deposito':(5.0,4.2,4.4,2.4,2.8,(50,22),4,'cornisa pretil'),'vivienda60':(3.6,2.9,3.3,2.0,1.7,(16,52),2,'balconcorrido pretil'),
'tapiada':(4.6,4.2,3.1,1.2,2.6,(4,4),2,'cornisa marco pretil'),'colonial':(4.4,3.9,3.6,1.1,2.1,(20,52),2,'reja cornisa'),'ladrillo':(4.0,3.1,3.2,1.9,1.7,(52,14),4,'faja pretil')}
FORZAR={'Banco República':'banco','Banco Central':'hormigon','Aduana':'deco','Mercado del Puerto':'deposito','Hospital Maciel':'colonial','Bolsa de Valores':'banco','Palacio Taranco':'eclectico','Casa Rivera':'patricia','Casa de Francisco Gómez':'eclectico','San Francisco':'eclectico','Templo Inglés':'patricia','Pablo Ferrando':'nouveau','Museo Torres García':'deco','Terminal fluvial':'racional','Puerto de Montevideo':'deposito'}
def tipo(e,h,rn):
    if e.get('nombre') in FORZAR:return FORZAR[e['nombre']]
    x,_,z=e['posicion_local'];pu=z<-150 and x<-600;bank=-1000<x<-300 and -260<z<60
    if h<5.5:L=['patricia']*4+['colonial']*3+['deposito']*(6 if pu else 1)+['tapiada']
    elif h<11:L=['estandar']*5+['patricia']*3+['eclectico']*2+['colonial']+['tapiada']+['deposito']*(6 if pu else 1)+['racional']
    elif h<17:L=['estandar']*3+['eclectico']*4+['nouveau']*2+['deco']*2+['vivienda60']*2+['ladrillo']+['banco']*(3 if bank else 0)
    elif h<27:L=['eclectico']*2+['deco']*4+['racional']*2+['vivienda60']*3+['ladrillo']+['oficina60']*2+['banco']*(4 if bank else 0)+['nouveau']
    else:L=['oficina60']*4+['hormigon']*3+['vivienda60']*2+['deco']*2+['racional']*2
    return L[rn.integers(len(L))]
COM=('SARANDI','PEREZ CASTELLANO','25 DE MAYO','RINCON','BUENOS AIRES','BACACAY','CERRITO','BARTOLOME','JUAN CARLOS','ITUZAINGO','CIUDADELA','JUNCAL')
def fachada(C,y0,y1,ys,tp,c,rn,z,calle,base):
    hg,fh,bw,ww,wh,tv,tm,ad=TIPO[tp];H=y1-ys;L=C.L;pis=max(1,round((H-hg)/fh)+1) if H>hg*.7 else 1
    if pis==1:hg=H
    else:
        k=H/(hg+fh*(pis-1));hg*=k;fh*=k
    cl=tuple(min(255,int(a*1.13)) for a in c);n=max(1,round(L/bw));b=L/n;fino=z!='C';A=z=='A'
    if tm in(1,4,41,3): # aparejo: una teja por modulo y piso
        ym=y0
        for p in range(pis):
            yt=ys+hg+fh*p if p<pis-1 else y1
            if yt<=ym+.05:continue
            nf=max(1,round((yt-ym)/3));
            for f in range(nf):
                for i in range(max(1,round(L/3.2))):m=max(1,round(L/3.2));C.r4(L*i/m,L*(i+1)/m,ym+(yt-ym)*f/nf,ym+(yt-ym)*(f+1)/nf,tm,c)
            ym=yt
    else:C.r4(0,L,y0,min(y1,y0+2.2),2,(osc(c,.72),osc(c,.72),c,c));C.r4(0,L,y0+2.2,y1,2,c)
    ww=min(ww,b*.82);com=base and calle and hg>3 and rn.random()<(.62 if any(k in calle for k in COM) else .22)
    if base: # planta baja
        if fino:C.caja(0,L,y0,ys+.55,.06,osc(c,.68),lados=0,abajo=0)
        tc=TOL[rn.integers(len(TOL))];dor=rn.integers(n);m=MAD[rn.integers(len(MAD))];cerr=rn.random()
        for i in range(n):
            x=b*(i+.5);yp=suelo(*[C.p(x,0,.8)[j] for j in(0,2)])
            top=min(ys+hg-.75,yp+3.4);
            if top-yp<1.8:continue
            if i==dor and not tp=='deposito':
                hd=min(top,yp+3.0);C.r4(x-.7,x+.7,yp,hd,46,m,.05,u=(0,.5));C.caja(x-.85,x+.85,hd,hd+.18,.12,cl,lados=0)
                if fino:C.r4(x-.7,x+.7,hd-.5,hd-.05,21 if rn.random()<.5 else 20,(255,)*3,.07,v=(.5,.95))
            elif com:
                w=b*.44
                if rn.random()<.24 or tp=='tapiada':C.r4(x-w,x+w,yp+.05,top,46,(190,190,185),.05)
                else:
                    l=rn.random()<.6;C.r4(x-w,x+w,yp+.45,top,21 if l else 20,(255,)*3,.05);C.r4(x-w,x+w,yp+.05,yp+.45,2,osc(m,.8),.06)
                if fino and rn.random()<.45:q(C.p(x-w,top-.35,1.15),C.p(x+w,top-.35,1.15),C.p(x+w,top+.25,.06),C.p(x-w,top+.25,.06),28,tc);C.r4(x-w,x+w,top-.6,top-.35,28,tc,1.15)
            elif tp=='deposito':
                if i%2==0:C.r4(x-ww/2,x+ww/2,yp,min(top+.6,ys+hg-.3),46,osc(m,1.2),.05)
                else:C.r4(x-ww/2,x+ww/2,yp+1,min(top+.6,ys+hg-.3),tv[0]+int(rn.random()<.3),(255,)*3,.05)
            else:
                w=min(ww,1.3)/2;yb=yp+1.0;yt=min(top,yb+2.2);C.r4(x-w,x+w,yb,yt,4 if tp=='tapiada' else (20+int(rn.random()<.35)),(200,190,180) if tp=='tapiada' else (255,)*3,.05)
                if fino:C.caja(x-w-.12,x+w+.12,yb-.16,yb,.14,cl,lados=0)
                if A and 'reja' in ad:C.r4(x-w,x+w,yb,yt,48,(255,)*3,.13)
        if fino and pis>1 and tm==2 or 'cornisa' in ad and fino and pis>1:C.caja(0,L,ys+hg-.28,ys+hg-.06,.2,cl)
    for p in range(1 if base else 0,pis): # pisos altos
        yf=ys+hg+fh*(p-1);
        if yf+1<y0 or yf+fh*.8>y1+.1:continue
        corr='balconcorrido' in ad and n>1
        for i in range(n):
            x=b*(i+.5);alto='balcon' in ad.split();yb=yf+(.12 if alto else max(.12,(fh-wh)*.55));yt=min(yb+wh,yf+fh-.4);w=ww/2;l=rn.random()<.42
            if yb<y0 or yt<yb+.8:continue
            t=tv[int(rn.random()<.3)];C.r4(x-w,x+w,yb,yt,t if tp=='tapiada' else t+int(l),(205,190,180) if tp=='tapiada' else (255,)*3,.05);stats['ventanas']+=1
            if not fino:continue
            if 'marco' in ad or 'fronton' in ad:
                C.caja(x-w-.16,x+w+.16,yt,yt+.2,.13,cl,lados=int(A))
                if A or 'fronton' in ad:C.r4(x-w-.15,x-w,yb,yt,2,cl,.07);C.r4(x+w,x+w+.15,yb,yt,2,cl,.07)
                if 'fronton' in ad and (p==1 or A):q(C.p(x-w-.3,yt+.2,.16),C.p(x+w+.3,yt+.2,.16),C.p(x+.02,yt+.62,.16),C.p(x-.02,yt+.62,.16),2,cl)
            elif not corr and 'parteluz' not in ad:C.caja(x-w-.08,x+w+.08,yb-.13,yb,.12,cl,lados=0,abajo=0)
            if alto and (p<=2 or A):
                C.caja(x-w-.3,x+w+.3,yf-.1,yf+.08,.62,cl,lados=1);y=yf+.08
                C.r4(x-w-.28,x+w+.28,y,y+.95,7 if tp=='eclectico' and p==1 else 48,(255,)*3 if tp=='eclectico' else (235,)*3,.58)
                for sx in(-1,1):
                    xx=x+sx*(w+.28);q(C.p(xx,y,0),C.p(xx,y,.58),C.p(xx,y+.95,.58),C.p(xx,y+.95,0),48,(235,)*3,u=(0,.4))
            if A and rn.random()<.07 and tp in('vivienda60','deco','oficina60','ladrillo','racional'):C.caja(x+w-.7,x+w+.1,yb-.75,yb-.2,.4,(200,200,196),26)
        if corr and fino:C.caja(.3,L-.3,yf-.12,yf+.06,1.0,cl);C.r4(.3,L-.3,yf+.06,yf+1.0,2 if n%2 else 48,osc(c,.9) if n%2 else (235,)*3,.97)
        if fino and 'faja' in ad.split():C.caja(0,L,yf-.16,yf+.04,.1,cl,lados=0)
        if fino and 'losa' in ad:C.caja(0,L,yf-.25,yf+.1,.35,cl,41)
    if fino and pis>1:
        if 'pilastra' in ad and L>4:
            for i in range(0,n+1,1 if tp in('banco','deco') else max(1,n//2)):x=min(max(b*i,.22),L-.22);C.caja(x-.22,x+.22,max(y0,ys+hg if tp!='deco' else ys),y1-.3,.17,cl,1 if tp=='banco' else 2,abajo=0)
        if 'parteluz' in ad:
            for i in range(n+1):x=min(max(b*i,.08),L-.08);C.caja(x-.07,x+.07,max(y0,ys+hg),y1,.32,osc(cl,.9),abajo=0)
    if 'cornisa' in ad and fino:C.caja(-.05,L+.05,y1-.42,y1-.1,.34,cl);C.caja(0,L,y1-.6,y1-.42,.17,cl,lados=0)
def pretil(C,y1,c,h,bal,z):
    if bal:C.r4(0,L:=C.L,y1,y1+.95,7,(255,)*3,.0,u=(0,1)) if C.L<3 else [C.r4(C.L*i/m,C.L*(i+1)/m,y1,y1+.95,7,(255,)*3) for m in[max(1,round(C.L/2.2))] for i in range(m)];return
    C.r4(0,C.L,y1,y1+h,2,osc(c,.95));q(C.p(C.L,y1,-.2),C.p(0,y1,-.2),C.p(0,y1+h,-.2),C.p(C.L,y1+h,-.2),2,osc(c,.75));q(C.p(0,y1+h,0),C.p(C.L,y1+h,0),C.p(C.L,y1+h,-.2),C.p(0,y1+h,-.2),2,osc(c,1.1))
def cubo(x,z,a,l,w,y0,y1,t,c,tt=2,ct=None):
    k,s=np.cos(a),np.sin(a);Q=[(x+k*i*l-s*j*w,z+s*i*l+k*j*w) for i,j in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
    for i in range(4):A_,B_=Q[i],Q[(i+1)%4];C=Cara(A_,B_);C.r4(0,C.L,y0,y1,t,c)
    q(*[(Q[i][0],y1,Q[i][1]) for i in(3,2,1,0)],tt,ct or osc(c,.9))

def columna(C,x,y0,y1,r,c,n0=.05,N=6):
    a=[np.pi*k/N for k in range(N+1)];Q=[(x-r*np.cos(t),n0+r*np.sin(t)) for t in a]
    for (u,v),(w,k) in zip(Q,Q[1:]):q(C.p(u,y0,v),C.p(w,y0,k),C.p(w,y1,k),C.p(u,y1,v),2,osc(c,.92 if u<x else 1.05))
    C.caja(x-r*1.35,x+r*1.35,y1,y1+r*1.1,n0+r*1.35,c);C.caja(x-r*1.25,x+r*1.25,y0-r*.7,y0,n0+r*1.25,c)
def rev(x,z,prof,c,N=12,t=2): # sólido de revolución: [(radio, y), ...]
    for (r0,a0),(r1,a1) in zip(prof,prof[1:]):
        for k in range(N):
            f,g_=2*np.pi*k/N,2*np.pi*(k+1)/N;q((x+r0*np.cos(g_),a0,z+r0*np.sin(g_)),(x+r0*np.cos(f),a0,z+r0*np.sin(f)),(x+r1*np.cos(f),a1,z+r1*np.sin(f)),(x+r1*np.cos(g_),a1,z+r1*np.sin(g_)),t,osc(c,.86+.2*abs(np.cos((f+g_)/2))))
LEJ={'oficina60':(25,4,4),'hormigon':(55,6,7),'racional':(25,4,4),'vivienda60':(54,6,4),'deco':(49,4,8),'banco':(42,2,3),'deposito':(24,3,2),'ladrillo':(42,2,3)}
def lejana(C,y0,y1,ys,tp,c):
    t,nc,nr=LEJ.get(tp,(24,3,2));hg,fh,bw=TIPO[tp][:3];b0=max(y0,ys+min(hg*.35,(y1-ys)*.2));C.r4(0,C.L,y0,b0,2,osc(c,.6))
    m=max(1,round(C.L/(nc*bw)));k=max(1,round((y1-b0)/(nr*fh)));cc=osc(c,1.0) if TIPO[tp][6]!=4 else (190,120,90)
    for i in range(m):
        for j in range(k):C.r4(C.L*i/m,C.L*(i+1)/m,b0+(y1-b0)*j/k,b0+(y1-b0)*(j+1)/k,t,cc)
def techo(p,y1,rc):
    X=G[sec,lod]
    for s in cdt(p).geoms:
        a,b,f=orient(s).exterior.coords[:3];uv=[((1+.1+.8*((k[0]*.31)%1))/8,(5+.1+.8*((k[1]*.31)%1))/8) for k in(a,b,f)];pt=[(k[0],y1,k[1]) for k in(f,b,a)];X[0].append((*pt,pt[2]));X[1].append((*uv,uv[2]));X[2].append((rc,)*4)
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hitos.py')).read(),'hitos.py','exec'));HEC=set()
traj=LineString([(p[0],p[2]) for p in d['traj']]);PEAT=[l for l,n in zip(ejes,nom) if n in('PEREZ CASTELLANO','BACACAY')]+[traj]
NEON=('SARANDI','PEREZ CASTELLANO','25 DE MAYO','RINCON','BUENOS AIRES','BACACAY','CERRITO','JUAN CARLOS','CIUDADELA','PIEDRAS','ITUZAINGO','RECONQUISTA')
nf=0;bajo_circ=lambda pt:circ.distance(pt)<15
for i in I:
    g,t=cuer[i];e=ED[g]
    if g in det:continue
    if g in H_: # emblemático hecho a mano: una sola vez, con el cuerpo principal
        if t=='base' and g not in HEC:
            i=max((j for j in I if cuer[j]==(g,'base')),key=lambda j:P[j].area);HEC.add(g);x,_,zz=e['posicion_local'];sec='0v%d_%d'%(int(x//130),int(zz//200))
            for lod in(0,1):rn=np.random.default_rng(g%99991);H_[g](orient(P[i].simplify(.12)),i,e)
            lod=0
        continue
    y0,y1=W[i][0],W[i][1];p=P[i].simplify(.12)
    if p.geom_type!='Polygon' or p.area<1:continue
    p=orient(p);rn=np.random.default_rng(zlib.crc32(str(g).encode()));z=e['zona'];x,_,zz=e['posicion_local'];nm=e.get('nombre') or '';sec=('2' if z=='C' else '0')+'v%d_%d'%(int(x//130),int(zz//200));lod=0
    base=t=='base';ysb=min(suelo(*c) for c in p.exterior.coords[:-1]);h=y1-max(ysb,y0) if base else y1-y0;htot=e['altura_modelo_m'] or h
    tp=tipo(e,max(h,htot) if base else htot,rn);c=PAL[rn.integers(len(PAL))]
    if TIPO[tp][6]==1:c=PIE[rn.integers(len(PIE))]
    if TIPO[tp][6]==4:c=(235,225,215)
    if TIPO[tp][6]==41 or tp=='oficina60':c=PIE[rn.integers(len(PIE))]
    if tp=='colonial' or nm=='Templo Inglés':c=hx('efeadd')
    if nm in('Aduana','Banco República','Palacio Taranco','San Francisco'):c=hx('d9cfb6')
    if nm=='Mercado del Puerto':c=hx('c98f66')
    c=osc(c,rn.uniform(.86,1.03));stats[tp]+=base;hito=nm and nm!='Puerto de Montevideo'
    if hito:z='A'
    bajo=y0-.4 if base else y0;lejos=p.distance(circ)>13;ph=.75 if y1-ysb>5 else .5;co=list(p.exterior.coords);frentes=[]
    for a,b in zip(co,co[1:]):
        if np.hypot(a[0]-b[0],a[1]-b[1])<.25:continue
        C=Cara(a,b);m=C.p(C.L/2,0,.45);pm=Point(m[0],m[2]);v=max([W[I[j]][1] for j in tr.query(pm,predicate='within') if I[j]!=i],default=-99)
        if v>=y1-.15:continue
        L=C.L;libre=v<-90;calle=None
        if libre and L>1.6:
            ray=LineString([(m[0],m[2]),(m[0]+C.n[0]*4,m[2]+C.n[1]*4)])
            if not any(I[j]!=i for j in tr.query(ray,predicate='intersects')):
                js=te.query(pm,predicate='dwithin',distance=17)
                if len(js):calle=nom[min(js,key=lambda j:ejes[j].distance(pm))]
                elif hito or len(te.query(pm,predicate='dwithin',distance=45)) and not any(I[j]!=i for j in tr.query(LineString([(m[0],m[2]),(m[0]+C.n[0]*14,m[2]+C.n[1]*14)]),predicate='intersects')):calle='-'
        if hito and not base and v<y0+1 and L>1.6:calle='-'
        ys=suelo(m[0],m[2]) if base else y0;yb=max(bajo,v)
        if calle and y1-ys>2.4:
            nf+=1;lod=0;fachada(C,bajo,y1,ys,tp,c,rn,z,calle,base)
            if lejos and z!='C':pretil(C,y1,c,ph,'balaustrada' in TIPO[tp][7],z)
            lod=1;lejana(C,bajo,y1,ys,tp,c);lod=0
            if base:frentes.append((L,C,ys,calle))
            q_=C.p(L/2,0,1);pt=Point(q_[0],q_[2])
            if base and calle!='-' and z!='C' and not bajo_circ(pt):
                if L>5 and all(np.hypot(pt.x-u[0],pt.y-u[1])>17 for u in LUZ[-60:]): # farol de pared
                    LUZ.append((pt.x,pt.y));yy=ys+4.3;C.caja(L/2-.04,L/2+.04,yy+.3,yy+.38,.95,hx('2b2f36'));s_=.17
                    for sx in(-1,1):C.r4(L/2-s_,L/2+s_,yy-.25,yy+.3,29,(255,240,205),.85+sx*s_)
                    A1=[C.p(L/2+sx*s_,0,.85-s_) for sx in(-1,1)];A2=[C.p(L/2+sx*s_,0,.85+s_) for sx in(-1,1)]
                    for k in(0,1):q((A1[k][0],yy-.25,A1[k][2]),(A2[k][0],yy-.25,A2[k][2]),(A2[k][0],yy+.3,A2[k][2]),(A1[k][0],yy+.3,A1[k][2]),29,(255,240,205))
                    C.caja(L/2-.24,L/2+.24,yy+.3,yy+.36,1.09,hx('2b2f36'),n0=.6)
                if any(k in calle for k in NEON) and y1-ys>7 and L>4 and rn.random()<(.5 if 'SARANDI' in calle else .3) and all(np.hypot(pt.x-u[1],pt.y-u[3])>15 for u in CART): # cartel en bandera
                    al=min(6.5,(y1-ys)*.5);k=C.p(L*.12 if rn.random()<.5 else L*.88,0,.35+al*.16);CART.append(('V',k[0],ys+3.6+al/2,k[2],al,float(np.arctan2(C.r[0],C.r[1])),int(rn.integers(8))))
            if base and calle and z!='C' and L>5 and 13<circ.distance(pt)<85 and rn.random()<.4:
                a_,b_=C.p(0,y1+.1,.25),C.p(L,y1+.1,.25);CORN.append((*a_,*b_,int(rn.integers(5))))
        else:
            mc=osc(c if rn.random()<.4 else hx('b9ada0'),rn.uniform(.75,.95));tt=0 if z!='C' else 2
            for lod in(0,1):C.r4(0,L,yb,y1,tt,(osc(mc,.72),osc(mc,.72),mc,mc))
            lod=0
            if z!='C' and L>5 and y1-yb>3.2:
                ven=.75 if libre else .28;f0=max(yb,ys if base else y0)
                for f in range(int((y1-f0)//3.6)+ (y1-f0>2.8 and (y1-f0)%3.6>2.8)):
                    for k in range(int(L//4)):
                        if rn.random()<ven*.6:xx=4*k+2+rn.uniform(-.5,.5);s=.55 if libre else .35;yy=f0+f*3.6+1.1;C.r4(xx-s,xx+s,yy,yy+s*2.4,52+int(rn.random()<.35),(255,)*3,.04);stats['ventanas']+=1
            if lejos and z=='A' and base and L>2:pretil(C,y1,mc,.5,False,z)
    rc=[hx('9a8f86'),hx('8d8a85'),hx('a5654c'),hx('b0aaa0'),hx('7f7b78')][rn.integers(5)]
    for lod in(0,1):techo(p,y1,rc)
    lod=0;cx,cz=p.centroid.x,p.centroid.y;frentes.sort(key=lambda f:-f[0])
    # rasgos propios de los emblemáticos (interpretación: las medidas salen del LiDAR, el detalle no)
    for lod in(0,1):
        if nm=='Banco República' and base:
            for L,C,ys,_ in frentes[:4]:
                n=max(2,round(L/5.2))
                if L>20:
                    for k in range(n):columna(C,L*(k+.5)/n,ys+6.4,y1-3.4,.82,osc(c,1.12),.1,6 if not lod else 3)
                    C.caja(0,L,y1-2.4,y1-.5,1.5,osc(c,1.05));C.caja(0,L,ys+4.6,ys+5.4,1.3,osc(c,1.05))
        if nm=='Palacio Taranco' and base and frentes:
            for L,C,ys,_ in frentes[:3]:
                n=max(2,round(L/3.6))
                if L>12:
                    for k in range(n+1):columna(C,min(max(L*k/n,.5),L-.5),ys+4.9,y1-1.6,.34,osc(c,1.15),.15,4)
        if nm=='Templo Inglés' and base and frentes:
            L,C,ys,_=min((f for f in frentes if f[0]>6),key=lambda f:f[0]);yt=y1-1.2;n=4;bl=hx('f2eee2')
            C.caja(L*.08,L*.92,ys-.3,ys+.9,3.6,bl);C.caja(L*.08,L*.92,yt-.9,yt,3.6,bl)
            for k in range(n):
                xx=L*(.14+.72*k/(n-1));pp=C.p(xx,0,3.0);rev(pp[0],pp[2],[(.62,ys+.9),(.5,ys+1.4),(.44,yt-1.4),(.66,yt-.9)],bl,8)
            q(C.p(L*.06,yt,3.7),C.p(L*.94,yt,3.7),C.p(L*.505,yt+L*.17,3.7),C.p(L*.495,yt+L*.17,3.7),2,bl)
            for a,b in((.06,.5),(.94,.5)):q(C.p(L*a,yt,3.7),C.p(L*a,yt,-6),C.p(L*b,yt+L*.17,-6),C.p(L*b,yt+L*.17,3.7),41,hx('8d6a58'))
        if nm=='Mercado del Puerto' and base:
            ab=p.minimum_rotated_rectangle.exterior.coords;u=np.array(ab[1])-ab[0];w=np.array(ab[2])-ab[1]
            if np.hypot(*u)<np.hypot(*w):u,w=w,u
            Lu,Lw=np.hypot(*u),np.hypot(*w);u/=Lu;w/=Lw;R=lambda a,b,y:(cx+u[0]*a+w[0]*b,y,cz+u[1]*a+w[1]*b)
            for k in(-1,0,1): # tres naves de hierro y vidrio
                o_=k*Lw*.27;h2=Lw*.115;l2=Lu*.4
                for sg in(1,-1):q(R(-l2*sg,o_+h2*sg,y1+.6),R(l2*sg,o_+h2*sg,y1+.6),R(l2*sg,o_,y1+3.2+(k==0)*1.6),R(-l2*sg,o_,y1+3.2+(k==0)*1.6),58,(225,238,250))
                for sg in(1,-1):q(R(l2*sg,-h2*sg+o_,y1),R(l2*sg,h2*sg+o_,y1),R(l2*sg,o_+.02,y1+3.2+(k==0)*1.6),R(l2*sg,o_-.02,y1+3.2+(k==0)*1.6),51,(255,)*3)
            a=np.arctan2(u[1],u[0]);cubo(cx,cz,a,5.4,5.4,y1+2,y1+7.6,51,(255,)*3,41,hx('6d5a4c'));rev(cx,cz,[(3.6,y1+7.6),(3.0,y1+9.4),(.9,y1+11.2),(.5,y1+12.8),(0.05,y1+14)],hx('5e6b70'),8)
        if nm=='San Francisco' and t=='retiro' and y1>max(W[k_][1] for k_ in I if cuer[k_][0]==g)-.3:r_=np.sqrt(p.area)*.6;rev(cx,cz,[(r_,y1),(r_*.72,y1+2.2),(r_*.2,y1+7.5),(.05,y1+9)],hx('6b7f7a'),8)
        if nm=='Aduana' and t=='retiro':
            r_=np.sqrt(p.area)
            if r_<16:
                for L,C in [(np.hypot(a[0]-b[0],a[1]-b[1]),Cara(a,b)) for a,b in zip(co,co[1:]) if np.hypot(a[0]-b[0],a[1]-b[1])>2]:C.caja(-.2,L+.2,y1-.7,y1,.6,osc(c,1.1))
            if y1>max(W[k_][1] for k_ in I if cuer[k_][0]==g)-.3:rev(cx,cz,[(r_*.42,y1),(r_*.42,y1+3.2)],(255,240,200),8,29);rev(cx,cz,[(r_*.6,y1+3.2),(r_*.5,y1+4),(r_*.12,y1+6.4),(.06,y1+10)],osc(c,.9),8)
    lod=0
    if lejos and z!='C' and base and p.area>70 and nm!='Mercado del Puerto':
        a=np.arctan2(co[1][1]-co[0][1],co[1][0]-co[0][0]);ok=p.buffer(-2)
        if ok.is_empty:continue
        otros=[P[I[j]] for j in tr.query(p) if I[j]!=i and W[I[j]][1]>y1+.2];usados=[]
        for k in range(min(9,int(p.area//65)+1)):
            for _ in range(6):
                x0,z0,x1,z1=ok.bounds;xx,zz=rn.uniform(x0,x1),rn.uniform(z0,z1);pt=Point(xx,zz)
                if ok.contains(pt) and all(s.distance(pt)>2 for s in otros) and all(np.hypot(xx-u[0],zz-u[1])>3.6 for u in usados):break
            else:continue
            usados.append((xx,zz));u=rn.random();ny=y1
            if u<.3:
                l,w=rn.uniform(2,3.4),rn.uniform(1.5,2.2);cubo(xx,zz,a,l,w,ny,ny+.45,2,hx('c9c4b8'),58,(230,240,250));k_,s_=np.cos(a),np.sin(a);R=lambda i_,j_,y:(xx+k_*i_-s_*j_,y,zz+s_*i_+k_*j_)
                q(R(-l/2,w/2,ny+.45),R(l/2,w/2,ny+.45),R(l/2,0,ny+1.05),R(-l/2,0,ny+1.05),58,(235,245,255));q(R(l/2,-w/2,ny+.45),R(-l/2,-w/2,ny+.45),R(-l/2,0,ny+1.05),R(l/2,0,ny+1.05),58,(235,245,255))
            elif u<.62:
                r=rn.uniform(.55,.85);hh=rn.uniform(1.1,1.7);cc=[hx('8fa0a8'),hx('d8d4ca'),hx('5a6d86')][rn.integers(3)];y=ny+(.0 if rn.random()<.5 else .9)
                if y>ny:cubo(xx,zz,a,1.3,1.3,ny,y,2,hx('a39c92'))
                rev(xx,zz,[(r,y),(r,y+hh),(.01,y+hh+.2)],cc,8)
            elif u<.85:cubo(xx,zz,a,rn.uniform(2.2,3.2),rn.uniform(2,2.8),ny,ny+2.4,0,osc(c,.85),41,hx('8d8a85'))
            else:cubo(xx,zz,a,1,.7,ny,ny+.9,26,(210,210,206))
sec='0v%d_%d'%(int(-1164//130),0)
for lod in(0,1):capilla()
lod=0;escollera();print('emblemáticos',len(HEC),'de',len(H_),set(H_)-HEC)
# objetos modelados de la Plaza Matriz: se pasan al atlas del Centro
M16={0:2,1:3,2:20,3:20,4:46,5:20,13:63,14:47,15:2};bol=[Polygon(W[k][2]).centroid for k,n_ in J(CV+'base_urbana/objetos.json') if n_=='bolardo'];det_=[]
for m,q_ in zip(stream(CV),d['meta']):
    n_=q_[1]
    if q_[8]!=1 or not any(k in n_ for k in('catedral','cabildo','club_uruguay','senderos','fuente','bancos','faroles')):continue
    tt=m['p'][m['I']];uv=m['uv'][m['I']]/65535.;ti=np.floor(uv.mean(1)*4).astype(int).clip(0,3);f=np.clip((uv*4-ti[:,None]-.011)/.978,0,1);col=m['c'][m['I']].astype(float);cen=tt.mean(1);cua=np.floor(cen/2.2).astype(int);lit=((cua*[73,151,37]).sum(1)*2654435761%1000)/1000.<.42
    t0=ti[:,0]+4*ti[:,1];nt=np.array([M16.get(k,2) for k in t0]);nt=np.where((nt==20)&lit,21,nt);v=np.isin(t0,range(6,13));col[v]=[205,196,178];f[v]=.5;pu=t0==4;col[pu]*=.75
    k=np.ones(len(tt),bool)
    if 'senderos' in n_ or 'faroles' in n_:
        for b_ in bol:k&=~((np.hypot(cen[:,0]-b_.x,cen[:,2]-b_.y)<.4)&(np.array([cen[j,1]-suelo(cen[j,0],cen[j,2]) if abs(cen[j,0]-b_.x)<.5 else 0 for j in range(len(cen))])>.12))
    U=(np.stack([nt%8,nt//8],1)[:,None]+.03+f*.94)/8;det_.append((n_.split('_')[4 if 'padron' in n_ else 3],tt[k],U[k],col[k],nt[k]))
    print(n_,len(tt),'->',k.sum())
# arbolado
sec='T';narb=0;ejp=[(l,n) for l,n in zip(ejes,nom)]
for x,z,h in J(CV+'fuente_visor/arboles.json'):
    pt=Point(x,z);js=te.query(pt,predicate='dwithin',distance=2.7)
    if circ.distance(pt)<12 or not PER.contains(pt) or len(js) or traj.distance(pt)<3.2 or any(P[I[j]].distance(pt)<.8 for j in tr.query(pt.buffer(1))):continue
    if Polygon(W[2893][2]).buffer(2).contains(pt):continue
    narb+=1;sec='0v%d_%d'%(int(x//130),int(z//200));h=min(h,10.5);y=suelo(x,z);rn=np.random.default_rng(abs(int(x*7+z*131)));r=h*.32
    for lod in(0,1):
        cubo(x,z,0,.32,.32,y-.1,y+h*.5,0,hx('7d624c'))
        for k in range(6 if not lod else 2):
            a=k*np.pi/(3 if not lod else 2)+rn.random();dx,dz=np.cos(a),np.sin(a);yc=y+h*(.62 if k<3 else .7);s=r*(1 if k<3 else .78);ox,oz=(0,0) if k<3 else (dx*r*.4,dz*r*.4);gr=int(rn.uniform(200,255));cg=(gr,gr,int(gr*.9))
            q((x+ox-dx*s,yc-s*.95,z+oz-dz*s),(x+ox+dx*s,yc-s*.95,z+oz+dz*s),(x+ox+dx*s,yc+s*.95,z+oz+dz*s),(x+ox-dx*s,yc+s*.95,z+oz-dz*s),56,cg)
        if not lod:
            for yy in(.55,.68,.8):s=r*(.95 if yy<.75 else .6);yc=y+h*yy;q((x-s,yc,z-s),(x+s,yc-.3,z-s),(x+s,yc+.3,z+s),(x-s,yc,z+s),56,(235,235,215))
# Plaza Zabala: monumento ecuestre
lod=0;pz=[l for l,n in zip(ejes,nom) if 'DURANGO' in n]
if pz:
    from shapely.ops import unary_union as uu
    cc=uu(pz).centroid;x,z=cc.x,cc.y;sec='0v%d_%d'%(int(x//130),int(z//200));y=suelo(x,z);br=hx('4d5a4c')
    for lod in(0,1):
        cubo(x,z,.6,6.4,4.4,y,y+.5,63,hx('cfc6b4'),63);cubo(x,z,.6,4.6,2.8,y+.5,y+1.1,63,hx('cfc6b4'),63);cubo(x,z,.6,3.4,1.7,y+1.1,y+4.6,1,hx('c9b9a4'));cubo(x,z,.6,3.8,2.1,y+4.6,y+4.95,2,hx('d3c8b6'))
        K=lambda a,b:(x+np.cos(.6)*a-np.sin(.6)*b,z+np.sin(.6)*a+np.cos(.6)*b)
        cubo(*K(0,0),.6,2.2,.75,y+6.1,y+7.1,2,br);cubo(*K(1.25,0),.6,.6,.45,y+6.7,y+8.0,2,br);cubo(*K(1.6,0),.6,.85,.36,y+7.7,y+8.1,2,br);cubo(*K(-.05,0),.6,.5,.65,y+7.1,y+8.3,2,br);cubo(*K(-.02,0),.6,.34,.34,y+8.3,y+8.75,2,br)
        for a,b in((.85,.25),(.85,-.25),(-.85,.25),(-.85,-.25)):cubo(*K(a,b),.6,.2,.2,y+4.95,y+6.2,2,br)
    # canteros de pasto entre senderos, con cordón
    zb=uu(pz);bz=Polygon(zb.convex_hull.exterior).buffer(-11);sen=uu([LineString([(x-60*np.cos(t),z-60*np.sin(t)),(x+60*np.cos(t),z+60*np.sin(t))]).buffer(1.7) for t in(.5,.5+np.pi/2,.5+np.pi/4,.5-np.pi/4)]+[Point(x,z).buffer(8.5)])
    for ct in bz.difference(sen).geoms:
        if ct.area<12 or circ.distance(ct)<0:continue
        ct=orient(ct.simplify(.3))
        for lod in(0,1):
            X=G[sec,lod]
            for s_ in cdt(ct).geoms:
                t3=[(k[0],suelo(*k[:2])+.16,k[1]) for k in orient(s_).exterior.coords[2::-1]];X[0].append((*t3,t3[2]));X[1].append((((7.3)/8,5.3/8),((7.7)/8,5.3/8),((7.5)/8,5.7/8),((7.5)/8,5.7/8)));X[2].append(((92,118,70),)*4)
            for a,b in zip(ct.exterior.coords,ct.exterior.coords[1:]):
                if np.hypot(a[0]-b[0],a[1]-b[1])>.3:C=Cara(a,b);y_=min(suelo(*a),suelo(*b));C.caja(0,C.L,y_-.1,y_+.24,.14,hx('b9aa98'),abajo=0,lados=0)
    lod=0
    print('Zabala en',round(x),round(z))
lod=0
# torres 2127 en el recinto portuario, con el atlas de la capa 2127
FUT=[];rn=np.random.default_rng(2127);TOR=[];zp=PER.buffer(-16)
for _ in range(6000):
    x0,z0,x1,z1=zp.bounds;x,z=rn.uniform(x0,x1),rn.uniform(z0,z1);pt=Point(x,z)
    if len(TOR)>=9:break
    if not zp.contains(pt) or circ.distance(pt)<34 or not(z<-330 or x<-1420) or len(tr.query(pt,predicate='dwithin',distance=17)) or len(te.query(pt,predicate='dwithin',distance=15)) or any(np.hypot(x-a[0],z-a[1])<75 for a in TOR):continue
    TOR.append((x,z,rn.uniform(62,118),rn.uniform(9,13)))
def fq(a,b,c,e,u,col):FUT.append(((a,b,c,e),u,col))
for x,z,h,r in TOR:
    y=suelo(x,z);k=rn.integers(4);n=rn.integers(5,8);a0=rn.random();u0=.5+k*.125;yy=y-1;ti=[(1,.55),(.82,.3),(.6,.15)]
    for f,al in ti:
        y2=yy+h*al;Q=[(x+r*f*np.cos(a0+2*np.pi*j/n),z+r*f*np.sin(a0+2*np.pi*j/n)) for j in range(n)]
        for j in range(n):
            A,B=Q[(j+1)%n],Q[j];m=max(1,round((y2-yy)/16))
            for s_ in range(m):
                ya,yb=yy+(y2-yy)*s_/m,yy+(y2-yy)*(s_+1)/m;fq((A[0],ya,A[1]),(B[0],ya,B[1]),(B[0],yb,B[1]),(A[0],yb,A[1]),((u0+.004,.846),(u0+.121,.846),(u0+.121,.708),(u0+.004,.708)),(255,)*3)
            fq((A[0],y2,A[1]),(B[0],y2,B[1]),(x,y2+.5,z),(x,y2+.5,z),None,(24,34,52));cN=[(60,230,255),(255,80,160),(255,180,60)][k%3]
            fq((A[0],y2,A[1]),(B[0],y2,B[1]),(B[0],y2+.7,B[1]),(A[0],y2+.7,A[1]),None,cN)
        yy=y2
    fq((x-.3,yy,z),(x+.3,yy,z),(x+.05,yy+16,z),(x-.05,yy+16,z),None,(255,70,80));fq((x,yy,z-.3),(x,yy,z+.3),(x,yy+16,z+.05),(x,yy+16,z-.05),None,(255,70,80))
# peatones: lineas a lo largo de las veredas y peatonales
from shapely.ops import linemerge
LIN=[];muro=lambda x,z,r=.5:len(tr.query(Point(x,z),predicate='dwithin',distance=r))>0;obj=STRtree([Polygon(w[2]) for w in W[2893:len(W)-len(NOR)]])
def tramo(l,s0,s1,off,lib):
    r=[];ini=None
    for s in np.arange(s0,s1+.01,1):
        a,b=l.interpolate(max(0,s-.5)),l.interpolate(min(l.length,s+.5));dx,dz=b.x-a.x,b.y-a.y;n=np.hypot(dx,dz) or 1;p_=l.interpolate(s);x,z=p_.x-dz/n*off,p_.y+dx/n*off;ok=PX.contains(Point(x,z)) and not muro(x,z,lib) and not len(obj.query(Point(x,z),predicate='dwithin',distance=.7))
        if ok and ini is None:ini=(s,x,z)
        if (not ok or s>s1-1) and ini is not None:
            if ult[0]-ini[0]>10:r.append([round(float(v),1) for v in(ini[1],ini[2],ult[1],ult[2])])
            ini=None
        if ok:ult=(s,x,z)
    return r
for l,n in ejp:
    if l.length<28 or n.startswith('RBLA') and rn.random()<.3:continue
    zon=traj.distance(l)<260
    for sd in(1,-1):
        D=[]
        for s in np.arange(8,l.length-8,4):
            a,b=l.interpolate(s-.5),l.interpolate(s+.5);p_=l.interpolate(s);dx,dz=(b.x-a.x),(b.y-a.y);ray=LineString([(p_.x,p_.y),(p_.x-dz*sd*14,p_.y+dx*sd*14)]);v=[P[I[j]].distance(p_) for j in tr.query(ray,predicate='intersects')]
            if v:D.append(min(v))
        if len(D)<3:continue
        of=np.median(D)-1.05
        if of>1.9:LIN+=tramo(l,7,l.length-7,sd*of,.35)
for k in(-1.7,.6,2.3):
    for s in np.arange(22,traj.length-60,55):LIN+=tramo(traj,s,s+48,k,.5)
for l in PEAT[:-1]:LIN+=tramo(l,4,l.length-4,1.3,.5)
print('lineas de peatones',len(LIN))
# transito: anillos por calles que no se cruzan entre si
from shapely.ops import substring,unary_union
def calle(n):
    g=linemerge(unary_union([l for l,m in zip(ejes,nom) if m==n]));return g if g.geom_type=='LineString' else max(g.geoms,key=lambda q:q.length)
import networkx as nx
GR=nx.Graph();rk=lambda c:(round(c[0]),round(c[1]))
for l,n in zip(ejes,nom):GR.add_edge(rk(l.coords[0]),rk(l.coords[-1]),n=n,l=l,w=l.length)
def anillo(ns): # esquinas entre calles consecutivas y camino por cada calle
    en=lambda n:{v for a,b,q_ in GR.edges(data=True) if q_['n']==n for v in(a,b)}
    K=[en(a)&en(b) for a,b in zip(ns[-1:]+ns[:-1],ns)]
    if not all(K):raise ValueError('no se cortan: '+str([(a,b) for k,a,b in zip(K,ns[-1:]+ns[:-1],ns) if not k]))
    import itertools
    mejor=None
    for c in itertools.product(*K):
        if len(set(c))<len(c):continue
        t=0;cam=[]
        for n,a,b in zip(ns,c,c[1:]+c[:1]):
            H=nx.Graph([(u,v,q_) for u,v,q_ in GR.edges(data=True) if q_['n']==n])
            try:pp=nx.shortest_path(H,a,b,'w')
            except Exception:t=1e9;break
            for u,v in zip(pp,pp[1:]):
                l=H[u][v]['l'];cs=list(l.coords);cs=cs if rk(cs[0])==u else cs[::-1];cam+=cs[:-1];t+=l.length
        if t<1e8 and (mejor is None or t<mejor[0]):mejor=(t,cam)
    if not mejor:raise ValueError('sin camino')
    return mejor[1]
def suave(R,cer=True,r=6.):
    g=LineString(R+[R[0]]) if cer else LineString(R);n=int(g.length);Q=np.array([g.interpolate(k*g.length/n).coords[0] for k in range(n)]);w=int(r)
    ker=np.hanning(2*w+3)[1:-1];ker/=ker.sum();E_=np.r_[Q[-w:],Q,Q[:w]] if cer else np.r_[[Q[0]]*w,Q,[Q[-1]]*w];return np.stack([np.convolve(E_[:,k],ker,'valid') for k in(0,1)],1)
RUT=[]
for ns in (['CERRITO','JUAN CARLOS GOMEZ','25 DE MAYO','ZABALA'],['25 DE MAYO','JUNCAL','RINCON','BARTOLOME MITRE'],['PIEDRAS','COLON','RBLA 25 DE AGOSTO DE 1825','JUAN CARLOS GOMEZ'],['BUENOS AIRES','BARTOLOME MITRE','RECONQUISTA','TREINTA Y TRES'],['WASHINGTON','MACIEL','25 DE MAYO','GUARANI'],['PIEDRAS','MACIEL','CERRITO','COLON'],['BUENOS AIRES','MISIONES','RECONQUISTA','ZABALA'],['BUENOS AIRES','BARTOLOME MITRE','RECONQUISTA','JUAN CARLOS GOMEZ'],['CERRITO','BARTOLOME MITRE','PIEDRAS','JUNCAL'],['PAYSANDU','FLORIDA','CERRO LARGO','CIUDADELA'],['PIEDRAS','ZABALA','RBLA 25 DE AGOSTO DE 1825','JUAN CARLOS GOMEZ'],['RECONQUISTA','ITUZAINGO','BUENOS AIRES','TREINTA Y TRES']):
    try:
        Q=suave(anillo(ns));mal=sum(muro(x,z,1.3) for x,z in Q);cruza=[k for k,o_ in enumerate(RUT) if LineString(o_).buffer(1.2).intersects(LineString(Q))]
        print(ns,'largo',len(Q),'contra muro',mal,'cruza',cruza)
        if mal<3 and not cruza:RUT.append(Q)
    except Exception as x_:print(ns,x_)
for n in('RBLA GRAN BRETAÑA','RBLA FRANCIA'):
    l=calle(n);
    if l.length<150:continue
    a=l.simplify(.5);Q=list(a.parallel_offset(3.4,'left').coords) if False else None
    A=[np.array(a.interpolate(s).coords[0]) for s in np.arange(6,a.length-6,3)];T_=[(A[min(k+1,len(A)-1)]-A[max(k-1,0)]) for k in range(len(A))];T_=[t_/np.hypot(*t_) for t_ in T_];ida=[p_+np.array([-t_[1],t_[0]])*3.2 for p_,t_ in zip(A,T_)];vue=[p_-np.array([-t_[1],t_[0]])*3.2 for p_,t_ in zip(A,T_)][::-1];Q=suave([tuple(v) for v in ida+vue],r=4);mal=sum(muro(x,z,1.3) or not PER.contains(Point(x,z)) for x,z in Q);cr=[k for k,o_ in enumerate(RUT) if LineString(o_).buffer(1.2).intersects(LineString(Q))];print(n,len(Q),'mal',mal,cr)
    if mal<3 and not cr:RUT.append(Q)
RUT=[[[round(float(x),1),round(float(z),1)] for x,z in Q[::3]] for Q in RUT]
NOM=[]
for l,n in ejp:
    for s in np.arange(min(12,l.length/2),l.length,24):p_=l.interpolate(s);NOM.append([round(p_.x),round(p_.y),n])
for s_ in np.arange(0,1.01,.04):NOM.append([round(-1500-712*s_),round(490+268*s_),'ESCOLLERA SARANDI'])
NOM+=[[-449,455,'CUBO DEL SUR'],[-449,445,'CUBO DEL SUR'],[-606,-412,'LAS BOVEDAS'],[-596,-416,'LAS BOVEDAS']]
out=[];tri=[0,0]
for (k,ld),(p,u,c) in sorted(G.items()):
    if not p:continue
    p=np.array(p,float).reshape(-1,3);u=np.clip(np.array(u),0,1);c=np.clip(np.array(c),0,255).astype('u1').reshape(-1,3);n=len(p)//4;ix=(np.arange(n)[:,None]*4+[0,1,2,0,2,3]).reshape(-1,3);V=p[ix];ar=np.linalg.norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),axis=1);ix=ix[ar>1e-4]
    assert np.isfinite(p).all();tri[ld]+=len(ix);out.append((int(k[0]),k[1:],ld,p,np.round(u.reshape(-1,2)*65535).astype('u2'),c,ix))
for n_,tt,U,col,nt in det_:
    ix=np.arange(len(tt)*3).reshape(-1,3);tri[0]+=len(ix);out.append((5,'v'+n_,0,tt.reshape(-1,3),np.round(U.reshape(-1,2)*65535).astype('u2'),np.clip(col,0,255).astype('u1').reshape(-1,3),ix))
pickle.dump(dict(out=out,fut=FUT,cart=CART,corn=CORN,rut=RUT,lin=LIN,nom=NOM,fl=FL,nor=[(W[len(W)-len(NOR)+k][0],W[len(W)-len(NOR)+k][1],W[len(W)-len(NOR)+k][2],g_) for k,(g_,_,_) in enumerate(NOR)],tor=TOR),open(os.environ.get('SAL','/tmp/cv.pkl'),'wb'))
print('segundos',round(time.time()-T0),'fachadas',nf,'tri LOD0/1',tri,'mallas',len(out),'arboles',narb,'faroles',len(LUZ),'carteles',len(CART),'cornisas',len(CORN),'torres',len(TOR),'rutas',len(RUT),dict(stats))
