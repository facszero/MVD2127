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
RUT=[]
def probar(ns,Q):
    mal=sum(muro(x,z,1.3) or not PER.contains(Point(x,z)) for x,z in Q);cz=[k for k,o_ in enumerate(RUT) if LineString(o_).buffer(1.2).intersects(LineString(Q))];print('ruta',ns,len(Q),'mal',mal,'cruza',cz)
    if mal<3 and not cz:RUT.append(Q)
# rambla: ida por la calzada del río y vuelta por la de los edificios
Rb=[l for l,n in zip(ejes,nom) if n in('RBLA REPUBLICA DEL PERU','RBLA ARMENIA') and l.intersects(PER)];GG=nx.Graph()
for l in Rb:GG.add_edge(rk(l.coords[0]),rk(l.coords[-1]),l=l,w=l.length)
def camino(a,b,pr):
    no=min(GG,key=lambda k:np.hypot(k[0]-a[0],k[1]-a[1])),min(GG,key=lambda k:np.hypot(k[0]-b[0],k[1]-b[1]));H=GG.copy();H.remove_nodes_from(pr);pp=nx.shortest_path(H,no[0],no[1],'w');c=[]
    for u,v in zip(pp,pp[1:]):l=GG[u][v]['l'];cs=list(l.coords);c+=(cs if rk(cs[0])==u else cs[::-1])[:-1]
    return c+[no[1]],pp
try:
    A_,pa=camino((261,91),(1031,-880),[(386,-496)]);print('rambla',len(A_),pa[:3],pa[-2:])
except Exception as x_:print('rambla',x_);A_=None
CAL=SU['cal'];E1=[l for l in Rb]
def carriles(): # dos carriles paralelos al eje medio de la rambla, dentro de la calzada
    L=LineString([(262,60),(258,-20),(253,-120),(250,-220),(255,-310),(283,-385),(330,-440),(398,-523),(470,-612),(545,-702),(617,-775),(689,-849),(760,-905),(850,-925),(960,-905),(1040,-893)]+[(1150,-876),(1250,-858),(1320,-856),(1400,-871),(1480,-892),(1550,-915),(1598,-946),(1626,-985),(1640,-1040),(1654,-1130),(1678,-1240),(1708,-1340),(1742,-1420),(1782,-1466),(1836,-1496),(1876,-1507)]);return L
for ns in (['26 DE MARZO','RAMON MASINI','JUAN BENITO BLANCO','GABRIEL A PEREIRA'],['26 DE MARZO','FELIX BUXAREO','JUAN BENITO BLANCO','MANUEL V PAGOLA'],['JOSE ELLAURI','JOSE MARTI','ALEJANDRO CHUCARRO','GABRIEL A PEREIRA'],['PEDRO F BERRO','JUAN M PEREZ','ROQUE GRASERAS','JAIME ZUDAÑEZ'],['PEDRO F BERRO','JUAN MARIA PEREZ','JUAN BENITO BLANCO','JAIME ZUDAÑEZ'],['ROQUE GRASERAS','FRANCISCO SOLANO ANTUÑA','JUAN BENITO BLANCO','21 DE SETIEMBRE'],['JUAN BENITO BLANCO','DR JOSE SCOSERIA','PEDRO F BERRO','JAIME ZUDAÑEZ'],['TOMAS DIAGO','FRANCISCO SOLANO ANTUÑA','ROQUE GRASERAS','JUAN MARIA PEREZ'],['ALEJANDRO CHUCARRO','JOSE MARTI','JUAN BENITO BLANCO','RAMON MASINI'],['LIBERTAD','GABRIEL A PEREIRA','JOSE ELLAURI','RAMON MASINI'],['26 DE MARZO','AV BRASIL','ALEJANDRO CHUCARRO','JOSE MARTI'],['TTE GRAL PABLO GALARZA','DR LUIS BONAVITA','BV 26 DE MARZO','AV DR LUIS ALBERTO DE HERRERA'],['JOSE A ITURRIAGA','MARCO BRUTO','ANTONIO D COSTA','JULIO CESAR'],['ECHEVARRIARZA','MARCO BRUTO','ANTONIO D COSTA','AV DR LUIS ALBERTO DE HERRERA'],['TOMAS DE TEZANOS','MIGUEL GRAU','PEDRO BUSTAMANTE','SALDANHA DA GAMA'],['MIGUEL GRAU','MELITON GONZALEZ','ARTURO PRAT','TOMAS DE TEZANOS'],['RBLA REP FEDERAL DE ALEMANIA','BUZO CASTAGNOLA','ALEJO RODRIGUEZ']):
    try:probar(ns,suave(anillo(ns)))
    except Exception as x_:print(ns,x_)
