# Tránsito, peatones, nombres de calles y recorrido de salida
import networkx as nx,itertools
from shapely.ops import linemerge,unary_union
rk=lambda c:(round(c[0]),round(c[1]));GR=nx.Graph()
for l,n in zip(ejes,nom):GR.add_edge(rk(l.coords[0]),rk(l.coords[-1]),n=n,l=l,w=l.length)
def anillo(ns):
    en=lambda n:{v for a,b,q_ in GR.edges(data=True) if q_['n']==n for v in(a,b)};K=[en(a)&en(b) for a,b in zip(ns[-1:]+ns[:-1],ns)]
    if not all(K):raise ValueError('no se cortan '+str([(a,b) for k,a,b in zip(K,ns[-1:]+ns[:-1],ns) if not k]))
    H={n:nx.Graph([(u,v,q_) for u,v,q_ in GR.edges(data=True) if q_['n']==n]) for n in set(ns)};mejor=None
    for c in itertools.product(*K):
        if len(set(c))<len(c):continue
        t=0;cam=[]
        for n,a,b in zip(ns,c,c[1:]+c[:1]):
            try:pp=nx.shortest_path(H[n],a,b,'w')
            except Exception:t=1e9;break
            for u,v in zip(pp,pp[1:]):l=H[n][u][v]['l'];cs=list(l.coords);cs=cs if rk(cs[0])==u else cs[::-1];cam+=cs[:-1];t+=l.length
        if t<1e8 and (mejor is None or t<mejor[0]):mejor=(t,cam)
    if not mejor:raise ValueError('sin camino')
    return mejor[1]
def suave(R,r=6.):
    g=LineString(R+[R[0]]);n=int(g.length);Q=np.array([g.interpolate(k*g.length/n).coords[0] for k in range(n)]);w=int(r);ker=np.hanning(2*w+3)[1:-1];ker/=ker.sum();E_=np.r_[Q[-w:],Q,Q[:w]];return np.stack([np.convolve(E_[:,k],ker,'valid') for k in(0,1)],1)
RUT=[];CALB=SU['cal'].buffer(.4)
def probar(ns,Q):
    mal=sum(muro(x,z,1.3) or not PER.contains(Point(x,z)) for x,z in Q);cz=[k for k,o_ in enumerate(RUT) if LineString(o_).buffer(1.2).intersects(LineString(Q))];print('ruta',ns,len(Q),'mal',mal,'cruza',cz)
    if mal<3 and not cz:RUT.append(Q)
# manzanas elegidas solas: cada anillo es el borde de una cara de la red de calles, sin pisar a los demás
from shapely.ops import polygonize
DIR={};IR={}
for (n_,l),t in zip(VIAS,TIPO_V):
    DIR[rk(l.coords[0]),rk(l.coords[-1])]=t['sentido']=='yes'
CA=[c for c in polygonize(unary_union([l for l in ejes])) if 4500<c.area<52000 and c.minimum_rotated_rectangle.area>0 and PER.buffer(-4).contains(c)];print('caras',len(CA));rr=np.random.default_rng(5);EJU=unary_union(ejes)
def contra(R):
    m=0;t=0;L=LineString(R)
    for (n_,l),ty in zip(VIAS,TIPO_V):
        if ty['sentido']!='yes' or l.length<15 or l.distance(L)>.6:continue
        a,b=l.interpolate(.25,True),l.interpolate(.75,True)
        if L.distance(a)>.6 or L.distance(b)>.6:continue
        sa,sb=L.project(a),L.project(b);t+=1;m+=(sb<sa)
    return m,t
for c in sorted(CA,key=lambda c:-c.area/c.length+rr.random()*8):
    if len(RUT)>=44:break
    R=list(c.exterior.coords)[:-1];m,t=contra(R)
    if t and m*2>t:R=R[::-1];m=t-m
    if t and m/t>.34:continue
    Q=suave(R)
    if len(Q)<220 or LineString(Q).intersection(CALB).length<.97*len(Q):continue
    mal=sum(muro(x,z,1.3) or not PER.contains(Point(x,z)) or any(k.contains(Point(x,z)) for k in MUE) for x,z in Q[::2])
    if mal<2 and not any(LineString(o_).buffer(3.2).intersects(LineString(Q)) for o_ in RUT):RUT.append(Q)
