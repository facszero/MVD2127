# Capa 2127 del Prado: discreta en el parque y fuerte en Paso Molino. Los edificios importantes quedan intactos.
rn=np.random.default_rng(2127)
def fq(a,b,c,e,u,col):FUT.append(((a,b,c,e),u,col))
_LI=PER.buffer(300).exterior
for x,z,h,r in [(*_LI.interpolate((k+.35)/15,normalized=True).coords[0],float(rn.uniform(92,134)),float(rn.uniform(11,14.5))) for k in range(15)]:
    y=suelo(x,z)-1;k=rn.integers(4);n=rn.integers(5,8);a0=rn.random();u0=.5+k*.125;yy=y;cN=[(60,230,255),(255,80,160),(255,180,60)][k%3]
    for f,al in((1,.55),(.82,.3),(.6,.15)):
        y2=yy+h*al;Q=[(x+r*f*np.cos(a0+2*np.pi*j/n),z+r*f*np.sin(a0+2*np.pi*j/n)) for j in range(n)]
        for j in range(n):
            A,B_=Q[(j+1)%n],Q[j];m=max(1,round((y2-yy)/16))
            for s_ in range(m):ya,yb=yy+(y2-yy)*s_/m,yy+(y2-yy)*(s_+1)/m;fq((A[0],ya,A[1]),(B_[0],ya,B_[1]),(B_[0],yb,B_[1]),(A[0],yb,A[1]),((u0+.004,.846),(u0+.121,.846),(u0+.121,.708),(u0+.004,.708)),(255,)*3)
            fq((A[0],y2,A[1]),(B_[0],y2,B_[1]),(x,y2+.5,z),(x,y2+.5,z),None,(24,34,52));fq((A[0],y2,A[1]),(B_[0],y2,B_[1]),(B_[0],y2+.7,B_[1]),(A[0],y2+.7,A[1]),None,cN)
        yy=y2
    fq((x-.3,yy,z),(x+.3,yy,z),(x+.05,yy+16,z),(x-.05,yy+16,z),None,(255,70,80))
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
    if y1-yb<h+2 or w<6. or len(puestos)>=64 or any(np.hypot(x-u,z-v)<75 for u,v in puestos) or not PER.contains(Point(x,z)) or not despejado(x,z,y1,3):continue
    ray=LineString([C.p(C.L/2,0,1)[::2],C.p(C.L/2,0,26)[::2]])
    if any(W[I[j]][1]>y1-h*.7 and I[j]!=i for j in tr.query(ray,predicate='intersects')):continue
    puestos.append((x,z));y=y1-1.2-h;m=C.L/2;c=NE[rf.integers(5)];en(C,m-w/2,m+w/2,y,y+h,.34,afiche(int(rf.integers(12))),(255,)*3);cuenta['murales']+=1
    for x0,x1,ya,yc in((m-w/2-.3,m+w/2+.3,y-.3,y-.08),(m-w/2-.3,m+w/2+.3,y+h+.08,y+h+.3),(m-w/2-.3,m-w/2-.08,y-.3,y+h+.3),(m+w/2+.08,m+w/2+.3,y-.3,y+h+.3)):en(C,x0,x1,ya,yc,.38,None,c)
# 2. cornisas y aristas encendidas en frentes de avenida
AVE=('AGRACIADA','MILLAN','19 DE ABRIL','BV ');_=('26 DE MARZO','ESPAÑA','AV BRASIL','RBLA','HERRERA','BENITO BLANCO','GABRIEL A','ELLAURI','BONAVITA','21 DE SET','CHUCARRO','MASINI')
for a,b,ys,y1,calle,i in [FREN[k] for k in rf.permutation(len(FREN))]:
    C=Cara(a,b);h=y1-ys;x,_,z=C.p(C.L/2,0,.3);av=any(k in calle for k in AVE)
    if C.L<5 or h<(4.6 if 'AGRACIADA' in calle else 9) or not despejado(x,z,y1,1):continue
    c=int(rf.integers(5))
    if len(CORN)<460 and rf.random()<(.8 if av else .1):CORN.append((*C.p(0,y1+.12,.26),*C.p(C.L,y1+.12,.26),c));cuenta['cornisas']+=1
    if av and h>5.5 and rf.random()<.45:
        for s_ in((.25,) if rf.random()<.5 else (.25,C.L-.25)):en(C,s_-.09,s_+.09,ys+3.4,y1-.2,.3,None,osc(NE[c],.9));cuenta['aristas']+=1