nr=len(RUT)
def rambla(): # las dos calzadas más largas entre Bulevar España y Kibón
    der=[];izq=[];ref_=carriles()
    for s in np.arange(4,ref_.length-4,4):
        a,b=ref_.interpolate(s-1),ref_.interpolate(s+1);t_=np.array([b.x-a.x,b.y-a.y]);t_/=np.hypot(*t_);n_=np.array([-t_[1],t_[0]]);p0=np.array(ref_.interpolate(s).coords[0]);h=[]
        for l in Rb:
            r=LineString([p0-n_*22,p0+n_*22]).intersection(l)
            if not r.is_empty:
                for g_ in (r.geoms if hasattr(r,'geoms') else [r]):h.append((np.array(g_.coords[0])-p0)@n_)
        if len(h)<2:continue
        h=sorted(h);izq.append(p0+n_*h[0]);der.append(p0+n_*h[-1])
    return der+izq[::-1]
Q=suave([tuple(v) for v in rambla()],5);probar('rambla',Q);NRB=len(RUT)-1
RUT=[[[round(float(x),1),round(float(z),1)] for x,z in Q[::3]] for Q in RUT]
if NRB>=0 and len(RUT)>nr:RUT=RUT
LIN=[]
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
    if l.length<28 or 'RBLA' in n:continue
    for sd in(1,-1):
        a,b=l.interpolate(l.length/2-.5),l.interpolate(l.length/2+.5);dx,dz=b.x-a.x,b.y-a.y;o=[k for k in np.arange(2,16,.5) if SU['ace'].contains(Point(a.x-dz*sd*k,a.y+dx*sd*k))]
        if o:LIN+=tramo(l,7,l.length-7,sd*(np.mean(o)+.3),.35)
for l in Rb+[l for l,n in zip(ejes,nom) if n=='RBLA MAHATMA GANDHI']: # paseo de la rambla
    for sd in(1,-1):
        a,b=l.interpolate(l.length/2-.5),l.interpolate(l.length/2+.5);dx,dz=b.x-a.x,b.y-a.y;o=[k for k in np.arange(4,24,.5) if SU['ram'].contains(Point(a.x-dz*sd*k,a.y+dx*sd*k))]
        if len(o)>3:
            for k in(.35,.7):
                for s in np.arange(2,l.length-14,46):LIN+=tramo(l,s,min(l.length-1,s+42),sd*o[int(len(o)*k)],.5)
rg=np.random.default_rng(4);pb=SU['playa'].buffer(-9) # gente que camina por la orilla
L_=carriles()
for s in np.arange(120,L_.length-60,30):
    a,b=L_.interpolate(s),L_.interpolate(s+1);dx,dz=b.x-a.x,b.y-a.y;o=[k for k in np.arange(12,90,1) if pb.contains(Point(a.x-dz*k,a.y+dx*k))]
    if len(o)>6:
        for f in(.45,.85):LIN+=tramo(L_,s,s+27,o[int((len(o)-1)*f)],1)
print('lineas de peatones',len(LIN))
NOM=[]
for l,n in zip(ejes,nom):
    for s in np.arange(min(12,l.length/2),l.length,24):p_=l.interpolate(s);NOM.append([round(p_.x),round(p_.y),n])
for x,z in((300,-300),(400,-470),(520,-600),(640,-730),(780,-840),(900,-850),(330,-60),(310,-180)):NOM.append([x,z,'PLAYA POCITOS'])
NOM+=[[176,-99,'PLAZA GOMENSORO'],[292,195,'PLAZA DANIEL MUÑOZ'],[430,150,'PUNTA TROUVILLE'],[1206,-718,'KIBON'],[1200,-832,'LETRAS DE MONTEVIDEO'],[637,-823,'PLAZUELA MASSERA'],[1405,-1640,'MONTEVIDEO SHOPPING'],[1310,-1650,'MONTEVIDEO SHOPPING'],[1400,-1450,'WORLD TRADE CENTER'],[1500,-1545,'WORLD TRADE CENTER'],[1534,-960,'EDIFICIO PANAMERICANO'],[1790,-880,'PUERTITO DEL BUCEO'],[1880,-920,'PUERTITO DEL BUCEO'],[1840,-790,'PUERTITO DEL BUCEO'],[1820,-1405,'PLAYA DEL BUCEO'],[1676,-1336,'PLAZA ARMENIA']]
# salida del manejo libre: por la rambla, del lado del río, hacia las letras
d_=rambla();h_=LineString([tuple(v) for v in d_[:len(d_)//2]]);TRA=[[round(h_.interpolate(s).x,1),round(h_.interpolate(s).y,1)] for s in np.arange(0,h_.length,2)]
EXTRA=[(suelo(1188,-832)-1,suelo(1188,-832)+3.2,[(1187.9,-839.7),(1189.6,-839.7),(1189.6,-824.3),(1187.9,-824.3)])]
