# Capa 2127 de Parque Rodó: edificios comunes y avenidas. El parque y el faro quedan casi como son; el neón fuerte está en juegos.py.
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
AVE=('BV ESPAÑA','ARTIGAS','GONZALO RAMÍREZ','RAMBLA','21 DE SETIEMBRE','JACKSON','CONSTITUYENTE','MALDONADO')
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
# 5. tótems con pantalla en las esquinas de las avenidas
tot=[]
for l,n_ in zip(ejes,nom):
    if not any(k in n_ for k in AVE) or l.length<45:continue
    for s in(14.,l.length-14):
        p0,p1=l.interpolate(s-.5),l.interpolate(s+.5);dx,dz=p1.x-p0.x,p1.y-p0.y;sg=1 if rf.random()<.5 else -1;hit=next((o for o in np.arange(3,15,.25) if SU['ace'].contains(Point(p0.x-dz*sg*o,p0.y+dx*sg*o))),None)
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
# 6. filo tibio sobre el murete de la rambla y balizas bajas en los senderos del parque
for y0,y1,c_ in CERCOS:
    if len(c_)!=4 or abs(y1-y0-2.25)>.01:continue
    a,b=np.array(c_[0]),np.array(c_[1]);e=np.array(c_[2])
    if np.hypot(*(b-a))<np.hypot(*(e-b)):a,b=b,e
    if circ.distance(Point(*((a+b)/2)))<11 and alto_pista(Point(*((a+b)/2)))<y1+6:continue
    d=(b-a)/np.hypot(*(b-a));m0,m1=a+d*.3,b-d*.3;fq((m0[0],y1+.02,m0[1]),(m1[0],y1+.02,m1[1]),(m1[0],y1+.13,m1[1]),(m0[0],y1+.13,m0[1]),None,(255,186,104));fq((m1[0],y1+.02,m1[1]),(m0[0],y1+.02,m0[1]),(m0[0],y1+.13,m0[1]),(m1[0],y1+.13,m1[1]),None,(255,186,104));cuenta['rambla']+=1
bz=0
for f_ in capa('senderos'):
    l=LineString(loc(f_['geometry']['coordinates']))
    if f_['properties']['t']=='steps':continue
    for j,s in enumerate(np.arange(4,l.length,24)):
        p0,p1=l.interpolate(s),l.interpolate(min(l.length,s+.5));d=np.hypot(p1.x-p0.x,p1.y-p0.y) or 1;sg=1 if j%2 else -1;x,z=p0.x-(p1.y-p0.y)/d*1.9*sg,p0.y+(p1.x-p0.x)/d*1.9*sg
        if not SU['pas'].contains(Point(x,z)) or not PER.contains(Point(x,z)) or SU['cal'].distance(Point(x,z))<1:continue
        y=suelo(x,z);sector(x,z);cubo(x,z,0,.16,.16,y,y+.85,2,hx('3a342c'));aro(x,z,y+.8,.14,(255,206,130),.16,5);bz+=1
cuenta['balizas']=bz
HOL=[(-100,-850,suelo(-100,-850)+36,1),(-500,-980,suelo(-500,-980)+44,3),(-40,-658,suelo(-40,-658)+34,0)]
print('capa 2127',dict(cuenta),'planos',len(FUT))
