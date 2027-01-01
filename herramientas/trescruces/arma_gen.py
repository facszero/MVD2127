import re
s=open('../pocitos/gen_poc.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
def corte(a,b,nuevo=''):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+nuevo+s[j:]
r("# Generador de Pocitos: viste los volúmenes medidos, suma árboles, palmeras, playa, tránsito y peatones.","# Generador de Tres Cruces y Parque Batlle: viste los volúmenes medidos, suma emblemáticos, parque, tránsito y peatones.")
r("from shapely import constrained_delaunay_triangles as cdt\n","""from shapely import constrained_delaunay_triangles as _cdt,GeometryCollection
def cdt(p):
    for g in(p,p.simplify(.02).buffer(0),p.buffer(.01).buffer(-.01),p.convex_hull):
        try:return _cdt(g)
        except Exception:pass
    return GeometryCollection()
""")
corte("import lugares;OSMPOLI","W=[];cuer={}")
r("if cu[0][0].area<9 or p.intersects(PIT) and not det:continue","if cu[0][0].area<9:continue")
corte("COM=('26 DE MARZO'","VUELO=","COM=('8 DE OCTUBRE','BV GRAL ARTIGAS','GARIBALDI','AV ITALIA','18 DE JULIO','GOES','MIGUELETE','ACEVEDO','COLONIA','CUFRÉ','PRESIDENTE BERRO');NEON=('8 DE OCTUBRE','ARTIGAS','GARIBALDI','18 DE JULIO','AV ITALIA')\n")
r("LEJ.update({'balcon'","TIPO['hospital']=(4.6,3.7,2.7,2.1,1.75,(18,20),2,'faja pretil');LEJ.update({'hospital':(54,6,4),'balcon'")
r("exec(compile(open(AQ+'/hitos_poc.py').read(),'hitos_poc.py','exec'));exec(compile(open(AQ+'/hitos_este.py').read(),'hitos_este.py','exec'))","""EXTRA_H=[];lib=open(os.path.join(NUC,'letras.py')).read();exec(compile(lib,'letras.py','exec'));exec(compile(open(AQ+'/hitos_tcr.py').read(),'hitos_tcr.py','exec'))""")
r("tp=material(tipo(e,h,rn),rn);c=color_de","tp=material(tipo(e,h,rn),rn);tp='hospital' if int(g)//100 in HOSP else tp;c=(236,230,216) if tp=='hospital' else color_de")
r("nf=0;ntej=0;FREN=[];MEDI=[]\n","nf=0;ntej=0;FREN=[];MEDI=[];HOSP={900107,900113,905124,904152,906166}\n")
r("sueltos_poc();puertito()","estadio();obelisco();plazas();anden()")
r("if 'RBLA' in n_ or 'RAMBLA' in n_:continue\n    for j_","if l.length<20:continue\n    for j_")
r(" or SU['playa'].distance(pt)<25","")
r("np.arange(2.5,15,.5) if SU['ace']","np.arange(2.5,17,.5) if SU['ace']");r("SU['ace'].contains(Point(p0.x-dz*sg*k,p0.y+dx*sg*k))),None)\n        if o is None","SU['ace'].union(SU['pas']).contains(Point(p0.x-dz*sg*k,p0.y+dx*sg*k))),None)\n        if o is None") if 0 else None
# árboles: copa y altura medidas
r("for x,z,h,n in SU['arb']:\n    pt=Point(x,z)\n","ESP=['Platano','Tipa','Paraiso','Fresno','Arce','Eucalipto'];PE2=FON.buffer(5)\nfor x,z,h,co_ in SU['arb']:\n    pt=Point(x,z);n=ESP[abs(int(x*3+z*17))%5]\n    if not PE2.contains(pt):continue\n    if h>17 and SU['pas'].contains(pt):n='Eucalipto'\n")
r("h=min(max(h,3.2),13.5)","h=min(max(h,3.2),24.)")
r("SU['cal'].contains(pt) and SU['ace'].distance(pt)>.6:continue\n    y=suelo","SU['cal'].contains(pt) and min(SU['ace'].distance(pt),SU['pas'].distance(pt))>.6 or SU['can'].contains(pt) or SU['pis'].contains(pt) or SU['agua'].distance(pt)<2 or any(m_.contains(pt) for m_ in MUE):continue\n    y=suelo")
r("r=h*(.36 if n in('Platano','Tipa','Paraiso') else .3);jac=n=='Jacaranda'","r=min(max(h*.24,co_*1.05),h*.46);jac=False")
r("    if dc<13:h=min(h,(alto_pista(pt)-3.6-y)/1.12)\n","    rc_=min(max(h*.24,co_*1.05),h*.46)\n    if dc-rc_*1.25<10.9:\n        if dc>12.6:co_=(dc-10.9)/1.35;h=min(h,(dc-10.9)/.31)\n        else:h=min(h,(alto_pista(pt)-3.4-y)/1.3);co_=min(co_,h*.34)\n")
r("narb=0;muro=","narb=0;MUE=[Polygon(m[2]).buffer(.6) for m in EXTRA_H];muro=")
r("<2.4 for a,b in ARB[-40:]","<2.6 for a,b in ARB[-160:]")
corte("def palmera(x,z,h):","# torres 2127 parados")
r("lod=0;print('arboles'","lod=0;print('arboles'") if 0 else None
r("# torres 2127 parados en el río","lod=0;print('arboles',narb)\n# torres 2127 en el horizonte, fuera del límite")
i=s.index("for x,z,h,r in((640");j=s.index("\n",i);s=s[:i]+"for x,z,h,r in((-1500,-500,150,14),(-1420,380,120,12),(-1150,-1180,140,13),(-420,-1350,170,15),(300,-1180,130,12),(900,-1050,160,15),(1600,-420,140,14),(1720,260,170,15),(1380,900,120,12),(560,1250,150,14),(-250,1220,130,13),(-980,1080,160,15)):"+s[j:]
r("    y=-23;k=rn.integers(4);","    y=suelo(x,z)-6;k=rn.integers(4);")
r("futuro_poc.py','exec'","futuro_tcr.py','exec'");r("AQ+'/futuro_poc.py'","AQ+'/futuro_tcr.py'");r("AQ+'/vida_poc.py'","AQ+'/vida_tcr.py'");r("'vida_poc.py','exec'","'vida_tcr.py','exec'")
r("+EXTRA+TOR_MU+CERCOS+PORCHES)","+EXTRA_H+CERCOS+PORCHES)");r("CERCOS+PORCHES]);_n","CERCOS+PORCHES+EXTRA_H]);_n")
open('gen_tcr.py','w').write(s)
# biblioteca de letras y muro cortina, sacada de los emblemáticos de Pocitos
p=open('../pocitos/hitos_poc.py').read();e=open('../poc/hitos_este.py').read();a=p.index("LET={");L=p[a:p.index("\n",a)+1];x=e[e.index("VZ=("):e.index("@hito(185777486)")]
open('../barrio/letras.py','w').write("# Letras por puntos, muro cortina y ayudas para edificios modernos. Lo cargan los generadores después de hitos.py.\n"+L+"OR={r[0]:r for r in AL};"+x)
f=open('../pocitos/futuro_poc.py').read();i=f.index("# 4. la rambla");j=f.index("# 5. tótems");f=f[:i]+f[j:];f=f[:f.index("# 6. puentes de vidrio")]
f=f.replace("# Capa 2127 de Pocitos y Buceo. Se suma a edificios comunes: los emblemáticos quedan intactos (salvo los puentes del World Trade Center).","# Capa 2127 de Tres Cruces y Parque Batlle. Se suma a edificios comunes: de los emblemáticos sólo se encienden bordes.")
k=f.index("AVE=(");f=f[:k]+"AVE=('8 DE OCTUBRE','ARTIGAS','GARIBALDI','AV ITALIA','18 DE JULIO','CENTENARIO','MORQUIO','RICALDONI','GOES','COLONIA')"+f[f.index("\n",k):]
f=f.replace(" or rl.contains(Point(p0.x-dz*sg*o,p0.y+dx*sg*o))","")
f+='''# 6. Estadio: corona celeste sobre las tribunas, filo de la torre y pasajes señalados
for g_ in (TR_E.geoms if hasattr(TR_E,'geoms') else [TR_E]):
    if g_.area<900:continue
    R_=[k for k in Polygon(g_.exterior).simplify(.3).exterior.coords]
    for a,b in zip(R_,R_[1:]):
        L=np.hypot(a[0]-b[0],a[1]-b[1]);m=((a[0]+b[0])/2,(a[1]+b[1])/2);d=np.hypot(m[0]-508,m[1]-172)
        if d<96 or L<1:continue
        u_=np.array([m[0]-508,m[1]-172])/d
        if abs(((b[0]-a[0])*u_[0]+(b[1]-a[1])*u_[1])/L)>.75:continue
        n=max(1,int(L//6))
        for k in range(n):
            p0=(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n);p1=(a[0]+(b[0]-a[0])*(k+1)/n,a[1]+(b[1]-a[1])*(k+1)/n);al=lambda p:min(28.4,float(np.nanmax(S_(p[0]-u_[0]*np.array([.8,1.6,2.4]),p[1]-u_[1]*np.array([.8,1.6,2.4])))))+1.25
            if despejado(*p0,al(p0),2):h0,h1=al(p0),al(p1);ex,ez=u_*.25;fq((p0[0]+ex,h0,p0[1]+ez),(p1[0]+ex,h1,p1[1]+ez),(p1[0]+ex,h1+.3,p1[1]+ez),(p0[0]+ex,h0+.3,p0[1]+ez),None,(90,200,255));fq((p1[0]-ex,h1,p1[1]-ez),(p0[0]-ex,h0,p0[1]-ez),(p0[0]-ex,h0+.3,p0[1]-ez),(p1[0]-ex,h1+.3,p1[1]-ez),None,(90,200,255));cuenta['corona']+=1
fcaja((621.,108.6),(621.3,109.2),.35,14,61.5,(120,215,255));aro(616.8,108.2,73.6,2.4,(255,206,120),.35,10)
for k in range(9):aro(616.6+float(np.array([108.3,-62.7])[0]/125.1*2.6)+1.,107.6-62.7/125.1*2.6,30.3+k*3.6,2.36,(90,200,255) if k%2 else (240,245,250),.14,10)
for l in SU['pasajes']:
    (a0,b0),(a1,b1)=l.coords;dx,dz=a1-a0,b1-b0;L=np.hypot(dx,dz);dx/=L;dz/=L
    for d in(-3.3,3.3):
        for s in np.arange(2,L-3,5):x0,z0=a0+dx*s-dz*d,b0+dz*s+dx*d;x1,z1=x0+dx*3.4,z0+dz*3.4;ya,yb=suelo(x0,z0)+.3,suelo(x1,z1)+.3;e=-np.sign(d)*.04;fq((x0-dz*e,ya,z0+dx*e),(x1-dz*e,yb,z1+dx*e),(x1-dz*e,yb+.14,z1+dx*e),(x0-dz*e,ya+.14,z0+dx*e),None,(90,200,255));fq((x1-dz*e,yb,z1+dx*e),(x0-dz*e,ya,z0+dx*e),(x0-dz*e,ya+.14,z0+dx*e),(x1-dz*e,yb+.14,z1+dx*e),None,(90,200,255))
# 7. Pista de Atletismo con andariveles encendidos y senderos del parque con balizas
for f_ in capa('pistas'):
    if f_['properties']['sport']!='running':continue
    for p in polis(f_['geometry']):
        for g_ in [p.exterior]+list(p.interiors):
            for s in np.arange(0,g_.length,5):a,b=g_.interpolate(s),g_.interpolate(min(g_.length,s+4.9));ya,yb=suelo(a.x,a.y)+.22,suelo(b.x,b.y)+.22;nx,nz=-(b.y-a.y)/5*.12,(b.x-a.x)/5*.12;fq((a.x-nx,ya,a.y-nz),(b.x-nx,yb,b.y-nz),(b.x+nx,yb,b.y+nz),(a.x+nx,ya,a.y+nz),None,(70,255,190));fq((b.x-nx,yb,b.y-nz),(a.x-nx,ya,a.y-nz),(a.x+nx,ya,a.y+nz),(b.x+nx,yb,b.y+nz),None,(70,255,190))
bz=0
for f_ in capa('senderos'):
    l=LineString(loc(f_['geometry']['coordinates']))
    if f_['properties']['t']=='steps':continue
    for j,s in enumerate(np.arange(4,l.length,16)):
        p0,p1=l.interpolate(s),l.interpolate(min(l.length,s+.5));d=np.hypot(p1.x-p0.x,p1.y-p0.y) or 1;sg=1 if j%2 else -1;x,z=p0.x-(p1.y-p0.y)/d*1.9*sg,p0.y+(p1.x-p0.x)/d*1.9*sg
        if not SU['pas'].contains(Point(x,z)) or not PER.contains(Point(x,z)):continue
        y=suelo(x,z);sector(x,z);cubo(x,z,0,.16,.16,y,y+.85,2,hx('2b333a'));aro(x,z,y+.8,.14,NE[bz%2*4],.16,5);bz+=1
cuenta['balizas']=bz
HOL=[(-745,88,suelo(-745,88)+44,2),(508,172,58,1),(288,-43,suelo(288,-43)+26,0),(-548,68,suelo(-548,68)+42,3),(93,299,suelo(93,299)+30,1),(562,-157,112,2),(221,530,suelo(221,530)+28,0)]
print('capa 2127',dict(cuenta),'planos',len(FUT))
'''
open('futuro_tcr.py','w').write(f)
v=open('../pocitos/vida_poc.py').read();v=v[:v.index("# rambla: ida por")]+'''# manzanas elegidas solas: cada anillo es el borde de una cara de la red de calles, sin pisar a los demás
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
    if mal<2 and not any(LineString(o_).buffer(1.2).intersects(LineString(Q)) for o_ in RUT):RUT.append(Q)
print('anillos de tránsito',len(RUT),'largo',[len(q_) for q_ in RUT])
RUT=[[[round(float(x),1),round(float(z),1)] for x,z in Q[::3]] for Q in RUT];LIN=[]
'''+v[v.index("def tramo("):v.index("for l in Rb+[l for l")]+'''for f_ in capa('senderos'): # caminos del parque y de las plazas
    l=LineString(loc(f_['geometry']['coordinates']))
    if f_['properties']['t']=='steps' or l.length<14 or not l.intersects(PER):continue
    for s in np.arange(1,l.length-11,46):LIN+=tramo(l,s,min(l.length-1,s+42),.5 if int(s)%2 else -.5,.4)
LIN=[l for l in LIN if not any(k.intersects(LineString([l[:2],l[2:]])) for k in MUE)]
print('lineas de peatones',len(LIN));NOM=[]
for l,n in zip(ejes,nom):
    if n=='S/D':continue
    for s in np.arange(min(12,l.length/2),l.length,24):p_=l.interpolate(s);NOM.append([round(p_.x),round(p_.y),n])
NOM+=[[508,172,'ESTADIO CENTENARIO'],[480,140,'ESTADIO CENTENARIO'],[540,210,'ESTADIO CENTENARIO'],[-690,90,'TERMINAL TRES CRUCES'],[-640,77,'PLAZA DEL GENERAL RIVERA'],[-548,68,'PLAZA DE LA DEMOCRACIA'],[-555,485,'OBELISCO'],[-540,470,'OBELISCO'],[-600,249,'CRUZ DEL PAPA'],[93,299,'PISTA DE ATLETISMO'],[93,250,'PISTA DE ATLETISMO'],[93,345,'PISTA DE ATLETISMO'],[221,530,'VELÓDROMO MUNICIPAL'],[441,540,'PARQUE PALERMO'],[454,430,'PARQUE MÉNDEZ PIANA'],[288,-43,'LA CARRETA'],[286,-20,'LA CARRETA'],[560,-90,'HOSPITAL DE CLÍNICAS'],[600,-230,'HOSPITAL DE CLÍNICAS'],[768,-60,'FACULTAD DE ODONTOLOGÍA'],[-87,322,'FUENTE LUMINOSA'],[-330,385,'PARQUE BATLLE'],[276,-189,'GATTAMELATA']]+[[x,z,'PARQUE BATLLE'] for x in range(-20,360,55) for z in range(-60,260,55) if SU['pas'].contains(Point(x,z))]
# salidas: bulevar Artigas frente a la Terminal, y Ricaldoni junto al Estadio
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
T1=probar_('ARTIGAS',(-585,330),(-620,-180));T2=probar_('RICALDONI',(360,20),(470,335));TRA=T1+T2;SAL=[20,len(T1)+22];print('salidas',len(T1),len(T2),T1[20:22],T2[22:24])
'''
v=v.replace("    if l.length<28 or 'RBLA' in n:continue","    if l.length<28:continue").replace("RUT=[]\n","RUT=[];CALB=SU['cal'].buffer(.4)\n",1)
open('vida_tcr.py','w').write(v)
g=open('gen_tcr.py').read().replace("traj=TRA,","traj=TRA,sal=SAL,");open('gen_tcr.py','w').write(g)
h=open('hitos_tcr.py').read()
if 'TR_E' not in h:h=h.replace("    for g_ in (TR_.geoms if","    global TR_E;TR_E=TR_\n    for g_ in (TR_.geoms if").replace("def estadio():\n    global lod\n","def estadio():\n    global lod,TR_E\n").replace("    global TR_E;TR_E=TR_\n","    TR_E=TR_\n");open('hitos_tcr.py','w').write(h)

# Nicaragua entre Acevedo Díaz y Duvimioso Terra, casa por casa (nicaragua.py, nic_pinta.py)
g=open('gen_tcr.py').read()
def una(a,b):
    global g;assert g.count(a)==1,(g.count(a),a[:80]);g=g.replace(a,b)
una("circ=LineString([(p[0],p[2]) for p in TZ]","NIC_=open(AQ+'/nicaragua.py').read().split('#PARTE2');NAL=.17;exec(compile(NIC_[0],'nicaragua.py','exec'));ACE_=open(AQ+'/acevedo.py').read().split('#PARTE2');exec(compile(ACE_[0],'acevedo.py','exec'));GOE_=open(AQ+'/goes.py').read().split('#PARTE2');exec(compile(GOE_[0],'goes.py','exec'))\ncirc=LineString([(p[0],p[2]) for p in TZ]")
una("estadio();obelisco();plazas();anden()\n","estadio();obelisco();plazas();anden()\n")
una("exec(compile(open(os.path.join(NUC,'casas.py')).read(),'casas.py','exec'))","exec(compile(open(os.path.join(NUC,'casas.py')).read(),'casas.py','exec'));ARB=[];exec(compile(NIC_[1],'nicaragua.py','exec'));exec(compile(ACE_[1],'acevedo.py','exec'));exec(compile(GOE_[1],'goes.py','exec'))")
una("        if not PER.contains(p0):continue\n        sg=1","        if not PER.contains(p0) or NIC_Z.contains(p0):continue\n        sg=1")
una("lod=0;print('arboles',narb)","calle_nic();calle_ace();calle_goe()\nlod=0;print('arboles',narb)")
open('gen_tcr.py','w').write(g)