print('anillos de tránsito',len(RUT),'largo',[len(q_) for q_ in RUT])
RUT=[[[round(float(x),1),round(float(z),1)] for x,z in Q[::3]] for Q in RUT];LIN=[]
def tramo(l,s0,s1,off,lib):
    r=[];ini=None
    for s in np.arange(s0,s1+.01,1):
        a,b=l.interpolate(max(0,s-.5)),l.interpolate(min(l.length,s+.5));dx,dz=b.x-a.x,b.y-a.y;n=np.hypot(dx,dz) or 1;p_=l.interpolate(s);x,z=p_.x-dz/n*off,p_.y+dx/n*off;ok=PER.buffer(-2).contains(Point(x,z)) and not muro(x,z,lib)
        if ok and ini is None:ini=(s,x,z)
        if (not ok or s>s1-1) and ini is not None:
            if ult[0]-ini[0]>10:r.append([round(float(v),1) for v in(ini[1],ini[2],ult[1],ult[2])])
            ini=None
        if ok:ult=(s,x,z)
    return r
for l,n in zip(ejes,nom):
    if l.length<28:continue
    for sd in(1,-1):
        a,b=l.interpolate(l.length/2-.5),l.interpolate(l.length/2+.5);dx,dz=b.x-a.x,b.y-a.y;o=[k for k in np.arange(2,16,.5) if SU['ace'].contains(Point(a.x-dz*sd*k,a.y+dx*sd*k))]
        if o:LIN+=tramo(l,7,l.length-7,sd*(np.mean(o)+.3),.35)
for f_ in capa('senderos'): # caminos del parque y de las plazas
    l=LineString(loc(f_['geometry']['coordinates']))
    if f_['properties']['t']=='steps' or l.length<14 or not l.intersects(PER):continue
    for s in np.arange(1,l.length-11,46):LIN+=tramo(l,s,min(l.length-1,s+42),.5 if int(s)%2 else -.5,.4)
LIN=[l for l in LIN if not any(k.intersects(LineString([l[:2],l[2:]])) for k in MUE)]
print('lineas de peatones',len(LIN));NOM=[]
for l,n in zip(ejes,nom):
    if n=='S/D':continue
    for s in np.arange(min(12,l.length/2),l.length,24):p_=l.interpolate(s);NOM.append([round(p_.x),round(p_.y),n])
NOM+=[[x,z,n] for x,z,n in ((-180,-600,'JUEGOS DEL PARQUE RODÓ'),(-129,-669,'ROCK AND SAMBA'),(-150,-597,'LA CASA DEL TERROR'),(-178,-710,'MONTAÑA RUSA'),(-123,-622,'TORRE DE CAÍDA'),(-150,-650,'JUEGOS DEL PARQUE RODÓ'),(-170,-720,'JUEGOS DEL PARQUE RODÓ'),(-400,-785,'MUELLE SUDESTADA'),(-470,-745,'MUELLE SUDESTADA'),(-540,-695,'MUELLE SUDESTADA'),(-15,-1106,'CASTILLITO'),(-60,-1010,'LAGO DEL PARQUE RODÓ'),(-90,-980,'LAGO DEL PARQUE RODÓ'),(-450,-920,'EDIFICIO MERCOSUR · PARQUE HOTEL'),(-420,-880,'PARQUE HOTEL'),(-250,-1085,'CASINO PARQUE HOTEL'),(155,-945,'MUSEO NACIONAL DE ARTES VISUALES'),(-40,-658,'ESTADIO LUIS FRANZINI'),(-345,-260,'TEATRO DE VERANO'),(-300,-200,'CANTERAS DEL PARQUE RODÓ'),(-264,-37,'LAGO DE LAS CANTERAS'),(-30,-440,'FACULTAD DE INGENIERÍA'),(0,-360,'FACULTAD DE INGENIERÍA'),(225,-1350,'FACULTAD DE ARQUITECTURA'),(506,1431,'FARO DE PUNTA CARRETAS'),(510,1470,'FARO DE PUNTA CARRETAS'),(530,1400,'FARO DE PUNTA CARRETAS'),(545,1600,'PUNTA BRAVA'),(590,920,'PISTA DE SKATE'),(-117,-886,'MONUMENTO A RODÓ'),(-206,-1155,'FUENTE DE LOS ATLETAS'),(-364,301,'MEMORIAL DEL HOLOCAUSTO'),(-83,-1049,'PABELLÓN DE LA MÚSICA'),(330,-840,'PUENTE SARMIENTO'),(-620,-930,'PLAZA REPÚBLICA ESPAÑOLA'),(279,-818,'CASA VILAMAJÓ'),(150,-9,'CLUB DE GOLF'))]
NOM+=[[round(sP(u,w_)[0]),round(sP(u,w_)[1]),n] for u,w_,n in [(u,w_,'PARQUE SUDESTADA') for u in range(-110,120,22) for w_ in(-72,0,72)]+[(4,-46,'LA RUEDA DEL TIEMPO'),(66,-50,'AERÓSTATOS'),(-50,40,'LOS PISTONES'),(45,35,'CORRIENTE SUR'),(85,30,'CORRIENTE SUR'),(-118,-60,'EL PAMPERO')]]
NOM+=[[x,z,'PLAYA RAMÍREZ'] for x in range(-520,-240,40) for z in range(-860,-380,40) if SU['playa'].contains(Point(x,z))]+[[x,z,'PARQUE RODÓ'] for x in range(-260,60,55) for z in range(-1160,-780,55) if SU['pas'].contains(Point(x,z))]+[[x,z,'CLUB DE GOLF'] for x in range(-180,400,70) for z in range(-150,620,70) if SU['pas'].contains(Point(x,z))]
# salidas: al lado de los juegos, y el camino que va al faro
def eje_(nn,a,b):
    G_=nx.Graph()
    for l,n in zip(ejes,nom):
        if nn in n:G_.add_edge(rk(l.coords[0]),rk(l.coords[-1]),l=l,w=l.length)
    f=lambda c:min(G_,key=lambda k:np.hypot(k[0]-c[0],k[1]-c[1]));pp=nx.shortest_path(G_,f(a),f(b),'w');c=[]
    for u,v_ in zip(pp,pp[1:]):l=G_[u][v_]['l'];cs=list(l.coords);c+=(cs if rk(cs[0])==u else cs[::-1])[:-1]
    l=LineString(c);return [[round(l.interpolate(s).x,1),round(l.interpolate(s).y,1)] for s in np.arange(0,l.length,2)]