# 3. azoteas: módulos, jardines bajo cúpula, mástiles, molinos y plataformas de aerotaxi
azot=[]
for j_ in rf.permutation(len(I)):
    i=I[j_];g,t=cuer[i]
    if  ED[g]['zona']!='B':continue
    p=P[i];y=W[i][1];h=y-ED[g]['su']
    if h<8.5 or p.area<110:continue
    if any(I[k]!=i and W[I[k]][1]>y+.2 for k in tr.query(p.buffer(-.5),predicate='intersects')):continue
    r0=maximum_inscribed_circle(p,.3);x,z=r0.coords[0];R_=r0.length
    if R_<3.4:continue
    if any(np.hypot(x-u,z-v)<70 for u,v in azot) or not despejado(x,z,y+14,R_) or len(azot)>=90:continue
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
        p0,p1=l.interpolate(s-.5),l.interpolate(s+.5);dx,dz=p1.x-p0.x,p1.y-p0.y;sg=1 if rf.random()<.5 else -1;hit=next((o for o in np.arange(3,15,.25) if SU['ace'].contains(Point(p0.x-dz*sg*o,p0.y+dx*sg*o)) or False),None)
        if hit is None:continue
        x,z=p0.x-dz*sg*(hit+.55),p0.y+dx*sg*(hit+.55)
        if muro(x,z,1.2) or not PER.contains(Point(x,z)) or any(np.hypot(x-a,z-b)<62 for a,b in tot):continue
        tot.append((x,z));y=suelo(x,z)+.1;sector(x,z);an=np.arctan2(dz,dx)
        for lod in(0,1):cubo(x,z,an,.22,1.15,y,y+3.1,2,hx('232b33'))
        lod=0;k=int(rf.integers(12));c=NE[rf.integers(5)]
        for d in(-1,1):
            nx,nz=dx*.13*d,dz*.13*d;ax,az=-dz*.52*d,dx*.52*d;v=[(x+nx-ax,z+nz-az),(x+nx+ax,z+nz+az)]
            fq((v[1][0],y+1.45,v[1][1]),(v[0][0],y+1.45,v[0][1]),(v[0][0],y+2.23,v[0][1]),(v[1][0],y+2.23,v[1][1]),afiche(k),(255,)*3);fq((v[1][0],y+2.5,v[1][1]),(v[0][0],y+2.5,v[0][1]),(v[0][0],y+2.7,v[0][1]),(v[1][0],y+2.7,v[1][1]),tira(k),(255,)*3);fq((v[1][0],y+.3,v[1][1]),(v[0][0],y+.3,v[0][1]),(v[0][0],y+.38,v[0][1]),(v[1][0],y+.38,v[1][1]),None,c)
cuenta['totems']=len(tot)

# viaducto: doble línea de luz en los bordes del tablero y anillos en las pilas
from viaducto import VIA
VT=pickle.load(open(AQ+'/viaducto.pkl','rb'));vs=np.arange(len(VT))*6.;vy=np.array([v[2] for v in VT])
for d,c in((6.9,NE[0]),(-6.9,NE[1])):
    ant=None
    for s in np.arange(4,VIA.length-3,4.):
        p0,p1=VIA.interpolate(s-.5),VIA.interpolate(s+.5);dx,dz=p1.x-p0.x,p1.y-p0.y;k=(p0.x-dz*d,float(np.interp(s,vs,vy)),p0.y+dx*d)
        if ant and int(s/4)%5:fq((ant[0],ant[1]-.55,ant[2]),(k[0],k[1]-.55,k[2]),(k[0],k[1]-.3,k[2]),(ant[0],ant[1]-.3,ant[2]),None,c);cuenta['luz viaducto']+=1
        ant=k
# Miguelete: hilo de luz en las dos orillas, a ras del agua
from shapely.geometry import LinearRing
for g_ in (SU['agua'].geoms if hasattr(SU['agua'],'geoms') else [SU['agua']]):
    l=LineString(g_.exterior.coords);ant=None
    for s in np.arange(0,l.length,4.):
        p0=l.interpolate(s);ok=PER.contains(p0) and not SU['cal'].buffer(4).contains(p0);k=(p0.x,suelo(p0.x,p0.y)+.35,p0.y) if ok else None
        if k and ant and int(s/4)%3 and np.hypot(k[0]-ant[0],k[2]-ant[2])<5:t=.5+.5*np.sin((k[0]-k[2])/210);c=tuple(int((NE[4][j]*(1-t)+NE[0][j]*t)*.8) for j in range(3));fq((ant[0],ant[1],ant[2]),(k[0],k[1],k[2]),(k[0],k[1]+.13,k[2]),(ant[0],ant[1]+.13,ant[2]),None,c);cuenta['luz arroyo']+=1
        ant=k
# puentes: baranda encendida
for a_,u,n,w0,w1,L_,yb in PUEN:
    for w,c in((w0,NE[0]),(w1,NE[1])):
        p0,p1=a_+n*w,a_+u*L_+n*w;fq((p0[0],yb[0]+1.14,p0[1]),(p1[0],yb[1]+1.14,p1[1]),(p1[0],yb[1]+1.24,p1[1]),(p0[0],yb[0]+1.24,p0[1]),None,c);cuenta['puentes']+=1
# anillo fino en los troncos grandes que bordean las avenidas del parque
na=0
for (x,z) in [k for v in ARB.values() for k in v]:
    d=te.query(Point(x,z),predicate='dwithin',distance=9)
    if not len(d) or not par.buffer(14).contains(Point(x,z)) or not any('BUSCHENTAL' in nom[j] or 'FERREIRA' in nom[j] or 'AGUSTINI' in nom[j] or 'MISTRAL' in nom[j] for j in d):continue
    aro(x,z,suelo(x,z)+1.7,.42,NE[(4,0)[na%2]],.1,7);na+=1
