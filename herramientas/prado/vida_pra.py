# Tránsito, peatones, nombres de calles, salida y bancos de niebla
from shapely.ops import polygonize
def suave(R,r=6.):
    g=LineString(R+[R[0]]);n=int(g.length);Q=np.array([g.interpolate(k*g.length/n).coords[0] for k in range(n)]);w=int(r);ker=np.hanning(2*w+3)[1:-1];ker/=ker.sum();E_=np.r_[Q[-w:],Q,Q[:w]];return np.stack([np.convolve(E_[:,k],ker,'valid') for k in(0,1)],1)
RUT=[]
# anillos: manzanas y sectores del parque que cierran las propias calles
CARA_=[f for f in polygonize(unary_union(ejes)) if 230<f.exterior.length<1900 and PER.contains(f.representative_point())]
def pr(f):b=par.intersection(f).area/f.area;return -(f.exterior.length*(1+1.5*b))
for f in sorted(CARA_,key=pr):
    if f.area/f.exterior.length<14:continue
    R=[tuple(c[:2]) for c in f.exterior.coords[:-1]];R=R if f.exterior.is_ccw else R[::-1];Q=suave(R,6);L=LineString(np.r_[Q,Q[:1]])
    if any(L.buffer(3).intersects(o) for o in RUT):continue
    mal=sum(muro(x,z,1.3) or not PER.contains(Point(x,z)) for x,z in Q)
    if mal>2 or len(RUT)>=56:continue
    RUT.append(L)
RUT=[[[round(float(x),1),round(float(z),1)] for x,z in list(L.coords)[:-1][::3]] for L in RUT];print('rutas',len(RUT),'largos',[len(r)*3 for r in RUT])
# anillo del viaducto: cruza por arriba y vuelve por la calle lateral; los que se le crucen salen
AN_=puente.anillo();lv=LineString(AN_+AN_[:1]);n_=len(RUT);RUT=[r for r in RUT if LineString(r+r[:1]).distance(lv)>4];RVIA=len(RUT);RUT.append([[round(float(x),1),round(float(z),1)] for x,z in AN_]);print('anillo del viaducto',round(lv.length),'m; anillos quitados',n_+1-len(RUT),'choca',[(round(x),round(z)) for x,z in AN_ if muro(x,z,1.2) and not any(np.hypot(x-r[1],z-r[2])<4 for r in PTE)])
LIN=[]
def _tramo(l,s0,s1,off,lib):
    r=[];ini=None
    for s in np.arange(s0,s1+.01,1):
        a,b=l.interpolate(max(0,s-.5)),l.interpolate(min(l.length,s+.5));dx,dz=b.x-a.x,b.y-a.y;n=np.hypot(dx,dz) or 1;p_=l.interpolate(s);x,z=p_.x-dz/n*off,p_.y+dx/n*off;ok=PER.buffer(-2).contains(Point(x,z)) and not muro(x,z,lib)
        if ok and ini is None:ini=ult=(s,x,z)
        if (not ok or s>s1-1) and ini is not None:
            if ult[0]-ini[0]>10:r.append([round(float(v),1) for v in(ini[1],ini[2],ult[1],ult[2])])
            ini=None
        if ok:ult=(s,x,z)
    return r
def tramo(l,a,b,*r):return _tramo(l,a,b,*r) if b-a>10 else []
for l,n in zip(ejes,nom):
    if l.length<28:continue
    for sd in(1,-1):
        a,b=l.interpolate(l.length/2-.5),l.interpolate(l.length/2+.5);dx,dz=b.x-a.x,b.y-a.y;o=[k for k in np.arange(2,16,.5) if SU['ace'].contains(Point(a.x-dz*sd*k,a.y+dx*sd*k))]
        if o:LIN+=tramo(l,7,l.length-7,sd*(np.mean(o)+.3),.45)
nv=len(LIN)
for n,l in senS:
    if l.length>22:
        for s in np.arange(2,l.length-14,60):LIN+=tramo(l,s,min(l.length-1,s+52),float(np.random.default_rng(int(s)).uniform(-.7,.7)),.6)
