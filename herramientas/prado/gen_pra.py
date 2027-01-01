# Generador del Prado: viste las casas medidas, suma los edificios del modelo, puentes, rejas, faroles, arbolado, tránsito y peatones.
import sys,os,time,zlib,collections,pickle,json;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ)
from base import *;import base
from shapely.geometry.polygon import orient
from shapely import constrained_delaunay_triangles as _cdt,GeometryCollection
def cdt(p): # huellas con vértices casi alineados: se limpian y, si no hay caso, van como polígono convexo
    for g in(p,p.simplify(.02).buffer(0),p.buffer(.01).buffer(-.01),p.convex_hull):
        try:return _cdt(g)
        except Exception:pass
    return GeometryCollection()
T0=time.time();NUC=os.environ.get('NUCLEO',os.path.join(AQ,'..','barrio'));SU=pickle.load(open(AQ+'/suelo.pkl','rb'));AL=pickle.load(open(AQ+'/alturas.pkl','rb'));RE_=pickle.load(open(AQ+'/retiros.pkl','rb'));FI_=pickle.load(open(AQ+'/fondo_ide.pkl','rb'));AL+=FI_['ed'];HZ=pickle.load(open(AQ+'/hitos.pkl','rb'));FL=SU['FL'];gX,gZ,gNX,gNZ=SU['g'];TZ=np.load(AQ+'/traza.npy')
def suelo(x,z):
    u=min(max((x-gX)/4,0),gNX-1.001);v=min(max((z-gZ)/4,0),gNZ-1.001);i,j=int(u),int(v);a,b=u-i,v-j
    return float((FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b)
def tope(x,z): # altura de lo que trae el modelo, sobre el suelo
    R,x0,z0=HZ['ras'];i,j=int((x-x0)/R),int((z-z0)/R);t=HZ['TOP'];return t[j,i] if 0<=j<t.shape[0] and 0<=i<t.shape[1] else -99
_J=[Point(f['geometry']['coordinates'][0]-ESTE,NORTE-f['geometry']['coordinates'][1]) for f in capa('ssmm_v_sig_arboles') if 'acarand' in (f['properties'].get('nom_comun') or '')+(f['properties'].get('nom_cientifico') or '')];SU['jac']=STRtree(_J) if _J else None;print('jacarandás censados',len(_J))
circ=LineString([(p[0],p[2]) for p in TZ]+[(TZ[0,0],TZ[0,2])]);NC=len(TZ)
alto_pista=lambda pt:TZ[int(circ.project(pt)/circ.length*NC)%NC,1]
AUTO=('SENDA','PEATONAL','PASAJE PEATONAL','CIRCULACION INTERNA PEATONAL');sel=[(n,l,t) for (n,l),t in zip(VIAS,TIPO_V) if l.intersects(PER.buffer(60)) and t not in AUTO];nom=[n for n,l,t in sel];ejes=[l for n,l,t in sel];te=STRtree(ejes)
senS=[(n,l) for (n,l),t in zip(VIAS,TIPO_V) if l.intersects(PER) and t in AUTO]
W=[];cuer={};ED={};TS=pickle.load(open(AQ+'/torres_sitios.pkl','rb'));Q_=HZ['Q']|TS['fuera'];MT=unary_union([s['m'] for s in TS['S']]).buffer(.4);ZT=650
def zona_(a,b):f=lambda i,t:(i+.5*np.sign(i))*t;return '%d_%d'%(int((f(a,130)+1300)//ZT),int((f(b,170)+2300)//ZT)) # zona de carga de un sector
for g,p,su,smin,cu,det in AL:
    if g in Q_:continue
    y_=cu[0][1]-su;enp=SU['pas'].contains(p.representative_point())
    if enp and p.area<140:y_=min(y_,3.6)
    elif enp and p.area<320:y_=min(y_,7.)
    elif p.area<45:y_=min(y_,6.)
    elif p.area<90:y_=min(y_,9.5)
    cu=[(cu[0][0],su+y_)];rt=RE_.get(g) if not enp and p.area>=90 and det else None
    if rt: # cuerpos medidos: la base y lo que sobresale
        tp_=max(a[1] for a in rt);cu=[(cu[0][0],su+rt[0][1])]+[(a,su+b) for a,b in rt[1:]];y_=tp_
    W.append([smin-.5,cu[0][1],p]);cuer[len(W)-1]=(g,'base');c_=p.representative_point();ED[g]=dict(gid=g,nombre=None,zona='B' if det else 'C',posicion_local=[c_.x,su,c_.y],altura_modelo_m=y_ if rt else cu[0][1]-su,su=su)
    for k_,(a_,b_) in enumerate(cu[1:],1):
        ab=[c[1] for c in cu[:k_] if c[0].buffer(.3).contains(a_.representative_point()) and c[1]<b_-.5];W.append([max(ab) if ab else cu[0][1],b_,a_]);cuer[len(W)-1]=(g,'retiro')
P=[orient(Polygon(w[2].exterior)) for w in W];I=[i for i in cuer if P[i].area>1];tr=STRtree([P[i] for i in I])
exec(compile(open(os.path.join(NUC,'nucleo.py')).read(),'nucleo.py','exec'));exec(compile(open(os.path.join(NUC,'hitos.py')).read(),'hitos.py','exec'));H_.clear()
MU_=[Polygon(m[2]).buffer(0) for m in HZ['MU']];tm_=STRtree(MU_)
COM=('AGRACIADA','MILLAN','CASTRO','19 DE ABRIL');NEON=('AGRACIADA',)
VUELO=lambda C:min(circ.distance(Point(C.p(x,0,1.3)[::2])) for x in(0,C.L/2,C.L))>10.4
PAL=[hx(k) for k in 'f3f1ea ece8de e2dccf f2ecdf dcd6ca d2d0ca e8dfd0 f6f3ee e6e2d8 d9c9b2 e9d9bd cfc8bb'.split()];PCA=[hx(k) for k in 'e9dfc8 e3cfa6 d9b79a c9d3cf d8c0b4 efe9dc e4c9a0 b7c4c8 d99f82 f1ede2'.split()]
TIPO.update({'balconvid':(3.9,2.85,3.9,3.1,2.1,(18,16),2,'cajonV pretil'),'corrido':(3.9,2.9,3.6,2.8,2.1,(16,18),2,'balconcorrido pretil'),'balcon':(3.7,2.85,3.7,2.6,2.0,(16,52),2,'cajon pretil'),'balconlad':(3.7,2.85,3.6,2.3,1.9,(16,52),4,'cajon pretil'),'casa':(3.3,3.0,3.4,1.4,1.5,(52,20),2,'marco'),'casona':(3.7,3.2,3.2,1.2,1.9,(20,8),2,'balcon marco cornisa'),'quinta':(4.4,3.9,3.3,1.2,2.4,(20,8),2,'balcon marco cornisa balaustrada pretil'),'apto50':(3.7,3.0,3.1,1.7,1.6,(52,14),2,'faja pretil')})
LEJ.update({'balconvid':(25,4,4),'corrido':(54,6,4),'balcon':(54,6,4),'balconlad':(54,6,4),'casa':(24,3,2),'casona':(24,3,2),'quinta':(24,3,2),'apto50':(49,4,8)})
def tipo(h,rn,av,ar):
    if h<5.2:L=['casa']*6+['casona']*2+['ladrillo']+(['patricia']*2+['eclectico'] if av else [])
    elif h<11.5:L=['casa']*3+['casona']*4+['quinta']*(3 if ar>150 else 1)+['apto50']+(['eclectico']*4+['estandar']*2+['deco'] if av else [])
    elif h<21:L=['apto50']*4+['deco']+['ladrillo']*2+['balconlad']*2+['balcon']
    else:L=['balcon']*3+['balconlad']*3+['corrido']*2+['balconvid']*2+['apto50']
    return L[rn.integers(len(L))]
LEJANO=[];GA=collections.defaultdict(list)
def compactar(): # listas a matrices: con 13 mil edificios no entrarían en memoria
    for k,X in list(G.items()):
        if X[0]:GA[k].append((np.array(X[0],'f4').reshape(-1,3),np.array(X[1],'f4').reshape(-1,2),np.clip(np.array(X[2]),0,255).astype('u1').reshape(-1,3)));[l.clear() for l in X]
exec(compile(open(os.path.join(NUC,'casas.py')).read(),'casas.py','exec'))
nf=0;ntej=0;FREN=[];MEDI=[]
for i in I:
    g,t=cuer[i];e=ED[g];y0,y1=W[i][0],W[i][1];z=e['zona'];p=P[i].simplify(.15 if z=='B' else .6)
    if p.geom_type!='Polygon' or p.area<6 or y1-y0<.6:continue
    p=orient(p);rn=np.random.default_rng(zlib.crc32(str(g).encode()));x,_,zz=e['posicion_local'];base=t=='base';h=e['altura_modelo_m'];pm0=Point(x,zz)
    if z=='B' and circ.distance(p)<9.7 and y1>alto_pista(pm0)-3:y1=W[i][1]=min(y1,alto_pista(pm0)-3.4)
    if y1-y0<.6:continue
    js=te.query(pm0,predicate='dwithin',distance=28);av=len(js) and any('AGRACIADA' in nom[j] or 'MILLAN' in nom[j] for j in js);tp=material(tipo(h,rn,av,p.area),rn);c=color_de(tp,rn) if tp in CASAS or tp in('eclectico','patricia') or h<11.5 and rn.random()<.5 else PAL[rn.integers(10)];DES=int(rn.integers(3))
    frentes=[]
    if TIPO[tp][6]==4:c=(238,226,214)
    c=osc(c,rn.uniform(.86,1.0));stats[tp]+=base;ysb=e['su'] if z=='C' else min(suelo(*k) for k in p.exterior.coords[:-1]);bajo=y0-.4 if base else y0;co=list(p.exterior.coords)
    if z=='C': # fondo: una sola versión liviana
        d_=PER.distance(pm0);sec='2v%d_%d'%(int(x//390),int(zz//390));lod=0
        for a,b in zip(co,co[1:]):
            L=np.hypot(a[0]-b[0],a[1]-b[1])
            if L<(.6 if d_<150 else 2.5):continue
            C=Cara(a,b);m=C.p(L/2,0,.5);v=max([W[I[j]][1] for j in tr.query(Point(m[0],m[2]),predicate='within') if I[j]!=i],default=-99)
            if v>=y1-1:continue
            if d_>180:C.r4(0,L,max(bajo,v),y1,24 if h<12 else 54,osc(c,.95))
            else:lejana(C,max(bajo,v),y1,ysb,tp,c)
        techo(p,y1,hx('a5654c') if h<10 and rn.random()<.4 else hx('a09a90'));continue
    sec='0v%d_%d'%(int(x//130),int(zz//170));lejos=p.distance(circ)>11.5;nadie=True;hf=y1-ysb
    for a,b,v in tramos(co,i,y1,bajo):
        C=Cara(a,b);m=C.p(C.L/2,0,.45);pm=Point(m[0],m[2])
        if v>=y1-.15:continue
        L=C.L;libre=v<-90 or (not base and v<=y0+.3);calle=None
        if libre and L>1.6:
            ray=LineString([(m[0],m[2]),(m[0]+C.n[0]*4,m[2]+C.n[1]*4)])
            if not any(I[j]!=i and W[I[j]][1]>y0+1.5 for j in tr.query(ray,predicate='intersects')):
                js=te.query(pm,predicate='dwithin',distance=34)
                if len(js):calle=nom[min(js,key=lambda j:ejes[j].distance(pm))]
                elif hf>9 and L>3.2 or L>3 and len(te.query(pm,predicate='dwithin',distance=80)) or not len(te.query(pm,predicate='dwithin',distance=80)):calle='-'
        ys=suelo(m[0],m[2]) if base else y0;yb=max(bajo,v)
        if calle and y1-ys>2.2:
            nf+=1;lod=0;fachada(C,bajo,y1,ys,tp,c,rn,'C' if calle=='-' else z,calle,base)
            if lejos and tp not in('casa','casona','casaL','casonaL','casaP'):pretil(C,y1,c,.45 if hf<8 else .75,tp=='quinta' and lejos,z)
            lod=1;lejana(C,bajo,y1,ys,tp,c);lod=0
            if calle!='-':
                FREN.append((a,b,ys,y1,calle,i))
                if base:frentes.append((L,C,ys,y1))
            pt=Point(C.p(L/2,0,1)[::2])
            if base and calle!='-' and any(k in calle for k in NEON) and y1-ys>5 and L>4 and rn.random()<.55 and circ.distance(pt)>11.5 and all(np.hypot(pt.x-u[1],pt.y-u[3])>15 for u in CART):
                al=min(5.5,(y1-ys)*.55);k=C.p(L*.12 if rn.random()<.5 else L*.88,0,.35+al*.16);CART.append(('V',k[0],ys+3.4+al/2,k[2],al,float(np.arctan2(C.r[0],C.r[1])),int(rn.integers(8))))
        else:
            mc=osc(c if rn.random()<.6 else hx('c9c2b4'),rn.uniform(.8,.97))
            for lod in(0,1):C.r4(0,L,yb,y1,0,(osc(mc,.78),osc(mc,.78),mc,mc))
            lod=0
            if L>7.5 and y1-yb>9:MEDI.append((a,b,yb,y1,i))
            if L>5 and y1-yb>3.2:
                f0=max(yb,ys)
                for f in range(int((y1-f0)//3)):
                    for k in range(int(L//4)):
                        if rn.random()<.35:xx=4*k+2;yy=f0+f*3+1.1;C.r4(xx-.5,xx+.5,yy,yy+1.2,52+int(rn.random()<.25),(255,)*3,.04)
    if p.area>34: # volumen simple para verlo de lejos
        r_=p.minimum_rotated_rectangle;r_=orient(r_ if p.area/r_.area>.72 else p.simplify(1.6));lod=2;sv=sec;sec='0z'+zona_(int(x//130),int(zz//170));cl=list(r_.exterior.coords);LEJANO.append((r_,y1,sec))
        for a,b in zip(cl,cl[1:]):
            C=Cara(a,b)
            if C.L>1:C.r4(0,C.L,bajo,y1,2 if hf<11 else 54,osc(c,.86) if hf<11 else c)
        sec=sv;lod=0
    te_=base and not any(cuer[j]==(g,'retiro') for j in range(i+1,min(i+6,len(W))) if j in cuer) and hf<10.5 and 40<p.area<460 and len(co)<=11 and p.area/p.convex_hull.area>.8 and rn.random()<(.72 if tp in CASAS else .25)
    rc=[hx('b9b2a8'),hx('a9a6a0'),hx('a5654c'),hx('c6c1b8'),hx('99958e')][rn.integers(5)];d_=min(3.4,p.area/p.length*.95);ct=osc(hx('b5583a') if rn.random()<.75 else hx('6f6a66'),rn.uniform(.85,1.05))
    if te_ and not lejos and y1+d_*.55>alto_pista(pm0)-2.6:te_=False
    if p.area>34:
        lod=2;sv=sec;sec=LEJANO[-1][2]
        if te_ and len(LEJANO[-1][0].exterior.coords)==5:talud(LEJANO[-1][0],y1-.05,y1+d_*.6,d_,ct,2)
        else:techo(LEJANO[-1][0],y1,ct if te_ else rc)
        sec=sv
    for lod in(0,1):
        if te_:
            try:talud(p.buffer(.4,join_style=2),y1-.05,y1+d_*.6,d_,ct,5)
            except Exception:techo(p,y1,rc)
        else:techo(p,y1,rc)
    lod=0;ntej+=te_
    if base and lejos and hf<11.5 and 38<p.area<520 and tp!='apto50':casa_frente(frentes,tp,rn,c,p.area,i)
    if len(LEJANO)%700==0 and p.area>34:compactar()
    if te_ and lejos and rn.random()<.5: # chimenea
        k=p.representative_point();cubo(k.x+rn.uniform(-1,1),k.y+rn.uniform(-1,1),0,.7,.7,y1,y1+d_*.6+1.1,4,(225,205,190))
    if lejos and not te_ and p.area>80:
        a=np.arctan2(co[1][1]-co[0][1],co[1][0]-co[0][0]);ok=p.buffer(-2)
        if ok.is_empty:continue
        for k in range(min(5,int(p.area//90)+1)):
            x0,z0,x1,z1=ok.bounds;xx,zq=rn.uniform(x0,x1),rn.uniform(z0,z1);pt=Point(xx,zq)
            if not ok.contains(pt) or any(I[j]!=i and W[I[j]][1]>y1+.2 for j in tr.query(pt,predicate='dwithin',distance=2)):continue
            u=rn.random()
            if u<.5:r=rn.uniform(.5,.8);cc=[hx('6f8fae'),hx('d8d4ca'),hx('8fa0a8')][rn.integers(3)];rev(xx,zq,[(r,y1),(r,y1+1.5),(.01,y1+1.7)],cc,8)
            else:cubo(xx,zq,a,1,.7,y1,y1+.9,26,(210,210,206))
lod=0;print('fachadas',nf,'tejados',ntej,'tramos partidos',TR[0])
muro=lambda x,z,r=.5:len(tr.query(Point(x,z),predicate='dwithin',distance=r))>0 or len(tm_.query(Point(x,z),predicate='dwithin',distance=r))>0
EXTRA=[]
def sector(x,z,k='0v'):
    global sec;sec=k+'%d_%d'%(int(x//130),int(z//170))
compactar()
# puentes del Miguelete: tablero, barandas de balaustres y arco oscuro en cada cara
RU=lambda a,b:(np.hypot(b[0]-a[0],b[1]-a[1]),np.arctan2(b[1]-a[1],b[0]-a[0]))
gr=collections.defaultdict(list)
for b in SU['pue']:
    k=next((k for k in gr if np.hypot(np.mean([p[0] for p in b['l']])-k[0],np.mean([p[1] for p in b['l']])-k[1])<20),None) or (np.mean([p[0] for p in b['l']]),np.mean([p[1] for p in b['l']]));gr[k].append(b)
PUEN=[]
for k,L in gr.items():
    b=L[0];a_,b_=map(np.array,b['l']);L_,an=RU(a_,b_);u=(b_-a_)/L_;n=np.array([-u[1],u[0]]);pts=np.array([p for q in L for p in q['l']]);o=(pts-a_)@n;ancho=3.2 if b['w']<3.5 else 7.6;w0,w1=o.min()-ancho,o.max()+ancho;c0=a_;yb=np.mean([q['y'] for q in L],0)
    sector(*k);pie=hx('cfc6b2')
    for lod in(0,1):
        for w,sg in((w0,-1),(w1,1)):
            m=max(2,int(L_//3))
            for j in range(m):
                s0,s1=L_*j/m,L_*(j+1)/m;p0,p1=a_+u*s0+n*w,a_+u*s1+n*w;ya,yc=[yb[0]+(yb[1]-yb[0])*s/L_ for s in(s0,s1)]
                C=Cara(p1,p0) if sg>0 else Cara(p0,p1);ym=(ya+yc)/2;C.r4(0,C.L,ym+.15,ym+1.0,7,(235,228,212),.0);C.r4(0,C.L,ym-3.6,ym+.18,3,pie,.12);C.caja(0,C.L,ym+.98,ym+1.12,.16,pie,n0=-.16,lados=0)
                x,z=p0;cubo(x,z,an,.42,.42,ya-.2,ya+1.3,3,pie)
            t=a_+u*L_/2+n*w;C=Cara(t-u*L_*.5*sg*-1,t+u*L_*.5*sg*-1) if 0 else (Cara(a_+u*L_+n*w,a_+n*w) if sg>0 else Cara(a_+n*w,a_+u*L_+n*w));y=yb.mean();r=min(L_/2-7,9)
            for f in range(10):
                a0,a1=np.pi*f/10,np.pi*(f+1)/10;q(C.p(L_/2-r*np.cos(a0),y-4.6,.2),C.p(L_/2-r*np.cos(a1),y-4.6,.2),C.p(L_/2-r*np.cos(a1),y-4.4+3.4*np.sin(a1),.2),C.p(L_/2-r*np.cos(a0),y-4.4+3.4*np.sin(a0),.2),2,(18,22,26))
    lod=0
    for w in(w0,w1):v=[a_+n*(w-.2),a_+n*(w+.2),a_+u*L_+n*(w+.2),a_+u*L_+n*(w-.2)];EXTRA.append((yb.min()-3,yb.max()+1.2,[tuple(map(float,k)) for k in v]))
    PUEN.append((a_,u,n,w0,w1,L_,yb))
print('puentes',len(PUEN))
# rejas y muros de frente, según los límites de los padrones
nr=0;rz=0;mg_=STRtree(ENTRADAS);print('casas',dict(CUENTA))
for x1,z1,x2,z2,pad in json.load(open(ZIP+'frentes.json')):
    a,b=(x1+850,z1-80),(x2+850,z2-80);L=np.hypot(a[0]-b[0],a[1]-b[1]);m=Point((a[0]+b[0])/2,(a[1]+b[1])/2)
    if L<3.5 or not PER.contains(m) or tope(m.x,m.y)>.5 or MT.distance(m)<3.5:continue
    s=LineString([a,b]);js=[I[j] for j in tr.query(s.buffer(1.6),predicate='intersects')];s=s.difference(unary_union([P[j].buffer(1.5) for j in js])) if js else s
    jg=mg_.query(s,predicate='dwithin',distance=2)
    if len(jg):s=s.difference(unary_union([ENTRADAS[j].buffer(1.75) for j in jg]))
    if SU['cal'].intersects(s) or SU['agua'].intersects(s):s=s.difference(SU['cal'].buffer(.6)).difference(SU['agua'])
    rn=np.random.default_rng(int(pad or 1)%99991);u=rn.random();gran=L>25
    for t in (s.geoms if hasattr(s,'geoms') else [s]):
        if t.geom_type!='LineString' or t.length<2.6:continue
        k=max(1,round(t.length/6.5));q_=[t.interpolate(t.length*f/k).coords[0] for f in range(k+1)];por=rn.integers(k) if k>2 else -1
        for f,(c0,c1) in enumerate(zip(q_,q_[1:])):
            if f==por:continue
            C=Cara(c0,c1);ym=(suelo(*c0)+suelo(*c1))/2;sector(*c0);nr+=1;hh=.55 if u<.62 else 1.9 if u<.76 else .5;cm=osc(PCA[rn.integers(10)],.92);tot=ym+(2.15 if gran else 1.75)
            C.caja(0,C.L,ym-.4,ym+hh,.14,cm,2,n0=-.14,lados=0,abajo=0);C.r4(0,C.L,ym-.4,ym+hh,2,osc(cm,.9),-.14)
            lod=1;C.r4(0,C.L,ym-.4,ym+hh,2,cm);lod=0
            if u<.62:C.r4(0,C.L,ym+hh,tot,48,(210,214,208),0,u=(0,1));cubo(c0[0],c0[1],np.arctan2(C.r[1],C.r[0]),.36,.36,ym-.3,tot+.12,2,cm)
            elif u>=.76:
                for n_ in(-.32,.32):C.r4(0,C.L,ym+hh-.1,ym+1.6,56,(150,196,120),n_)
                C.caja(0,C.L,ym+.3,ym+1.3,.26,(58,92,44),2,n0=-.26,lados=1)
            v=[C.p(0,0,.16)[::2],C.p(C.L,0,.16)[::2],C.p(C.L,0,-.16)[::2],C.p(0,0,-.16)[::2]];EXTRA.append((ym-1,ym+1.9 if u<.76 else ym+1.6,[tuple(map(float,k)) for k in v]))
print('rejas y muros',nr)
# faroles: en avenidas y senderos del parque, globo cálido
FAR=[]
def farol(x,z,ex,ez,alto=4.2,brazo=0):
    y=suelo(x,z);ve=hx('26342f')
    for l_ in(0,1):
        globals()['lod']=l_;rev(x,z,[(.24,y-.1),(.13,y+.7),(.07,y+alto)],ve,6 if l_==0 else 4)
        if brazo:q((x,y+alto-.1,z),(x+ex*brazo,y+alto+.3,z+ez*brazo),(x+ex*brazo,y+alto+.4,z+ez*brazo),(x,y+alto,z),2,ve);cubo(x+ex*brazo,z+ez*brazo,np.arctan2(ez,ex),.9,.36,y+alto+.2,y+alto+.34,29,(255,240,214))
        else:rev(x,z,[(.1,y+alto),(.3,y+alto+.24),(.28,y+alto+.5),(.03,y+alto+.68)],(255,226,176),6 if l_==0 else 4,29)
    globals()['lod']=0;FAR.append((x,y+alto+.3,z))
par=SU['pas'];nfa=0
for n_,l in [(n,l) for n,l in zip(nom,ejes)]+senS:
    pq=n_ in [s[0] for s in senS] and (n_,l) in senS;av=not pq and any(k in n_ for k in('AGRACIADA','MILLAN','HERRERA','SUAREZ'));pa=30 if pq else 32
    for j,s in enumerate(np.arange(pa/2,l.length,pa)):
        p0,p1=l.interpolate(s-.5),l.interpolate(s+.5);dx,dz=p1.x-p0.x,p1.y-p0.y;en=par.buffer(12).contains(p0)
        if not PER.contains(p0):continue
        for sg in((1,-1) if av else ((1,) if j%2 else (-1,))):
            o=2.3 if pq else next((k for k in np.arange(2.5,15,.5) if SU['ace'].contains(Point(p0.x-dz*sg*k,p0.y+dx*sg*k))),None)
            if o is None:
                if pq or not en:continue
                o=6
            o+=0 if pq else .6;x,z=p0.x-dz*sg*o,p0.y+dx*sg*o;pt=Point(x,z);al=4.2 if en or pq else 8.2
            if muro(x,z,.8) or SU['agua'].distance(pt)<.6 or tope(x,z)>.6 or SU['cal'].contains(pt) or circ.distance(pt)<11.5 and alto_pista(pt)<suelo(x,z)+al+3.5 or any(np.hypot(x-f[0],z-f[2])<14 for f in FAR[-60:]):continue
            if MT.contains(pt) or any(ENTRADAS[j].distance(pt)<1.9 for j in mg_.query(pt,predicate='dwithin',distance=2)):continue
            sector(x,z,'1v');farol(x,z,dz*sg,-dx*sg,al,0 if al<5 else 2.2);nfa+=1
            if pq and j%2==0: # banco de listones
                xb,zb=x-dz*sg*.3+dx*2.4,z+dx*sg*.3+dz*2.4
                if not muro(xb,zb,1) and tope(xb,zb)<.4:y=suelo(xb,zb);an=np.arctan2(dz,dx);cubo(xb,zb,an,1.9,.5,y+.38,y+.46,2,hx('5d7a4a'));cubo(xb-dz*sg*.25,zb+dx*sg*.25,an,1.9,.07,y+.46,y+.9,2,hx('5d7a4a'));[cubo(xb+dx*e_,zb+dz*e_,an,.08,.44,y,y+.38,2,hx('2b322f')) for e_ in(-.8,.8)]
print('faroles',nfa)
# arbolado medido del modelo (LiDAR): copa según altura; se recorta bajo la pista
narb=0;ARB=collections.defaultdict(list);GRU=[]
for x,z,h in SU['arb']:
    pt=Point(x,z)
    if MT.contains(pt) or not SU['tierra'].contains(pt) or muro(x,z,.9) or any(ENTRADAS[j].distance(pt)<1.7 for j in mg_.query(pt,predicate='dwithin',distance=2)) or tope(x,z)>1.6 or SU['agua'].distance(pt)<.8 or SU['cal'].contains(pt) and SU['ace'].distance(pt)>.8 and SU['pas'].distance(pt)>.8:continue
    y=suelo(x,z);h=min(max(h,3.4),27.);dc=circ.distance(pt);en=par.contains(pt)
    if dc<16.5:h=min(h,(alto_pista(pt)-3.4-y)/1.14)
    elif dc<16.5+h*.3:h=min(h,(dc-11.5)/.36) if y+h>alto_pista(pt)-3 else h
    if h<3:continue
    kk=(int(x//6),int(z//6))
    if any(np.hypot(x-a,z-b)<2.6 for i_ in(-1,0,1) for j_ in(-1,0,1) for a,b in ARB[kk[0]+i_,kk[1]+j_]):continue
    ARB[kk].append((x,z));narb+=1;sector(x,z,'1v');rn=np.random.default_rng(abs(int(x*7+z*131)));u=rn.random();con=h>9 and en and u<.12;alto_=h>15
    r=h*(.17 if con else .36 if h<10 else .33);tono=rn.random();tc=hx('8a7058') if not alto_ else hx('a89a86')
    jac=SU['jac'] is not None and h<16 and len(SU['jac'].query(pt,predicate='dwithin',distance=3.5))>0
    T_=((.84,1.,.72),(.72,.96,.62),(.95,1.,.60),(.70,.92,.72),(1.,.86,.46))[4 if tono>.93 and not con else int(tono*4.2)%4]
    if jac and not con:T_=(.80,.42,1.)
    if narb%1500==0:compactar()
    if h>7:
        lod=2;sv=sec;sec='0z'+zona_(int(x//130),int(z//170));g_=225;cg=tuple(min(255,int(g_*t)) for t in T_)
        for dx,dz in((1,0),(0,1)):q((x-dx*r,y+h*.2,z-dz*r),(x+dx*r,y+h*.2,z+dz*r),(x+dx*r,y+h,z+dz*r),(x-dx*r,y+h,z-dz*r),56,cg)
        sec=sv
    for lod in(0,1):
        cubo(x,z,rn.random(),.26+h*.012,.26+h*.012,y-.15,y+h*(.5 if not con else .25),0,tc)
        if con: # conífera: pisos que se afinan
            for k in range(4 if not lod else 2):
                a=k*np.pi/(4 if not lod else 2)+.3;dx,dz=np.cos(a),np.sin(a);g_=int(rn.uniform(175,215));cg=(int(g_*.78),g_,int(g_*.82))
                for yy,s in((.36,1.25),(.60,.95),(.82,.6)):q((x-dx*r*s,y+h*(yy-.22),z-dz*r*s),(x+dx*r*s,y+h*(yy-.22),z+dz*r*s),(x+dx*r*s*.35,y+h*min(1.08,yy+.24),z+dz*r*s*.35),(x-dx*r*s*.35,y+h*min(1.08,yy+.24),z-dz*r*s*.35),56,cg)
            continue
        VV=.95 if h<10 else 1.3;nn=(7 if h>12 else 6) if not lod else 2
        for k in range(nn):
            a=k*np.pi/(3 if not lod else 2)+rn.random();dx,dz=np.cos(a),np.sin(a);yc=y+h*(.62 if k<3 else .74 if k<6 else .48);s=r*(1 if k<3 else .8);ox,oz=(0,0) if k<3 else (dx*r*.45,dz*r*.45);g_=int(rn.uniform(205,255));cg=tuple(min(255,int(g_*t)) for t in T_)
            q((x+ox-dx*s,yc-s*VV,z+oz-dz*s),(x+ox+dx*s,yc-s*VV,z+oz+dz*s),(x+ox+dx*s,yc+s*.95,z+oz+dz*s),(x+ox-dx*s,yc+s*.95,z+oz-dz*s),56,cg)
        if not lod:
            for yy in((.6,.8) if h<9 else ()):s=r*(.95 if yy<.75 else .65);yc=y+h*yy;q((x-s,yc,z-s),(x+s,yc-.3,z-s),(x+s,yc+.3,z+s),(x-s,yc,z+s),56,tuple(min(255,int(235*t)) for t in T_))
    if h>6:GRU.append((y-1,y+3,[(x-.46,z-.46),(x+.46,z-.46),(x+.46,z+.46),(x-.46,z+.46)]))
nfo=0
for x,z,h in FI_['arb']: # arbolado del fondo norte, medido en la superficie de la IDE
    if PER.distance(Point(x,z))<61 or muro(x,z,.6):continue
    nfo+=1;lod=0;sec='2v%d_%d'%(int(x//390),int(z//390));y=suelo(x,z);h=max(h,3.6);r=h*.36;rn=np.random.default_rng(abs(int(x*7+z*131)));g_=int(rn.uniform(195,245));a=rn.random()*3
    for k in(0,1.57):dx,dz=np.cos(a+k),np.sin(a+k);q((x-dx*r,y+h*.12,z-dz*r),(x+dx*r,y+h*.12,z+dz*r),(x+dx*r,y+h,z+dz*r),(x-dx*r,y+h,z-dz*r),56,(int(g_*.85),g_,int(g_*.68)))
print('arboles de fondo',nfo)
lod=0;print('arboles',narb,'troncos que chocan',len(GRU))
# accesos al viaducto: rampa de asfalto con cordón a cada lado
import puente
PTE,ra,rb=puente.perfil(suelo)
for (s0,x0,z0,h0,nx0,nz0),(s1,x1,z1,h1,nx1,nz1) in zip(PTE,PTE[1:]):
    if s0>=ra+1 and s1<=rb-1:continue
    sector(x0,z0);W0=puente.W_;P_=lambda x,z,nx,nz,o,h:(x+nx*o,h,z+nz*o)
    for lod in(0,1):
        q(P_(x0,z0,nx0,nz0,-W0,h0),P_(x0,z0,nx0,nz0,W0,h0),P_(x1,z1,nx1,nz1,W0,h1),P_(x1,z1,nx1,nz1,-W0,h1),2,(72,71,72))
        for o in(-W0,W0):
            q(P_(x0,z0,nx0,nz0,o,h0-1.2),P_(x1,z1,nx1,nz1,o,h1-1.2),P_(x1,z1,nx1,nz1,o,h1+.32),P_(x0,z0,nx0,nz0,o,h0+.32),2,(196,190,178));e=o*1.045;q(P_(x0,z0,nx0,nz0,e,h0-1.2),P_(x1,z1,nx1,nz1,e,h1-1.2),P_(x1,z1,nx1,nz1,e,h1+.32),P_(x0,z0,nx0,nz0,e,h0+.32),2,(196,190,178));q(P_(x0,z0,nx0,nz0,o,h0+.32),P_(x1,z1,nx1,nz1,o,h1+.32),P_(x1,z1,nx1,nz1,e,h1+.32),P_(x0,z0,nx0,nz0,e,h0+.32),2,(206,200,188))
        for o in(-.09,.09):pass
        q(P_(x0,z0,nx0,nz0,-.08,h0+.02),P_(x0,z0,nx0,nz0,.08,h0+.02),P_(x1,z1,nx1,nz1,.08,h1+.02),P_(x1,z1,nx1,nz1,-.08,h1+.02),2,(214,184,80))
lod=0;print('viaducto: puntos',len(PTE),'pendiente max',max(abs(b[3]-a[3])/max(.3,b[0]-a[0]) for a,b in zip(PTE,PTE[1:])))
FUT=[];exec(compile(open(AQ+'/futuro_pra.py').read(),'futuro_pra.py','exec'))
exec(compile(open(AQ+'/vida_pra.py').read(),'vida_pra.py','exec'))
compactar();out=[];tri=[0,0,0]
for (k,ld),L_ in sorted(GA.items()):
    p,u,c=(np.concatenate([l[j] for l in L_]) for j in range(3));L_.clear();p=p.astype(float);u=np.clip(u,0,1);n=len(p)//4;ix=(np.arange(n)[:,None]*4+[0,1,2,0,2,3]).reshape(-1,3);V=p[ix];ar=np.linalg.norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),axis=1);ix=ix[ar>1e-4]
    assert np.isfinite(p).all();tri[ld]+=len(ix);out.append((int(k[0]),k[1:],ld,p,np.round(u.reshape(-1,2)*65535).astype('u2'),c,ix))
# edificios del modelo: teja lisa; la coordenada de textura cambia con la orientación para que las aristas queden vivas
gam=lambda c:np.clip(255*(c/255.)**1.35*.98,0,255).astype('u1')
jun=collections.defaultdict(list)
from hitos_comp import grandes
for k,a,b,ld,p,c in HZ['N']:jun[a,b,ld].append((p,c))
for k,a,b,ld,p,c in HZ['N']:
    if ld==1:
        p,c=grandes(p,c)
        if len(p):jun['z'+zona_(a,b),0,2].append((p,c))
for (a,b,ld),L in sorted(jun.items(),key=lambda t:str(t[0])):
    p=np.concatenate([l[0] for l in L]);c=np.concatenate([l[1] for l in L]);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None];h_=np.round(n*4).astype(int)+4;id_=h_[:,0]*81+h_[:,1]*9+h_[:,2];uv=np.stack([(2.3+.4*(id_%27)/27)/8,(.3+.4*(id_//27)/27)/8],-1)
    out.append((0,'h'+a if ld==2 else 'h%d_%d'%(a,b),ld,p.reshape(-1,3),np.repeat(np.round(uv*65535).astype('u2'),3,0),gam(c.reshape(-1,3)),np.arange(len(p)*3).reshape(-1,3)));tri[ld]+=len(p)
cp=np.concatenate([c[0] for c in HZ['CA']]);cu=np.concatenate([c[1] for c in HZ['CA']]);out.append((7,'v',0,cp.reshape(-1,3),np.round(cu.reshape(-1,2)*65535).astype('u2'),np.full((len(cp)*3,3),255,'u1'),np.arange(len(cp)*3).reshape(-1,3)))
pickle.dump(dict(out=out,pte=dict(p=[[round(float(v),2) for v in r[1:4]] for r in PTE],w=puente.W_-.2,ruta=RVIA,salida=[round(float(v),1) for v in(*(puente.marco(-26)[0]+puente.marco(-26)[1]*2.7),*(puente.marco(-20)[0]+puente.marco(-20)[1]*2.7))]),fut=FUT,cart=CART,corn=CORN,holos=HOL,rut=RUT,lin=LIN,nom=NOM,traj=TRA,sal=SAL,nieb=NIEB,muros=[(W[i][0],W[i][1],list(P[i].exterior.coords[:-1])) for i in I if ED[cuer[i][0]]['zona']=='B' or PER.distance(P[i])<3]+HZ['MU']+EXTRA+GRU+PORCHES),open(AQ+'/gen.pkl','wb'))
print('segundos',round(time.time()-T0),'tri LOD0/1',tri,'mallas',len(out),'carteles',len(CART),'rutas',len(RUT),'lineas',len(LIN),dict(stats))