def probar_(nn,a,b):
    for k in range(3):
        try:return eje_(nn,a,b)
        except Exception as x_:print('salida',nn,x_);a=(a[0]+15,a[1])
T1=probar_('',(-236,-618),(50,-1100));T2=probar_('VINOCUR',(560,820),(600,1310))
TRA=T1+T2;SAL=[4,len(T1)+40];print('salidas',len(T1),len(T2),T1[4:6],T2[40:42])
PL=LineString([p[:2] for p in PTE_['p']]).buffer(PTE_['w'])
RUT=[r for r in RUT if not LineString(r+r[:1]).intersects(PL) or not LineString(r+r[:1]).intersection(PL).length>20];LIN=[l for l in LIN if not LineString([l[:2],l[2:]]).intersects(PL)]
_r=SUO.buffer(-10.5).exterior;T3=[[round(_k.x,1),round(_k.y,1)] for s in np.arange(0,PIERL.length,2) for _k in [PIERL.interpolate(s)]];T3=T3+[[round(sP(u,0)[0],1),round(sP(u,0)[1],1)] for u in range(100,-90,-2)]
SAL.append(len(TRA)+8);TRA=TRA+T3
_E=STRtree([Polygon(m[2]).buffer(.7) for m in EXTRA_H])
def _pe(a,b):
    l=LineString([a,b])
    if l.length>12 and not len(_E.query(l,predicate='intersects')):LIN.append([round(k,1) for k in(*a,*b)])
for u0 in range(-84,100,28):
    for w_ in(-20,-14,14,20):_pe(sP(u0,w_),sP(u0+24,w_))
for s in np.arange(4,_r.length-30,34):
    for d_ in(3.6,17.):
        g_=SUO.buffer(-d_).exterior;f_=s/_r.length;_pe(g_.interpolate(f_,normalized=True).coords[0],g_.interpolate(f_+24/_r.length,normalized=True).coords[0])
for s in np.arange(6,PIERL.length-30,34):
    for o in(-4.3,4.3):
        a,b=[(lambda k,m:(k.x-(m.y-k.y)/.5*o,k.y+(m.x-k.x)/.5*o))(PIERL.interpolate(t),PIERL.interpolate(t+.5)) for t in(s,s+28)];_pe(a,b)
print('lineas con el anexo',len(LIN))