print('peatones: veredas',nv,'parque',len(LIN)-nv)
polis__=lambda g:list(g.geoms) if hasattr(g,'geoms') else [g]
TIN={'SDA S/D':'PARQUE DEL PRADO','CIRC INT SIN DENOM':'PARQUE DEL PRADO','S/D':'PARQUE DEL PRADO'};NOM=[]
for n,l in [(n,l) for n,l in zip(nom,ejes)]+senS:
    for s in np.arange(min(12,l.length/2),l.length,24):p_=l.interpolate(s);NOM.append([round(p_.x),round(p_.y),TIN.get(n,n)])
for s_ in TS['S']:
    for p_ in(s_['m'].centroid,*[s_['m'].centroid.buffer(24).exterior.interpolate(k/6,normalized=True) for k in range(6)]):NOM.append([round(p_.x),round(p_.y),{'rosedal':'TORRE ROSEDAL','miguelete':'TORRE MIGUELETE','invernadero':'TORRE INVERNADERO','monte':'TORRE MONTE'}[s_['n']]])
NOM+=[[456,-329,'ROSEDAL DEL PRADO'],[456,-290,'ROSEDAL DEL PRADO'],[430,-350,'ROSEDAL DEL PRADO'],[316,-826,'HOTEL DEL PRADO'],[300,-800,'HOTEL DEL PRADO'],[1170,-1043,'MUSEO BLANES'],[1026,-306,'JARDÍN BOTÁNICO'],[1000,-440,'JARDÍN BOTÁNICO'],[950,-300,'JARDÍN BOTÁNICO'],[611,-356,'PARQUE VIERA'],[100,-640,'RURAL DEL PRADO'],[50,-560,'RURAL DEL PRADO'],[20,-720,'RURAL DEL PRADO'],[-390,-243,'VIADUCTO DE AGRACIADA'],[-470,-314,'VIADUCTO DE AGRACIADA'],[-300,-165,'VIADUCTO DE AGRACIADA'],[-600,-440,'PASO MOLINO'],[-520,-300,'PASO MOLINO'],[380,-640,'LAGO DEL PRADO']]
for x,z in [p for g_ in polis__(SU['agua'].buffer(-6)) for p in g_.exterior.coords[::8]]:NOM.append([round(x),round(z),'ARROYO MIGUELETE'])
# salida: por Buschental hacia el norte, con el Rosedal a la izquierda y el Viera a la derecha
h_=LineString([(532,63),(535,-72),(536,-150),(542,-423),(544,-480),(545,-515),(530,-552),(507,-574),(451,-551),(370,-521),(277,-475),(131,-431),(99,-419),(10,-370),(-108,-265),(-195,-215),(-265,-187),(-290,-168),(-250,-104),(-163,-65)]);TRA=[[round(h_.interpolate(s).x+1.5,1),round(h_.interpolate(s).y,1)] for s in np.arange(0,h_.length,2)]
SAL=[40]
# niebla baja: sobre el arroyo y entre los árboles
rg=np.random.default_rng(11);NIEB=[];ag_=SU['agua']
for _ in range(26000):
    x,z=rg.uniform(-1100,1300),rg.uniform(-1200,800);p_=Point(x,z)
    if ag_.distance(p_)<14 and PER.contains(p_) and all(np.hypot(x-k[0],z-k[2])>19 for k in NIEB):NIEB.append([x,suelo(x,z)+1.4,z,float(rg.uniform(13,22))])
na_=len(NIEB);pi_=par.buffer(-14)
for _ in range(4000):
    x,z=rg.uniform(-300,1300),rg.uniform(-1000,130);p_=Point(x,z)
    if len(NIEB)-na_<130 and pi_.contains(p_) and PER.contains(p_) and tope(x,z)<.5 and all(np.hypot(x-k[0],z-k[2])>38 for k in NIEB):NIEB.append([x,suelo(x,z)+1.2,z,float(rg.uniform(14,26))])
print('niebla',na_,len(NIEB)-na_)
