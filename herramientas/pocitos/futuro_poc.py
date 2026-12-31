# Capa 2127 de Pocitos y Buceo. Se suma a edificios comunes: los emblemáticos quedan intactos (salvo los puentes del World Trade Center).
from shapely import maximum_inscribed_circle
NE=[(41,200,255),(255,79,160),(255,200,61),(140,110,255),(70,255,190)];rf=np.random.default_rng(212700);PC=hx('59646e');cuenta=collections.Counter()
def despejado(x,z,y,r=0): # nada cerca de la pista de carreras
    pt=Point(x,z);return circ.distance(pt)>12.5+r or y<alto_pista(pt)-6
def fcaja(p0,p1,w,y0,y1,col): # barra encendida entre dos puntos del plano
    dx,dz=p1[0]-p0[0],p1[1]-p0[1];m=np.hypot(dx,dz) or 1;nx,nz=-dz/m*w/2,dx/m*w/2
    A=(p0[0]+nx,p0[1]+nz);B=(p1[0]+nx,p1[1]+nz);C_=(p1[0]-nx,p1[1]-nz);D_=(p0[0]-nx,p0[1]-nz)
    for a,b in((A,B),(C_,D_)):fq((a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1]),None,col)
    fq((A[0],y1,A[1]),(B[0],y1,B[1]),(C_[0],y1,C_[1]),(D_[0],y1,D_[1]),None,col)
def aro(x,z,y,r,col,h=.16,N=12,w=0):
    for k in range(N):
        a,b=2*np.pi*k/N,2*np.pi*(k+1)/N;fq((x+r*np.cos(b),y,z+r*np.sin(b)),(x+r*np.cos(a),y,z+r*np.sin(a)),(x+r*np.cos(a),y+h,z+r*np.sin(a)),(x+r*np.cos(b),y+h,z+r*np.sin(b)),None,col)
        if w:fq((x+r*np.cos(a),y+h,z+r*np.sin(a)),(x+r*np.cos(b),y+h,z+r*np.sin(b)),(x+(r-w)*np.cos(b),y+h,z+(r-w)*np.sin(b)),(x+(r-w)*np.cos(a),y+h,z+(r-w)*np.sin(a)),None,col)