cuenta['troncos']=na
# faroles flotantes sobre el lago y el arroyo
for x,z in((345,-650),(362,-642),(380,-652),(560,-497),(640,-497),(420,-498),(220,-400),(60,-370),(-70,-240),(-130,-120)):
    if SU['agua'].contains(Point(x,z)):
        y=suelo(x,z)+3.6;aro(x,z,y,.8,(255,206,140),.35,10);aro(x,z,y-.25,1.15,NE[4],.1,12,.12);cuenta['faroles flotantes']+=1
# Parque Viera tal como es, sin capa 2127: sólo público en las tribunas (la carrera pasa por adentro)
def en_viera():
    global sec,lod
    rv=np.random.default_rng(1902);ROP=[(238,238,234),(28,28,32),(238,238,234),(30,30,34),(196,52,48),(72,130,190),(214,170,60),(120,126,132),(84,112,84)];PIE=[(226,180,148),(198,148,112),(146,100,74)]
    GR=[((645,664),(-401,-307),(-1,0),1.5,7.9),((570.5,576),(-401,-307),(1,0),1.1,2.3),((579,645),(-425,-413),(0,1),1.,7.9),((577,644),(-295.5,-288.5),(0,-1),1.2,3.6)] # tramo x, tramo z, hacia dónde miran, alturas
    for (x0,x1),(z0,z1),(nx,nz),h0,h1 in GR:
        for x in np.arange(x0,x1,.85 if nx else .72):
            for z in np.arange(z0,z1,.72 if nx else .85):
                h=tope(x,z)
                if not h0<=h<=h1 or rv.random()>.5+.16*np.sin(x*.21+z*.17) or abs(tope(x-nx*.5,z-nz*.5)-h)>1.1 or abs(tope(x+nx*.5,z+nz*.5)-h)>1.1:continue
                y=suelo(x,z)+h-.06;a=1.28+rv.uniform(-.14,.12);px,pz=x+rv.uniform(-.1,.1),z+rv.uniform(-.1,.1);rx,rz=nz,-nx;C1=osc(ROP[rv.integers(9)],rv.uniform(.8,1.05));C2=osc(PIE[rv.integers(3)],rv.uniform(.85,1.05));sec='0v%d_%d'%(int(px//130),int(pz//170));cuenta['publico']+=1
                for lod in(0,1):
                    if lod and rv.random()<.5:continue
                    for s_ in(1,-1):
                        w=.23*s_;q((px-rx*w,y,pz-rz*w),(px+rx*w,y,pz+rz*w),(px+rx*w*.9,y+a,pz+rz*w*.9),(px-rx*w*.9,y+a,pz-rz*w*.9),2,C1);w=.12*s_
                        q((px-rx*w,y+a,pz-rz*w),(px+rx*w,y+a,pz+rz*w),(px+rx*w,y+a+.27,pz+rz*w),(px-rx*w,y+a+.27,pz-rz*w),2,C2)
                lod=0
en_viera();lod=0
def focos_viera(): # los focos del estadio, encendidos
    global sec,lod
    T_=HZ['TOP'];R,rx,rz=HZ['ras'] # focos: el cabezal de cada torre, medido en el modelo
    for cx,cz in((574,-404),(648,-402),(571,-310),(648,-309)):
        i0,j0=int((cx-7-rx)/R),int((cz-7-rz)/R);S_=T_[j0:j0+28,i0:i0+28];j,i=np.where(S_>19)
        if not len(j):print('sin foco',cx,cz,S_.max());continue
        x,z=rx+(i0+i.mean()+.5)*R,rz+(j0+j.mean()+.5)*R;yt=suelo(x,z)+S_.max();d=np.array([611-x,-353-z]);d/=np.hypot(*d);e=np.array([-d[1],d[0]]);print('foco',round(x,1),round(z,1),round(yt,1))
        for f_ in range(2):
            for c_ in range(4):
                o=(c_-1.5)*1.05;k=np.array([x,z])+d*1.15+e*o;y=yt-.35-f_*.95;r=e*.42
                for s_ in(1,-1):fq((k[0]-r[0]*s_,y-.75,k[1]-r[1]*s_),(k[0]+r[0]*s_,y-.75,k[1]+r[1]*s_),(k[0]+r[0]*s_,y,k[1]+r[1]*s_),(k[0]-r[0]*s_,y,k[1]-r[1]*s_),None,(255,248,226))
focos_viera();lod=0
HOL=[(316,-826,suelo(316,-826)+44,1),(456,-329,suelo(456,-329)+24,2),(-409,-258,24,0),(1026,-306,suelo(1026,-306)+34,3),(1170,-1043,suelo(1170,-1043)+36,2),(60,-600,suelo(60,-600)+38,0),(-660,-500,suelo(-660,-500)+40,1)]
print('capa 2127',dict(cuenta),'planos',len(FUT))