def en(C,x0,x1,y0,y1,n,u,col):fq(C.p(x0,y0,n),C.p(x1,y0,n),C.p(x1,y1,n),C.p(x0,y1,n),u,col)
def afiche(k):c,r=k%4,k//4;e=.002;return((c/4+e,(r+1)*.1875-e),((c+1)/4-e,(r+1)*.1875-e),((c+1)/4-e,r*.1875+e),(c/4+e,r*.1875+e))
def tira(k):c,r=k%4,k//4;a=.565+r*.0457;return((c/4+.004,a+.044),((c+1)/4-.004,a+.044),((c+1)/4-.004,a+.002),(c/4+.004,a+.002))
def sector(x,z):
    global sec;sec='0v%d_%d'%(int(x//130),int(z//170))
# 1. murales de luz en medianeras ciegas, bien separados
puestos=[]
for a,b,yb,y1,i in sorted(MEDI,key=lambda m:-(m[3]-m[2])*min(16,np.hypot(m[0][0]-m[1][0],m[0][1]-m[1][1]))):
    C=Cara(a,b);x,_,z=C.p(C.L/2,0,.5);w=min(C.L*.82,15);h=w*.75
    if y1-yb<h+2 or w<6.5 or len(puestos)>=64 or any(np.hypot(x-u,z-v)<75 for u,v in puestos) or not PER.contains(Point(x,z)) or not despejado(x,z,y1,3):continue
    ray=LineString([C.p(C.L/2,0,1)[::2],C.p(C.L/2,0,26)[::2]])
    if any(W[I[j]][1]>y1-h*.7 and I[j]!=i for j in tr.query(ray,predicate='intersects')):continue
    puestos.append((x,z));y=y1-1.2-h;m=C.L/2;c=NE[rf.integers(5)];en(C,m-w/2,m+w/2,y,y+h,.34,afiche(int(rf.integers(12))),(255,)*3);cuenta['murales']+=1
    for x0,x1,ya,yc in((m-w/2-.3,m+w/2+.3,y-.3,y-.08),(m-w/2-.3,m+w/2+.3,y+h+.08,y+h+.3),(m-w/2-.3,m-w/2-.08,y-.3,y+h+.3),(m+w/2+.08,m+w/2+.3,y-.3,y+h+.3)):en(C,x0,x1,ya,yc,.38,None,c)
# 2. cornisas y aristas encendidas en frentes de avenida
AVE=('26 DE MARZO','ESPAÑA','AV BRASIL','RBLA','HERRERA','BENITO BLANCO','GABRIEL A','ELLAURI','BONAVITA','21 DE SET','CHUCARRO','MASINI')
for a,b,ys,y1,calle,i in [FREN[k] for k in rf.permutation(len(FREN))]:
    C=Cara(a,b);h=y1-ys;x,_,z=C.p(C.L/2,0,.3);av=any(k in calle for k in AVE)
    if C.L<6 or h<13 or not despejado(x,z,y1,1):continue
    c=int(rf.integers(5))
    if len(CORN)<330 and rf.random()<(.42 if av else .1):CORN.append((*C.p(0,y1+.12,.26),*C.p(C.L,y1+.12,.26),c));cuenta['cornisas']+=1
    if av and h>19 and rf.random()<.3:
        for s_ in((.25,) if rf.random()<.5 else (.25,C.L-.25)):en(C,s_-.09,s_+.09,ys+4.2,y1-.2,.3,None,osc(NE[c],.9));cuenta['aristas']+=1
# 3. azoteas: módulos, jardines bajo cúpula, mástiles, molinos y plataformas de aerotaxi
azot=[]
for j_ in rf.permutation(len(I)):
    i=I[j_];g,t=cuer[i]
    if g in H_ or ED[g]['zona']!='B':continue
    p=P[i];y=W[i][1];h=y-ED[g]['su']
    if h<17 or p.area<110:continue
    if any(I[k]!=i and W[I[k]][1]>y+.2 for k in tr.query(p.buffer(-.5),predicate='intersects')):continue
    r0=maximum_inscribed_circle(p,.3);x,z=r0.coords[0];R_=r0.length
    if R_<3.4:continue
    if any(np.hypot(x-u,z-v)<34 for u,v in azot) or not despejado(x,z,y+14,R_) or len(azot)>=150:continue
    azot.append((x,z));sector(x,z);co=list(p.minimum_rotated_rectangle.exterior.coords);an=np.arctan2(co[1][1]-co[0][1],co[1][0]-co[0][0]);c=NE[rf.integers(5)];u=rf.random()
    if R_>5.6 and u<.6: # plataforma de aerotaxi
        r=min(R_-.4,8.5);yp=y+2.6;cuenta['plataformas']+=1
        for lod in(0,1):rev(x,z,[(r*.4,y),(r*.55,yp-.5),(r,yp-.25),(r,yp),(.05,yp+.01)],PC,16 if lod==0 else 8,41)
        lod=0;aro(x,z,yp-.02,r+.05,c,.2,16,.35);aro(x,z,yp-.12,r*.55,(235,240,245),.14,14,.18)
        for d in(-1,1):fcaja((x+np.cos(an)*r*.3-np.sin(an)*r*.17*d,z+np.sin(an)*r*.3+np.cos(an)*r*.17*d),(x-np.cos(an)*r*.3-np.sin(an)*r*.17*d,z-np.sin(an)*r*.3+np.cos(an)*r*.17*d),.3,yp,yp+.03,(235,240,245))
        fcaja((x-np.sin(an)*r*.17,z+np.cos(an)*r*.17),(x+np.sin(an)*r*.17,z-np.cos(an)*r*.17),.3,yp,yp+.03,(235,240,245))
    elif u<.5: # módulo habitable colgado de la azotea
        l=min(R_*1.5,8);cuenta['modulos']+=1
        for lod in(0,1):
            cubo(x,z,an,l,l*.6,y+.7,y+3.7,41,hx('8b98a2'),2,PC);cubo(x+np.cos(an)*l*.12,z+np.sin(an)*l*.12,an,l*.55,l*.44,y+3.7,y+6.1,58,(170,200,215),2,PC)
        lod=0
        for e_ in(-1,1):fcaja((x-np.cos(an)*l/2-np.sin(an)*(l*.3+.04)*e_,z-np.sin(an)*l/2+np.cos(an)*(l*.3+.04)*e_),(x+np.cos(an)*l/2-np.sin(an)*(l*.3+.04)*e_,z+np.sin(an)*l/2+np.cos(an)*(l*.3+.04)*e_),.12,y+.62,y+.78,c)
        for sx in(-1,1):
            for sz in(-1,1):cubo(x+np.cos(an)*l*.4*sx-np.sin(an)*l*.22*sz,z+np.sin(an)*l*.4*sx+np.cos(an)*l*.22*sz,an,.25,.25,y,y+.7,2,PC)
    elif u<.68: # jardín bajo cúpula de vidrio
        r=min(R_*.8,4.6);cuenta['cupulas']+=1
        for lod in(0,1):rev(x,z,[(r,y),(r,y+.7)],PC,14 if lod==0 else 8,41);rev(x,z,[(r*.97,y+.7),(r*.8,y+.7+r*.5),(r*.45,y+.7+r*.8),(.05,y+.7+r*.9)],(190,225,220),14 if lod==0 else 8,58)
        lod=0;aro(x,z,y+.68,r+.05,c,.14,14)
    elif u<.86: # mástil de enlace con anillos
        H_m=float(rf.uniform(9,15));cuenta['mastiles']+=1
        for lod in(0,1):rev(x,z,[(.4,y),(.22,y+H_m*.5),(.08,y+H_m)],hx('7d8890'),6)
        lod=0
        for k,r in((.45,1.3),(.62,1.0),(.78,.7)):aro(x,z,y+H_m*k,r,c,.12,10,.12)
        fcaja((x-.12,z),(x+.12,z),.24,y+H_m,y+H_m+.3,(255,70,80))
    else: # molino de eje vertical
        H_m=float(rf.uniform(6,8));cuenta['molinos']+=1
        for lod in(0,1):
            rev(x,z,[(.18,y),(.12,y+H_m)],hx('c9d2d6'),6)
            for k in range(3):
                n_=6 if lod==0 else 3
                for f in range(n_):
                    A_=lambda t:(x+1.5*np.cos(2.094*k+t*2.1)*np.sin(np.pi*(.15+.7*t)),y+1.4+(H_m-1.6)*t,z+1.5*np.sin(2.094*k+t*2.1)*np.sin(np.pi*(.15+.7*t)));a,b=A_(f/n_),A_((f+1)/n_);q((a[0],a[1],a[2]),(a[0]*.75+x*.25,a[1],a[2]*.75+z*.25),(b[0]*.75+x*.25,b[1],b[2]*.75+z*.25),(b[0],b[1],b[2]),2,(226,233,236))
        lod=0;aro(x,z,y+H_m-.1,.3,c,.14,8)
# 4. la rambla: línea de luz en el cordón del paseo y anillos en las palmeras
rl=SU['ram'];s_t=0
for l,n_ in zip(ejes,nom):
    if 'RBLA' not in n_:continue
    for sg in(1,-1):
        ant=None
        for s in np.arange(2,l.length-1,4.):
            p0,p1=l.interpolate(s-.5),l.interpolate(s+.5);dx,dz=p1.x-p0.x,p1.y-p0.y;hit=next((o for o in np.arange(3,14,.25) if rl.contains(Point(p0.x-dz*sg*o,p0.y+dx*sg*o))),None);k=None
            if hit is not None:
                k=(p0.x-dz*sg*(hit+.25),p0.y+dx*sg*(hit+.25))
                if not PER.contains(Point(k)):k=None
            if k and ant and np.hypot(k[0]-ant[0],k[1]-ant[1])<5.5 and int(s/4)%4:
                t=.5+.5*np.sin((k[0]-k[1])/260);c=tuple(int(NE[0][j]*(1-t)+NE[1][j]*t) for j in range(3));ya,yb=suelo(*ant)+.17,suelo(*k)+.17;ex,ez=-dz*.09,dx*.09;fq((ant[0]-ex,ya,ant[1]-ez),(k[0]-ex,yb,k[1]-ez),(k[0]+ex,yb,k[1]+ez),(ant[0]+ex,ya,ant[1]+ez),None,c);cuenta['luz rambla']+=1
            ant=k
for k,(x,z,h) in enumerate(SU['pal']):
    if muro(x,z,1.5) or h<4:continue
    y=suelo(x,z)
    if despejado(x,z,y+4) :aro(x,z,y+2.3,.36,NE[k%2],.13,7);cuenta['palmeras']+=1
# 5. tótems con pantalla en las esquinas de las avenidas
tot=[]
for l,n_ in zip(ejes,nom):
    if not any(k in n_ for k in AVE) or l.length<45:continue
    for s in(14.,l.length-14):
        p0,p1=l.interpolate(s-.5),l.interpolate(s+.5);dx,dz=p1.x-p0.x,p1.y-p0.y;sg=1 if rf.random()<.5 else -1;hit=next((o for o in np.arange(3,15,.25) if SU['ace'].contains(Point(p0.x-dz*sg*o,p0.y+dx*sg*o)) or rl.contains(Point(p0.x-dz*sg*o,p0.y+dx*sg*o))),None)
        if hit is None:continue
        x,z=p0.x-dz*sg*(hit+.55),p0.y+dx*sg*(hit+.55)
        if muro(x,z,1.2) or not PER.contains(Point(x,z)) or any(np.hypot(x-a,z-b)<70 for a,b in tot):continue
        tot.append((x,z));y=suelo(x,z)+.1;sector(x,z);an=np.arctan2(dz,dx)
        for lod in(0,1):cubo(x,z,an,.22,1.15,y,y+3.1,2,hx('232b33'))
        lod=0;k=int(rf.integers(12));c=NE[rf.integers(5)]
        for d in(-1,1):
            nx,nz=dx*.13*d,dz*.13*d;ax,az=-dz*.52*d,dx*.52*d;v=[(x+nx-ax,z+nz-az),(x+nx+ax,z+nz+az)]
            fq((v[1][0],y+1.45,v[1][1]),(v[0][0],y+1.45,v[0][1]),(v[0][0],y+2.23,v[0][1]),(v[1][0],y+2.23,v[1][1]),afiche(k),(255,)*3);fq((v[1][0],y+2.5,v[1][1]),(v[0][0],y+2.5,v[0][1]),(v[0][0],y+2.7,v[0][1]),(v[1][0],y+2.7,v[1][1]),tira(k),(255,)*3);fq((v[1][0],y+.3,v[1][1]),(v[0][0],y+.3,v[0][1]),(v[0][0],y+.38,v[0][1]),(v[1][0],y+.38,v[1][1]),None,c)
cuenta['totems']=len(tot)
# 6. puentes de vidrio entre las torres del World Trade Center
def puente(g0,c0,g1,c1,y,c):
    """tubo de vidrio con costillas encendidas; empieza y termina en la fachada"""
    global lod
    l=LineString([c0,c1])
    for g in(g0,g1):l=l.difference(cuad(max((r for _,r in grandes(g)),key=lambda k:-k.distance(l) if k.contains(Point(c0 if g==g0 else c1)) else -1e9)) if g in(185777486,185777500) else OR[g][1])
    l=max(l.geoms,key=lambda k:k.length) if hasattr(l,'geoms') else l;a,b=l.coords[0],l.coords[-1];L=l.length+1.2;x,z=l.centroid.x,l.centroid.y;an=np.arctan2(b[1]-a[1],b[0]-a[0]);k,s=np.cos(an),np.sin(an);y+=1.6;sector(x,z)
    for lod in(0,1):
        cubo(x,z,an,L,3.8,y-.35,y,41,hx('aeb8be'))
        n=max(1,round(L/3.2)) if lod==0 else 3
        for i in range(n):t=(i+.5)/n-.5;cubo(x+k*L*t,z+s*L*t,an,L/n,3.4,y,y+3.1,58,(176,212,228),2,hx('aeb8be'))
    lod=0
    for d in(-1,1):
        for yy in(y-.2,y+3.1):fcaja((x-k*L/2-s*1.93*d,z-s*L/2+k*1.93*d),(x+k*L/2-s*1.93*d,z+s*L/2+k*1.93*d),.12,yy,yy+.14,c)
    for d in(-1,1):fcaja((x-k*L/2-s*1.76*d,z-s*L/2+k*1.76*d),(x+k*L/2-s*1.76*d,z+s*L/2+k*1.76*d),.06,y+.9,y+1.7,(255,214,150))
    for i in range(int(L//9)+1):
        t=(i+.5)/(int(L//9)+1)-.5;px,pz=x+k*L*t,z+s*L*t
        for d in(-1,1):fcaja((px-k*.1-s*1.95*d,pz-s*.1+k*1.95*d),(px+k*.1-s*1.95*d,pz+s*.1+k*1.95*d),.14,y,y+3.1,c)
    cuenta['puentes']+=1
puente(185777486,(1421,-1493),185777502,(1509,-1481),46,NE[0]);puente(185777502,(1509,-1481),185777505,(1516,-1559),62,NE[1]);puente(185777486,(1375,-1480),185777500,(1404,-1407),38,NE[3])
# 7. Puertito: plataformas flotantes, boyas y muelles con borde de luz
ag=-COTA+.25;tie=SU['tierra']
for x,z,r,c in((1812,-1128,11,0),(1842,-1192,8,1),(1902,-1236,9,4)):
    if tie.distance(Point(x,z))<r+3:print('plataforma en tierra',x,z);continue
    sector(x,z);cuenta['flotantes']+=1
    for lod in(0,1):
        N=8;rev(x,z,[(r*.8,ag-.6),(r,ag+.4),(r,ag+.9),(.05,ag+.92)],hx('6d7a84'),N,41);rev(x,z,[(r*.42,ag+.9),(r*.42,ag+2.2)],hx('dfe6e8'),12,2);rev(x,z,[(r*.42,ag+2.2),(r*.36,ag+2.2+r*.2),(r*.2,ag+2.2+r*.33),(.05,ag+2.2+r*.37)],(180,222,226),12,58)
    lod=0;aro(x,z,ag+.86,r+.04,NE[c],.2,8,.3);aro(x,z,ag+2.1,r*.43,NE[(c+1)%5],.14,12);aro(x,z,ag+1.2,r*.425,(255,206,140),.6,12)
    for k in range(4):
        a=k*np.pi/2+.4;px,pz=x+np.cos(a)*(r+7),z+np.sin(a)*(r+7)
        if tie.distance(Point(px,pz))>2:rev(px,pz,[(.5,ag-.3),(.5,ag+.5),(.12,ag+.8),(.1,ag+1.8)],hx('e8ecec'),6);aro(px,pz,ag+1.7,.22,NE[c],.3,6)
for m in PUERTO['muelles']:
    if not 1850<np.mean([k[0] for k in m])<2030:continue
    m=cuad(Polygon(m));Z_=sorted(cara_s(m),key=lambda k:-k.L)[:1]
    for C in Z_:
        w=m.area/C.L/2
        for d in(-1.16,1.16):a,b=C.p(1,0,-w+d),C.p(C.L-1,0,-w+d);fcaja(a[::2],b[::2],.08,ag+.95,ag+1.0,NE[0])
HOL=[(1206,-718,suelo(1206,-718)+30,2),(425,150,suelo(425,150)+30,0),(1420,-1690,suelo(1420,-1690)+50,1),(1812,-1128,ag+26,3),(1676,-1336,suelo(1676,-1336)+30,2),(176,-99,suelo(176,-99)+44,1),(1534,-900,suelo(1534,-900)+36,0)]
exec(compile(open(AQ+'/torres_viste.py').read(),'torres_viste.py','exec'))
print('capa 2127',dict(cuenta),'planos',len(FUT))
