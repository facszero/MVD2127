# Parque Sudestada: anexo 2127 sobre el agua, frente a la playa Ramírez. Diseño propio inspirado en cuatro láminas de Fernando Cañete.
# Marco local: u a lo largo del óvalo (positivo hacia la playa), v hacia el sur, h en metros sobre la cubierta.
ROJ=hx('a92a35');ROO=hx('7c1e28');CRE=hx('efe4cd');BRZ=hx('b98a3c');BRO2=hx('8a5f2c');COB=hx('a8623a');ACE=hx('3b4048');ACC=hx('6b727b');DK=hx('cdbfa6');VID2=(206,232,232);TUR=(70,240,236);AMB=(255,190,96);AMC=(255,214,140);MAR=-21.1;VIAS_M=[]
def S3(u,v,h=0.):x,z=sP(u,v);return (x,SUH+h,z)
RU=-np.radians(35) # giro de la grilla local en planta (rumbo del eje u)
def sec_uv(u,v):sect(*sP(u,v))
def caja3(u0,u1,v0,v1,h0,h1,c,t=2,ct=None,tt=2):
    sec_uv((u0+u1)/2,(v0+v1)/2);x,z=sP((u0+u1)/2,(v0+v1)/2);cubo(x,z,RU,u1-u0,v1-v0,SUH+h0,SUH+h1,t,c,tt,ct)
def col3(u,v,pr,c,N=10,t=2):sec_uv(u,v);x,z=sP(u,v);rev(x,z,[(r,SUH+h) for r,h in pr],c,N,t)
def vg(a,b,w,c,t=2,h=None):viga(S3(*a),S3(*b),w,c,t,h)
def lz(a,b,w,c,L=None):luz3(S3(*a),S3(*b),w,c,L)
def aro3(u,v,h,r,c,w=.16,N=20,L=None):
    x,z=sP(u,v);anillo3(L,r,SUH+h,c,w,N,x,z)
def muro3(u0,u1,v0,v1,h0,h1):muro_h(SUH+h0,SUH+h1,sPol([(u0,v0),(u1,v0),(u1,v1),(u0,v1)]))
def mred(u,v,r,h0,h1):muro_h(SUH+h0,SUH+h1,Point(sP(u,v)).buffer(r,quad_segs=3))
def flotador(u,v,r,alto=4.6): # pata con anillo turquesa a ras del agua
    d=SUH-alto-MAR;col3(u,v,[(r*.62,-1.),(r*.55,-alto),(r*.95,-alto-.3),(r,-alto-1.1),(r*.9,MAR-SUH-.6)],ACE if r>2 else ACC,12 if lod==0 else 7,41)
    if lod==0:aro3(u,v,MAR-SUH+.28,r*1.02,TUR,.34,16)
def engranaje(a,n,r,c,w=.5,d=12,L=None): # rueda dentada en el plano de la cara: a centro, n=(eje1,eje2)
    a=np.array(a);e1,e2=map(np.array,n);f=lambda t,q:tuple(a+e1*q*np.cos(t)+e2*q*np.sin(t))
    for k in range(d):
        t0,t1=2*np.pi*k/d,2*np.pi*(k+1)/d;viga(f(t0,r),f(t1,r),w,c);viga(f((t0+t1)/2,r),f((t0+t1)/2,r*1.16),w*.9,c)
        if k%2==0:viga(f(t0,r*.18),f(t0,r),w*.6,c)
def brillo(a,b,c,d,k=.72,o=.07,col=None): # paño encendido apenas por fuera del vidrio (a,b,c,d en u,v,h)
    P_=np.array([S3(*p) for p in(a,b,c,d)]);m=P_.mean(0);n=np.cross(P_[1]-P_[0],P_[3]-P_[0]);l=np.linalg.norm(n)
    if l<1e-6:return
    n/=l
    for e in(-1,1):fq(*[tuple(m+(p-m)*k+n*o*e) for p in P_],None,tuple(int(x*f) for x,f in zip(col or (196,128,54),(.56,.47,.36))))
def boveda(u0,u1,v0,v1,h,n,S=.9): # nave de vidrio de medio punto con costillas rojas y crema; eje a lo largo de u
    vm=(v0+v1)/2;R=(v1-v0)/2;f=lambda t:(vm-R*np.cos(t),h*(np.sin(t)**S));K=10 if lod==0 else 5
    for i in range(n):
        a,b=u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n
        for k in range(K):
            (va,ha),(vb,hb)=f(np.pi*k/K),f(np.pi*(k+1)/K);sec_uv((a+b)/2,vm);q(S3(a,va,ha),S3(b,va,ha),S3(b,vb,hb),S3(a,vb,hb),58,VID2)
            if lod==0 and (i*3+k*5)%7<4:brillo((a,va,ha),(b,va,ha),(b,vb,hb),(a,vb,hb),.74,.08,((206,136,58),(168,104,44),(226,162,84))[(i+k)%3])
    for i in range(n+1):
        a=u0+(u1-u0)*i/n
        for k in range(K):
            (va,ha),(vb,hb)=f(np.pi*k/K),f(np.pi*(k+1)/K);vg((a,va,ha),(a,vb,hb),.55 if i not in(0,n) else 1.1,(ROJ if (k//2)%2==0 else CRE) if i in(0,n) else BRZ,2,.6)
    for k in range(1,K,2 if lod==0 else 3):va,ha=f(np.pi*k/K);vg((u0,va,ha),(u1,va,ha),.26,BRZ)
def cupula(u,v,r,h,k=.62):
    col3(u,v,[(r+.5,0),(r+.5,1.2),(r+.1,1.3)],ROJ,16 if lod==0 else 9);n=5 if lod==0 else 3;pr=[(r*np.cos(np.pi/2*i/n)+.05,1.3+r*k*np.sin(np.pi/2*i/n)) for i in range(n+1)];col3(u,v,pr,VID2,16 if lod==0 else 9,58)
    m=8 if lod==0 else 4
    if lod==0:
        for j in range(16):
            for i in range(4):
                if (j*3+i*5)%7<4:
                    t0,t1=2*np.pi*j/16,2*np.pi*(j+1)/16;f=lambda t,p:(u+p[0]*np.cos(t),v+p[0]*np.sin(t),p[1]);brillo(f(t0,pr[i]),f(t1,pr[i]),f(t1,pr[i+1]),f(t0,pr[i+1]),.7,.1,((150,190,120),(206,140,62))[(i+j)%2])
    for j in range(m):
        t=2*np.pi*j/m
        for (r0,a),(r1,b) in zip(pr,pr[1:]):vg((u+r0*np.cos(t),v+r0*np.sin(t),a),(u+r1*np.cos(t),v+r1*np.sin(t),b),.22,BRZ)
    col3(u,v,[(1.2,1.2+r*k),(1.,2.4+r*k),(.3,3.4+r*k),(.05,6.+r*k)],BRZ,8);mred(u,v,r+.5,-1,r*k) if lod==0 else None
def plataforma():
    global lod
    from shapely.geometry.polygon import orient as _o
    oe=SUDP.buffer(0);ca=SUO.buffer(-5.5).difference(SUO.buffer(-15.5));pa=oe.difference(ca)
    for lod in(0,1):
        # cubierta en paños chicos para que cada sector se cargue solo
        for g_,c,t in((ca,hx('77706c'),41),(pa,DK,41)):
            x0,z0,x1,z1=g_.bounds;st=40 if lod==0 else 65
            for i in range(int(x0//st),int(x1//st)+1):
                for j in range(int(z0//st),int(z1//st)+1):
                    k=g_.intersection(_box(i*st,j*st,(i+1)*st,(j+1)*st))
                    for p in (k.geoms if hasattr(k,'geoms') else [k]):
                        if p.geom_type=='Polygon' and p.area>.5:sect(*p.representative_point().coords[0]);techo(_o(p),SUH+.12,c)
        sect(*SUC);[techo(_o(p),SUH-3.,ACE) for p in [oe.simplify(.4)]]
        g=oe.exterior;N=int(g.length//(6 if lod==0 else 12));cc=oe.centroid
        for k in range(N): # faja roja con tramos crema y baranda de bronce
            a,b=g.interpolate(g.length*k/N).coords[0],g.interpolate(g.length*(k+1)/N).coords[0];C=Cara(a,b);M_=C.p(C.L/2,0,1.)
            if oe.contains(Point(M_[0],M_[2])):C=Cara(b,a)
            sect(*a);C.r4(0,C.L,SUH-3.,SUH+.5,2,(CRE if k%9 in(4,5) else ROJ) if lod==0 else ROJ,.0);C.caja(0,C.L,SUH-.7,SUH-.25,.5,ROO,2);C.caja(0,C.L,SUH-3.2,SUH-2.7,.6,ACC,2);C.caja(0,C.L,SUH+.3,SUH+.55,.3,ACE,2,n0=-.35)
            m=C.p(C.L/2,0,0);ent=PIER.distance(Point(m[0],m[2]))<.6
            if not ent:
                C.r4(0,C.L,SUH+.5,SUH+1.45,48,(235,)*3,.05);C.caja(0,C.L,SUH+1.42,SUH+1.55,.14,BRZ,2,n0=-.08,lados=0)
    lod=0
    for k in range(0,N,2):
        a,b=g.interpolate(g.length*k/N).coords[0],g.interpolate(g.length*(k+.8)/N).coords[0];m=Point((a[0]+b[0])/2,(a[1]+b[1])/2);ox,oz=(m.x-cc.x)*.004,(m.y-cc.y)*.004;luz3((a[0]+ox,SUH-1.75,a[1]+oz),(b[0]+ox,SUH-1.75,b[1]+oz),.2,AMB if k%4 else TUR)
    for lod in(0,1):
        for t in np.arange(0,2*np.pi,2*np.pi/12):u=(45 if np.cos(t)>0 else -45)+66*np.cos(t);flotador(u,66*np.sin(t),5.2)
        for u in(-45,0,45):
            for v in(-28,28):flotador(u,v,4.2)
        flotador(-140,-60,4.5)
    # nombre en la faja que mira a la playa y en la que mira a las canteras
    lod=0;txt='PARQUE SUDESTADA'
    for a,b in(((52,86.2),(-52,86.2)),((-52,-86.2),(52,-86.2))):
        C=Cara(sP(*a),sP(*b));M_=C.p(C.L/2,0,1.);C=C if not SUO.contains(Point(M_[0],M_[2])) else Cara(sP(*b),sP(*a));sec_uv(0,a[1]*.9);u_=.52;w=len(txt)*6*u_;C.caja(C.L/2-w/2-2,C.L/2+w/2+2,SUH-3.1,SUH+1.9,.9,ROO,2,n0=.4)
        for k,ch in enumerate(txt):
            for f in range(7):
                for j in range(5):
                    if LET[ch][f*5+j]=='1':en_(C,C.L/2-w/2+(k*6+j)*u_,C.L/2-w/2+(k*6+j+1)*u_+.01,SUH-2.5+(6-f)*u_,SUH-2.5+(7-f)*u_+.01,.95,(255,236,196))
def muelle():
    global lod
    L=PIERL.length;f=lambda s,o:(lambda a,b:(a.x-(b.y-a.y)/max(1e-6,np.hypot(b.x-a.x,b.y-a.y))*o,a.y+(b.x-a.x)/max(1e-6,np.hypot(b.x-a.x,b.y-a.y))*o))(PIERL.interpolate(min(s,L-.3)),PIERL.interpolate(min(s,L-.3)+.25))
    # el tranvía va por fuera de la baranda, del lado norte
    for lod in(0,1):
        st=6. if lod==0 else 20.;S=np.r_[np.arange(0,L,st),L]
        for s0,s1 in zip(S,S[1:]):
            y0,y1=pier_h(*f(s0,0)),pier_h(*f(s1,0));P_=lambda s,o,d,y:(lambda p:(p[0],y+d,p[1]))(f(s,o));sect(*f(s0,0));lo,hi=-9.6,5.4
            # f: o positivo queda a la izquierda del avance
            q(P_(s0,lo,.12,y0),P_(s0,hi,.12,y0),P_(s1,hi,.12,y1),P_(s1,lo,.12,y1),41,DK);q(P_(s0,hi,-1.1,y0),P_(s0,lo,-1.1,y0),P_(s1,lo,-1.1,y1),P_(s1,hi,-1.1,y1),41,ACE)
            for o in(lo,hi):q(P_(s0,o,-1.2,y0),P_(s1,o,-1.2,y1),P_(s1,o,.35,y1),P_(s0,o,.35,y0),2,ROJ if int(s0//18)%3 else CRE)
            for o in(-5.4,5.4,lo):q(P_(s0,o,.15,y0),P_(s1,o,.15,y1),P_(s1,o,1.15,y1),P_(s0,o,1.15,y0),48,(235,)*3);viga(P_(s0,o,1.2,y0),P_(s1,o,1.2,y1),.13,BRZ)
            for o in(-6.7,-8.3):viga(P_(s0,o,.22,y0),P_(s1,o,.22,y1),.16,ACC)
        for s in np.arange(34,L-6,30):
            for o in(3.4,-7.4):
                x,z=f(s,o);y=pier_h(x,z);sect(x,z);rev(x,z,[(1.5,y-1.1),(1.2,MAR+1.2),(2.1,MAR+1.),(2.1,MAR-1.4)],ACC,9,41)
                if lod==0 and suelo0(x,z)<-20.5:anillo3(None,2.15,MAR+.3,TUR,.26,12,x,z)
        for j,s in enumerate(np.arange(10,L-4,20)):
            o=5.9 if j%2 else -5.9;x,z=f(s,o);y=pier_h(x,z);sect(x,z);rev(x,z,[(.16,y-.6),(.1,y+5.)],ACE,5);rev(x,z,[(.1,y+5.),(.42,y+5.25),(.36,y+5.8),(.05,y+6.)],BRZ,6)
            if lod==0:anillo3(None,.4,y+5.5,AMC,.28,6,x,z)
            if j%3==1:C=Cara(f(s+.3,o),f(s+1.6,o));[D.r4(0,D.L,y+2.,y+4.6,2,ROJ,.03) for D in(C,Cara(f(s+1.6,o),f(s+.3,o)))]
    lod=0
    # portal de entrada en la vereda y portal del parque
    for s,w,hh in((7.,5.9,8.),(L-5.,6.4,11.)):
        a,b=f(s,-w),f(s,w);y=pier_h(*f(s,0))
        for lod in(0,1):
            sect(*a);N=10 if lod==0 else 5;c=f(s,0);d=np.array(b)-np.array(c)
            for e in(-1,1):p=np.array(c)+d*e*1.02;cubo(*p,RU,1.5,1.5,y-1.,y+hh*.45,2,ROJ);cubo(*p,RU,1.9,1.9,y+hh*.45,y+hh*.5,2,BRZ)
            for k in range(N):
                t0,t1=np.pi*k/N,np.pi*(k+1)/N;g_=lambda t:(c[0]-d[0]*np.cos(t),y+hh*.5+hh*.42*np.sin(t),c[1]-d[1]*np.cos(t));viga(g_(t0),g_(t1),1.,ROJ if k%2 else CRE)
                if lod==0:luz3(tuple(np.array(g_(t0))-[0,.6,0]),tuple(np.array(g_(t1))-[0,.6,0]),.14,AMB)
        lod=0
        for e in(-1,1):p=np.array(c)+d*e*1.02;muro_h(y-1,y+5,Point(*p).buffer(.95,quad_segs=2))
    # recorrido del tranvía
    Q=[]
    for s in np.arange(16,L-14,1.5):x,z=f(s,-7.5);Q.append((x,pier_h(x,z)+.35,z,0,1,0))
    return Q
suelo0=lambda x,z:-21.1 if not SU['playa'].buffer(1).contains(Point(x,z)) and not SU['ace'].contains(Point(x,z)) else 0
def rueda_tiempo(u,v,R=27.,n=18):
    global lod
    H=R+6.5;P_=lambda a,b,h:S3(u+a,v+b,h)
    for lod in(0,1):
        # estación art déco al pie y cuatro piernas rojas con franjas crema
        caja3(u-15,u+15,v-7.5,v+7.5,0,4.6,CRE,2,hx('b9b2a4'));caja3(u-7,u+7,v-6.4,v+6.4,4.6,7.4,CRE);caja3(u-3.6,u+3.6,v-5,v+5,7.4,9.6,CRE)
        for e in(-1,1):
            sec_uv(u,v);C=Cara(sP(u-14,v+7.5*e),sP(u+14,v+7.5*e));M_=C.p(C.L/2,0,1);C=C if (np.hypot(M_[0]-sP(u,v)[0],M_[2]-sP(u,v)[1])>7.6) else Cara(sP(u+14,v+7.5*e),sP(u-14,v+7.5*e))
            for k in range(8 if lod==0 else 4):m=8 if lod==0 else 4;C.r4(C.L*(k+.2)/m,C.L*(k+.8)/m,SUH+.6,SUH+3.7,21,(255,)*3,.06)
            C.caja(2,C.L-2,SUH+3.9,SUH+4.3,1.6,ROJ,2)
            if lod==0:
                for k in range(-3,4):C.r4(C.L/2+k*1.7-.3,C.L/2+k*1.7+.3,SUH+4.8,SUH+9.4-abs(k)*.9,29,(255,206,130),-.9 if abs(k)<2 else -1.) 
                t='LA RUEDA DEL TIEMPO';[None for _ in t];cartel(C,C.L/2,SUH+4.5,t,AMC,u=.14,n=1.7,marco=TUR)
            for a in(-1,1):
                p0,p1=np.array(P_(a*17,e*12.5,.2)),np.array(P_(a*1.6,e*4.6,H))
                for k in range(6):viga(p0+(p1-p0)*k/6,p0+(p1-p0)*(k+1)/6,2.1-.14*k,ROJ if k%2==0 else CRE,2,1.7-.1*k)
                if lod==0:luz3(tuple(p0+(p1-p0)*.08+[0,1.2,0]),tuple(p0+(p1-p0)*.94+[0,1.,0]),.16,TUR)
        # cubo y cuadrante fijo: aro de bronce con doce marcas
        for e in(-1,1):
            c=np.array(P_(0,e*7.5,H));e1=np.array([SUU[0],0,SUU[1]]);e2=np.array([0,1.,0]);N=20 if lod==0 else 10;nn=np.array([SUV[0],0,SUV[1]])*e;f=lambda t,r,o=0:tuple(c+e1*r*np.cos(t)+e2*r*np.sin(t)+nn*o)
            for k in range(N):
                a,b=2*np.pi*k/N,2*np.pi*(k+1)/N;A_,B_=(a,b) if e<0 else (b,a);q(f(A_,0),f(B_,0),f(B_,6.4),f(A_,6.4),2,(244,234,210));q(f(B_,0,-.5),f(A_,0,-.5),f(A_,6.4,-.5),f(B_,6.4,-.5),2,BRO2);[q(f(x_,2.2,-.5),f(y_,2.2,-.5),f(y_,2.2,-4.),f(x_,2.2,-4.),2,BRZ) for x_,y_ in((A_,B_),)];viga(f(a,6.6),f(b,6.6),.75,BRZ)
            for k in range(12):t=np.pi/2-k*np.pi/6;viga(f(t,4.9 if k%3==0 else 5.4,.1),f(t,6.1,.1),.5 if k%3==0 else .28,hx('2b2420'))
            if lod==0:
                for k in range(N):a,b=2*np.pi*k/N,2*np.pi*(k+1)/N;A_,B_=(a,b) if e<0 else (b,a);fq(f(A_,0,.06),f(B_,0,.06),f(B_,6.3,.06),f(A_,6.3,.06),None,(132,108,66))
                for k in range(N):a,b=2*np.pi*k/N,2*np.pi*(k+1)/N;luz3(f(a,7.1,.1),f(b,7.1,.1),.2,TUR)
    lod=0;muro3(u-15,u+15,v-7.5,v+7.5,-1,9)
    for e in(-1,1):
        for a in(-1,1):mred(u+a*16.6,v+e*12.3,1.9,-1,6)
    for e in(-1,1): # agujas con la hora real; una por cara
        for tp,l,w in((1,3.5,.5),(12,5.3,.32)):giro(P_(0,e*7.85,H),'h',tp,np.arctan2(SUU[1],SUU[0])+(np.pi if e<0 else 0));en_giro();viga((0,-.8,0),(0,l,0),w,hx('241c18'),2,.1)
    V=giro(P_(0,0,H),'n',.085,np.arctan2(SUU[1],SUU[0]));en_giro();N=36
    for w in(-2.2,2.2):
        f=lambda t,r,w_=w:(r*np.cos(t),r*np.sin(t),w_)
        for j in range(N):
            a,b=2*np.pi*j/N,2*np.pi*(j+1)/N;viga(f(a,R),f(b,R),.62,BRZ);viga(f(a,R-3.4),f(b,R-3.4),.4,BRO2);viga(f(a,R-3.4),f(b,R),.22,ACC)
            luz3(f(a,R-1.7,w*1.16),f(b,R-1.7,w*1.16),.2,AMB if j%3 else TUR,V)
        for j in range(12):a=2*np.pi*j/12;viga(f(a,1.5),f(a,R-3.4),.5 if j%3==0 else .26,BRZ if j%3==0 else ACC)
        for j in range(4): # engranajes dentro del aro
            a=np.pi/4+j*np.pi/2;engranaje(f(a,R*.66),((1,0,0),(0,1,0)),3.1,COB if j%2 else BRZ,.42,10)
    for j in range(n):
        a=2*np.pi*(j+.5)/n;cx,cy=(R+1.9)*np.cos(a),(R+1.9)*np.sin(a);viga((R*np.cos(a),R*np.sin(a),-2.2),(R*np.cos(a),R*np.sin(a),2.2),.3,BRZ)
        for (r0,w0),(r1,w1) in zip(((.3,-2.1),(1.3,-1.5),(1.75,0),(1.3,1.5)),((1.3,-1.5),(1.75,0),(1.3,1.5),(.3,2.1))):
            for m in range(8):f=lambda t,r,w:(cx+r*np.cos(t),cy+r*np.sin(t),w);t0,t1=2*np.pi*m/8,2*np.pi*(m+1)/8;q(f(t0,r0,w0),f(t1,r0,w0),f(t1,r1,w1),f(t0,r1,w1),2,ROJ if m%2 else COB)
        for m in range(8):t0,t1=2*np.pi*m/8,2*np.pi*(m+1)/8;luz3((cx+1.8*np.cos(t0),cy+1.8*np.sin(t0),0),(cx+1.8*np.cos(t1),cy+1.8*np.sin(t1),0),.5,AMB,V)
def aerostatos(u,v,n=6,r=17.,H=17.):
    global lod
    for lod in(0,1):
        N=14 if lod==0 else 8;col3(u,v,[(8.5,0),(8.5,1.3),(7.4,1.5)],ROJ,N);sec_uv(u,v);techo(reg(*sP(u,v),7.5,N),SUH+1.5,DK);col3(u,v,[(4.6,1.5),(3.3,5.4),(2.1,6.2)],ROJ,10);col3(u,v,[(1.5,6.),(1.3,H-1.4)],ACE,10);col3(u,v,[(1.6,9.),(1.8,9.5),(1.6,10.)],BRZ,10);col3(u,v,[(1.3,H-1.4),(3.2,H+2.6),(3.6,H+3.),(3.6,H+3.7),(2.8,H+3.8),(.3,H+4.2),(.1,H+7.)],ROJ,12 if lod==0 else 7)
        for k in range(4):t=k*np.pi/2;vg((u+1.5*np.cos(t),v+1.5*np.sin(t),6.2),(u+1.35*np.cos(t),v+1.35*np.sin(t),H-1.6),.2,BRZ)
    lod=0;aro3(u,v,H+2.1,3.15,TUR,.2,14);aro3(u,v,1.35,8.6,AMB,.16,20);aro3(u,v,5.6,3.3,TUR,.14,12);mred(u,v,8.5,-1,6)
    V=giro(S3(u,v,H),'y',.32);en_giro();rev(0,0,[(1.9,-1.1),(2.3,-.5),(2.3,.5),(1.9,1.1)],BRZ,12)
    for j in range(n):
        a=2*np.pi*j/n;k,s=np.cos(a),np.sin(a);dy=1.6 if j%2 else 0.;A_=(2.*k,.2,2.*s);B_=(r*k,2.4+dy,r*s);viga(A_,B_,.5,ACE);viga((2.*k,-.8,2.*s),(r*.55*k,.9+dy*.5,r*.55*s),.26,BRZ);luz3((2.4*k,.55,2.4*s),(r*.96*k,2.7+dy,r*.96*s),.13,AMB,V)
        # dirigible: casco a gajos, timones, barquilla y luz de abajo; avanza en el sentido de giro
        cy=2.4+dy-3.9;X,Z_=r*k,r*s;tx,tz=s,-k;viga(B_,(X,cy+1.5,Z_),.14,ACC);pr=[(-5.2,.15),(-4.,1.),(-1.6,1.75),(1.2,1.75),(3.6,1.15),(5.,.15)];M=10
        for (l0,r0),(l1,r1) in zip(pr,pr[1:]):
            for m in range(M):
                f=lambda l,q_,t:(X+tx*l+k*q_*np.cos(t),cy+q_*np.sin(t),Z_+tz*l+s*q_*np.cos(t));t0,t1=2*np.pi*m/M,2*np.pi*(m+1)/M;q(f(l0,r0,t0),f(l1,r1,t0),f(l1,r1,t1),f(l0,r0,t1),2,osc(ROJ if l0>1 or l0<-4.5 else CRE,.82+.22*np.sin((t0+t1)/2)+.0))
        for t in(0,np.pi/2,np.pi,-np.pi/2):
            g_=lambda l,q_:(X+tx*l+k*q_*np.cos(t),cy+q_*np.sin(t),Z_+tz*l+s*q_*np.cos(t));[q(*o_,2,ROJ) for o_ in((g_(-5.4,.5),g_(-3.4,.9),g_(-4.2,2.5),g_(-5.8,2.5)),)]
        rev(X,Z_,[(.7,cy-3.7),(1.15,cy-3.3),(1.15,cy-2.5)],COB,8);[viga((X+tx*e*.8+k*e2*.6,cy-2.5,Z_+tz*e*.8+s*e2*.6),(X+tx*e*1.4+k*e2*.5,cy-1.5,Z_+tz*e*1.4+s*e2*.5),.07,BRZ) for e in(-1,1) for e2 in(-1,1)];anillo3(V,.72,cy-3.72,TUR,.22,8,X,Z_)
def piston(u,v,H,fase):
    global lod
    for lod in(0,1):
        N=12 if lod==0 else 7;col3(u,v,[(8.,0),(8.,1.2),(7.,1.4)],ACE,N,41);sec_uv(u,v);techo(reg(*sP(u,v),7.,N),SUH+1.4,DK);col3(u,v,[(5.4,1.4),(4.,5.6),(3.,7.2)],ROJ,8);col3(u,v,[(1.25,6.5),(1.25,H)],ACC,10);col3(u,v,[(1.3,H),(4.2,H+1.6),(4.5,H+1.8),(4.5,H+2.9),(3.2,H+3.1),(1.,H+3.4),(1.,H+5.4),(.6,H+6.4)],ROJ,N)
        for k in range(6 if lod==0 else 3):
            t=2*np.pi*k/(6 if lod==0 else 3);vg((u+2.2*np.cos(t),v+2.2*np.sin(t),6.8),(u+2.2*np.cos(t),v+2.2*np.sin(t),H+.6),.36,ACE)
            if k%2==0:vg((u+6.6*np.cos(t),v+6.6*np.sin(t),1.3),(u+2.9*np.cos(t),v+2.9*np.sin(t),11.5),.6,BRZ)
        for h in np.arange(10,H-2,7. if lod==0 else 12):col3(u,v,[(2.3,h),(2.6,h+.25),(2.3,h+.5)],BRZ,N)
    lod=0;aro3(u,v,H+2.3,4.62,TUR,.26,16);aro3(u,v,1.,8.1,AMB,.15,18);aro3(u,v,5.2,4.3,TUR,.16,12);mred(u,v,8.,-1,7)
    for k in range(3):t=2*np.pi*(k+.5)/3;lz((u+1.32*np.cos(t),v+1.32*np.sin(t),7.),(u+1.32*np.cos(t),v+1.32*np.sin(t),H),.2,TUR)
    V=giro(S3(u,v,9.),'s',.5);VIV[-1]['ex']=[H-13.,fase,0];en_giro();rev(0,0,[(2.7,-.7),(3.3,-.5),(4.5,-.5),(4.6,-.1),(2.7,.1)],BRZ,14);rev(0,0,[(2.9,.1),(2.9,1.1),(2.5,1.2)],ROO,14)
    for k in range(16):t=2*np.pi*k/16;cubo(3.9*np.cos(t),3.9*np.sin(t),t,.95,1.,.0,.45,2,ROJ);cubo(3.45*np.cos(t),3.45*np.sin(t),t,.3,1.,.4,1.5,2,ROJ if k%2 else CRE)
    anillo3(V,4.7,-.45,AMB,.2,18);anillo3(V,3.3,-.75,TUR,.2,14)
def recorrido(P,paso,n=None): # puntos con 'arriba' → a paso parejo
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1))];m=max(2,int(round(d[-1]/paso)));t=np.linspace(0,d[-1],m+1)[:-1];Q=np.stack([np.interp(t,d,P[:,k]) for k in range(6)],1);Q[:,3:]/=np.linalg.norm(Q[:,3:],axis=1)[:,None];return Q,d[-1]
def suave_c(C,n=24):
    from scipy.interpolate import splprep as sp_,splev as se_
    a=np.array(C,float);tk,_=sp_(a.T,s=0);return np.array(se_(np.linspace(0,1,len(C)*n),tk)).T
LC=(-150.,22.5,17.) # centro del rulo por donde pasa la carrera: u, altura sobre el mar, radio
def pampero():
    """montaña rusa sobre el agua: estación de vidrio, torre de 56 m, caída, paso bajo la pista y rulo"""
    global lod
    hm=lambda h:h+MAR-SUH # de metros sobre el mar a metros sobre la cubierta
    uc,hc,Rr=LC;A=[(uc-3.,-4,5.5),(uc-1,-20,5.9),(-142,-34,7.4),(-140,-48,7.8),(-140,-60,7.8),(-140,-74,7.8),(-141,-90,8.4),(-150,-112,12),(-172,-128,20),(-205,-134,37),(-234,-130,53),(-250,-124,56.5),(-264,-116,50),(-284,-99,22),(-301,-78,7),(-312,-52,10),(-310,-24,23),(-296,-2,21),(-276,14,9),(-254,28,5),(-232,42,4.4),(-206,54,4.2),(-180,60,5),(-160,54,5.6),(uc+1,38,5.6),(uc+3.,20,5.5),(uc+3.,4,5.5)]
    Q=suave_c([(u,v,hm(h)) for u,v,h in A],26);p=[(*S3(u,v,h),0,1,0) for u,v,h in Q]
    # peralte: la vertical se inclina hacia adentro de la curva
    X=np.array(p)[:,:3];t=np.gradient(X,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];k=np.gradient(t,axis=0)/np.linalg.norm(np.gradient(X,axis=0),axis=1)[:,None];k[:,1]=0
    from scipy.ndimage import gaussian_filter1d as g1
    k=g1(k,9,axis=0);up=np.array([0,1.,0])+np.clip(k*16,-1.,1.);p=np.c_[X,up]
    lo=[]
    for th in np.linspace(0,2*np.pi,60)[1:-1]:
        u,v,h=uc+3-6*th/(2*np.pi),-Rr*np.sin(th),hc-Rr*np.cos(th);c=S3(u,0,hm(hc));x=S3(u,v,hm(h));lo.append((*x,*(np.array(c)-np.array(x))/Rr))
    TR_=np.array(list(map(tuple,p))+lo);TR_=np.r_[TR_,TR_[:1]];Q,L=recorrido(TR_,1.5);n=len(Q);T_=np.roll(Q[:,:3],-1,0)-np.roll(Q[:,:3],1,0);T_/=np.linalg.norm(T_,axis=1)[:,None];B_=np.cross(T_,Q[:,3:]);B_/=np.linalg.norm(B_,axis=1)[:,None]
    for lod in(0,1):
        st=2 if lod==0 else 4
        for i in range(0,n,st):
            j=(i+st)%n;a,b=Q[i],Q[j];sect(a[0],a[2]);na,nb=a[3:],b[3:]
            if lod==0:
                for e in(-1,1):viga(a[:3]+B_[i]*e*.75,b[:3]+B_[j]*e*.75,.34,ROJ)
                viga(a[:3]-na*.75,b[:3]-nb*.75,.6,ROO)
                for e in(-1,1):viga(a[:3]-na*.7,a[:3]+B_[i]*e*.75,.17,ROJ)
            else:viga(a[:3]-na*.3,b[:3]-nb*.3,1.5,ROJ,2,.8)
        # apoyos sobre flotadores, lejos de la pista de carrera
        ul=-99
        for i in range(0,n,2):
            s=i*1.5;x,y,z=Q[i,:3]
            if s-ul<(17 if y<-3 else 13) or SUDP.buffer(1).contains(Point(x,z)) or abs(Q[i,4])<.75 or circ.distance(Point(x,z))<14:continue
            ul=s;sect(x,z);yt=y-1.;h=yt-MAR;b_=B_[i]
            if h>12:
                w=2.+h*.11
                for e in(-1,1):viga((x+b_[0]*e*w,MAR+1,z+b_[2]*e*w),(x+b_[0]*e*.6,yt,z+b_[2]*e*.6),.55,ACE)
                for k in range(1,int(h//9)+1):f=k/(h//9+1);g_=w*(1-f)+.6*f;viga((x-b_[0]*g_,MAR+h*f,z-b_[2]*g_),(x+b_[0]*g_,MAR+h*f,z+b_[2]*g_),.28,BRZ)
                r=w+1.6
            else:viga((x,MAR,z),(x,yt,z),.8,ACE);r=2.2
            rev(x,z,[(r*.8,MAR+1.5),(r,MAR+1.2),(r,MAR-1.2)],ACC,10 if lod==0 else 6,41)
            if lod==0:anillo3(None,r*1.02,MAR+.35,TUR,.3,12,x,z)
        # torre de la gran caída
        i=int(np.argmax(Q[:,1]));x,y,z=Q[i,:3];sect(x,z);yt=y-1.5
        for a_,b2 in((-4.5,-4.5),(4.5,-4.5),(4.5,4.5),(-4.5,4.5)):viga((x+a_*1.3,MAR,z+b2*1.3),(x+a_*.45,yt,z+b2*.45),.9,ACE)
        for f in np.linspace(.12,.94,6 if lod==0 else 3):
            g_=4.5*(1.3-.85*f);c=[(x+a_*g_,MAR+(yt-MAR)*f,z+b2*g_) for a_,b2 in((-1,-1),(1,-1),(1,1),(-1,1))];[viga(c[k],c[(k+1)%4],.4,BRZ) for k in range(4)]
        for e in(-1,1):rev(x+e*2.2,z,[(.22,y-1),(.12,y+5.5)],ACE,5)
        # estación: nave de vidrio sobre el anexo
        u0,u1,v0,v1=-147.5,-132.5,-83,-44;R_=(u1-u0)/2;um=(u0+u1)/2;K=8 if lod==0 else 4;n_=6;f=lambda t:(um-R_*np.cos(t),9.2*np.sin(t)**.8)
        for a in range(n_+1):
            va=v0+(v1-v0)*a/n_
            for k in range(K):
                (ua,ha),(ub,hb)=f(np.pi*k/K),f(np.pi*(k+1)/K);sec_uv(ua,va);vg((ua,va,ha),(ub,va,hb),1. if a in(0,n_) else .5,(ROJ if k%2 else CRE) if a in(0,n_) else BRZ)
                if a<n_ and (k not in(0,) or 1):vb=va+(v1-v0)/n_;q(S3(ua,va,ha),S3(ub,va,hb),S3(ub,vb,hb),S3(ua,vb,ha),58,VID2);(brillo((ua,va,ha),(ub,va,hb),(ub,vb,hb),(ua,vb,ha),.72,.08,(206,136,58)) if lod==0 and (a*3+k)%5<3 else None)
        caja3(u0+1,um-2.4,v0+2,v1-2,0,1.1,DK,41);caja3(um+2.4,u1-1,v0+2,v1-2,0,1.1,DK,41)
    lod=0;muro3(u0,u1,v0,v1,-1,10)
    for i in range(0,n,4): # hilo de luz en el lomo del riel
        a,b=Q[i],Q[(i+4)%n];luz3(a[:3]-a[3:]*1.15,b[:3]-b[3:]*1.15,.2,(255,84,84) if (i//4)%5 else AMB)
    i=int(np.argmax(Q[:,1]));luz3((Q[i,0]-.3,Q[i,1]+5.2,Q[i,2]),(Q[i,0]+.3,Q[i,1]+5.2,Q[i,2]),.6,(255,60,60))
    C=Cara(sP(-131.9,-50),sP(-131.9,-77));M_=C.p(C.L/2,0,1);C=C if np.hypot(M_[0]-SUC[0],M_[2]-SUC[1])<np.hypot(C.p(C.L/2,0,-1)[0]-SUC[0],C.p(C.L/2,0,-1)[2]-SUC[1]) else Cara(sP(-131.9,-77),sP(-131.9,-50));cartel(C,C.L/2,SUH+5.2,'EL PAMPERO',(255,96,96),u=.3,n=1.,marco=AMB)
    # velocidad: lenta en la trepada, por energía en lo demás, con parada en la estación
    y=Q[:,1];im=int(np.argmax(y));st0=int(np.argmin(np.hypot(Q[:,0]-sP(-140,-64)[0],Q[:,2]-sP(-140,-64)[1])));E0=y.max()+2.;v_=np.sqrt(np.maximum(36,2*9.8*(E0-y)*.55));N_=np.arange(n)
    for k in range(n):
        d1=(k-st0)%n;d2=(st0-k)%n
        if d1<=(im-st0)%n:v_[k]=6.5
        if d1<14:v_[k]=min(v_[k],1.+d1*.4)
        if d2<34:v_[k]=min(v_[k],1.+d2*.55)
    VIAS_M.append(dict(p=Q,v=v_,pausa=st0,espera=5.,vaiven=0));w=len(VIAS_M)-1
    for c in range(7):
        V=giro((0,0,0),'t',1.);VIV[-1]['ex']=[w,-c*3.5,0];en_giro();l=1.55
        if c==0: # locomotora de bronce
            for (x0,h0,w0),(x1,h1,w1) in zip(((-1.5,1.45,1.05),(.2,1.5,1.05),(1.5,1.05,.85),(2.5,.55,.35)),((.2,1.5,1.05),(1.5,1.05,.85),(2.5,.55,.35),(2.9,.35,.05))):
                q((x0,h0,w0),(x1,h1,w1),(x1,h1,-w1),(x0,h0,-w0),58 if x0==.2 else 2,VID2 if x0==.2 else BRZ)
                for e in(-1,1):q((x0,.15,w0*e),(x1,.15,w1*e),(x1,h1,w1*e),(x0,h0,w0*e),2,osc(ROJ if x0<1 else BRZ,.95 if e>0 else .8))
            q((-1.5,.15,-1.05),(-1.5,.15,1.05),(-1.5,1.45,1.05),(-1.5,1.45,-1.05),2,ROO)
            for e in(-1,1):luz3((2.,.5,e*.6),(2.7,.45,e*.4),.3,TUR,V)
        else:
            cubo(0,0,0,3.1,2.,.15,.75,2,ROJ if c%2 else ROO)
            for e in(-1,1):cubo(0,e*.98,0,3.1,.12,.7,1.15,2,CRE)
            for xx in(-.95,.5):
                for e in(-.5,.5):cubo(xx,e,0,.25,.7,.75,1.75,2,hx('24262b'));viga((xx+.1,1.7,e-.35),(xx+.1,1.7,e+.35),.16,ROJ);cubo(xx+.35,e,0,.3,.4,.8,1.45,2,(150,112,90) if (c+int(xx>0))%2 else (74,92,120))
        luz3((-1.4,.02,0),(1.4,.02,0),.4,TUR,V)
def corriente():
    """Corriente Sur: nave de vapor con caldera, canal de botes, subida y caída a la pileta"""
    global lod
    A=[(72,24,1.1),(62,26,1.1),(46,30,1.1),(30,30,1.1),(16,33,1.2),(8,41,1.4),(9,50,1.8),(18,54,2.2),(34,54,3.),(50,54,4.6),(64,54,6.),(76,54,7.4),(88,53,15.),(93,50,18.),(93,45,18.6),(90,40.5,18.),(86,36.5,14.),(80,31,5.),(76,27,1.4)]
    a=suave_c(A+A[:2],20);d=np.hypot(*(a[len(A)*8:,:2]-a[0,:2]).T);f_=len(A)*8+int(np.argmin(np.where(np.arange(len(d))>len(A)*9,d,1e9)));a=a[:f_];p=[(*S3(u,v,h),0,1,0) for u,v,h in a];p.append(p[0]);Q,L=recorrido(p,1.5);n=len(Q);T_=np.roll(Q[:,:3],-1,0)-np.roll(Q[:,:3],1,0);B_=np.stack([-T_[:,2],0*T_[:,0],T_[:,0]],1);B_/=np.linalg.norm(B_,axis=1)[:,None]
    for lod in(0,1):
        st=2 if lod==0 else 4
        for i in range(0,n,st): # canal: fondo de agua, paredes rojas, baranda de bronce
            j=(i+st)%n;a,b=Q[i,:3],Q[j,:3];sect(a[0],a[2]);w=1.7;y=np.array([0,1.,0]);ba,bb=B_[i]*w,B_[j]*w;inc=abs(b[1]-a[1])/3>.45;c=(232,246,248) if inc and b[1]<a[1] else (150,226,232);q(tuple(a+ba+y*.1),tuple(b+bb+y*.1),tuple(b-bb+y*.1),tuple(a-ba+y*.1),62 if not inc else 2,c)
            for e in(-1,1):
                A_,B2=a+ba*e*1.06,b+bb*e*1.06;q(tuple(A_-y*.7),tuple(B2-y*.7),tuple(B2+y*.75),tuple(A_+y*.75),2,ROJ if (i//6)%4 else CRE);viga(A_+y*.9,B2+y*.9,.16,BRZ)
            q(tuple(a-ba-y*.7),tuple(b-bb-y*.7),tuple(b+bb-y*.7),tuple(a+ba-y*.7),41,ACE)
            if i%(8 if lod==0 else 16)==0 and a[1]-SUH>2.6:
                for e in(-1,1):viga(tuple(a+ba*e-y*.7),(a[0]+ba[0]*e*1.3,SUH,a[2]+ba[2]*e*1.3),.4,ACE)
        boveda(17,66,42.5,65,13.5,7)
        # caldera, chimeneas y engranajes
        for i,(u,v,r,h) in enumerate(((22,69.,1.2,15),(27,69.5,1.,18),(32,69.,1.2,14))):col3(u,v,[(r*1.5,0),(r*1.5,2.5),(r,3.),(r*.9,h),(r*1.25,h+.3),(r*1.25,h+1.),(r*.8,h+1.)],COB if i%2 else BRZ,9 if lod==0 else 6)
        N=12 if lod==0 else 7
        for (uu,r0),(ub,r1) in zip(((38,.5),(39,2.6),(50,2.6),(51,.5)),((39,2.6),(50,2.6),(51,.5),(51,.5))):
            for k in range(N):f=lambda u,r,t:S3(u,48.3+r*np.cos(t),5.2+r*np.sin(t));t0,t1=2*np.pi*k/N,2*np.pi*(k+1)/N;sec_uv(45,48);q(f(uu,r0,t0),f(ub,r1,t0),f(ub,r1,t1),f(uu,r0,t1),2,osc(COB,.85+.25*abs(np.sin(t0))))
        ew=np.array([SUU[0],0,SUU[1]]);
        for u,h,r in((30,5.5,3.6),(58,4.2,2.6)):sec_uv(u,42);engranaje(S3(u,41.6,h),(ew,(0,1,0)),r,BRZ,.5,12 if lod==0 else 8)
        # torre de la caída
        for uu,vv in((86.5,40.),(86.5,55.),(96.,40.),(96.,55.)):vg((uu,vv,0),(uu,vv,20),.8,ACE)
        for h in(6,12,17.4):[vg(a_,b_,.35,BRZ) for a_,b_ in(((86.5,40,h),(96,40,h)),((96,40,h),(96,55,h)),((96,55,h),(86.5,55,h)))]
        caja3(85.5,97,39,56,20.4,21.2,ROJ);caja3(88,95,44,52,21.2,23.6,CRE,2,ROJ);col3(91.5,48,[(.12,23.6),(.08,30.)],BRZ,5)
        for k in range(5 if lod==0 else 2):m=5 if lod==0 else 2;C=Cara(sP(91.6,48),sP(95.6,48));[D.r4(0,D.L,SUH+27.2+2.6*k/m,SUH+27.2+2.6*(k+1)/m,2,(246,246,244) if k%2==0 else (70,120,200)) for D in(C,Cara(sP(95.6,48),sP(91.6,48)))]
        # pileta de llegada y espuma
        col3(74,24.5,[(7.6,0),(7.6,1.15),(7.,1.2)],ROJ,18 if lod==0 else 9);sec_uv(74,24.5);techo(reg(*sP(74,24.5),7.1,16),SUH+1.1,(150,226,232))
        for k in range(10 if lod==0 else 4):t=2*np.pi*k/(10 if lod==0 else 4);col3(75+2.3*np.cos(t),25+2.3*np.sin(t),[(.9,1.),(.55,2.2+.8*(k%2)),(.05,3.+(k%3)*.7)],(246,250,252),5)
    lod=0;muro3(17,66,42.5,65,-1,13);mred(74,24.5,7.6,-1,2.5);[mred(u_,v_,.75,-1,20) for u_ in(86.5,96) for v_ in(40,55)];muro3(85.5,97,39,56,20,24);muro_h(SUH-1,SUH+3,unary_union([LineString([(a[0],a[2]),(b[0],b[2])]).buffer(2.1,cap_style='flat') for a,b in zip(Q,np.roll(Q,-1,0)) if a[1]-SUH<2.6]).buffer(.1).simplify(.3));aro3(74,24.5,1.3,7.5,TUR,.2,20)
    for u,v,r in((22,69,1.8),(27,69.5,1.5),(32,69,1.8)):mred(u,v,r,-1,14)
    for i in range(0,n,4):a,b=Q[i,:3],Q[(i+3)%n,:3];[luz3(tuple(a+B_[i]*e*1.95-[0,.35,0]),tuple(b+B_[(i+3)%n]*e*1.95-[0,.35,0]),.14,TUR if e>0 else AMB) for e in(-1,1)]
    C=Cara(sP(22,41.9),sP(62,41.9));M_=C.p(C.L/2,0,1);C=C if np.hypot(M_[0]-SUC[0],M_[2]-SUC[1])<np.hypot(C.p(C.L/2,0,-1)[0]-SUC[0],C.p(C.L/2,0,-1)[2]-SUC[1]) else Cara(sP(62,41.9),sP(22,41.9));cartel(C,C.L/2,SUH+8.6,'CORRIENTE SUR',AMC,u=.27,n=.6,marco=TUR)
    v_=np.full(n,4.2);dy=np.gradient(Q[:,1]);v_=np.where(dy<-.5,13.,v_);v_=np.where(dy>.4,3.,v_);VIAS_M.append(dict(p=Q,v=v_,pausa=-1,espera=0,vaiven=0));w=len(VIAS_M)-1
    for c in range(6):
        V=giro((0,0,0),'t',1.);VIV[-1]['ex']=[w,-c*L/6,0];en_giro()
        for e in(-1,1):q((-1.9,.15,e*.7),(1.3,.15,e*.7),(1.5,.85,e*1.05),(-2.,.8,e*1.05),2,osc(COB,1.1 if e>0 else .85));q((1.3,.15,e*.7),(2.2,.6,0),(2.3,.95,0),(1.5,.85,e*1.05),2,COB)
        q((-1.9,.15,-.7),(-1.9,.15,.7),(-2.,1.2,1.05),(-2.,1.2,-1.05),2,BRZ);q((-1.9,.4,-.9),(1.4,.4,-.9),(1.4,.4,.9),(-1.9,.4,.9),2,ROO)
        for xx in(-1.2,-.2,.8):
            for e in(-.45,.45):cubo(xx,e,0,.35,.4,.4,1.15,2,(74,92,120) if (c+int(xx>0))%2 else (176,120,84));rev(xx,e,[(.16,1.15),(.05,1.45)],hx('d0a080'),5)
        luz3((-1.8,.62,1.08),(1.4,.7,1.08),.12,TUR,V)
ESTQ=((-12,23,11,6.5),(-90,10.5+6,8,5),(28,-20,12,5.5),(-34,-21,11,6),(-8,56,9,8),(70,-20,8,5),(-88,36,6,7),(38,-62,9,3.4))
def piso_s(): # dibujos del piso: cinta a cuadros, rosa de los vientos y rayas radiales
    def pinta(g,c,h=.2):
        for p in(getattr(g,'geoms',None) or [g]):
            if p.geom_type=='Polygon' and p.area>.3:k=p.representative_point();sect(k.x,k.y);techo(p,SUH+h,c)
    R2,C2=hx('8f3a35'),hx('d8cdb4')
    b=SUO.buffer(-16).difference(SUO.buffer(-18));E=SUO.buffer(-17).exterior;n=int(E.length//7)//2*2
    for i in range(n):
        p0=E.interpolate(i/n,normalized=True);p1=E.interpolate((i+1)/n,normalized=True);d=np.array([p1.x-p0.x,p1.y-p0.y]);d/=np.hypot(*d);m=np.array([-d[1],d[0]])*1.
        pinta(Polygon([(p0.x-m[0],p0.y-m[1]),(p1.x-m[0],p1.y-m[1]),(p1.x+m[0],p1.y+m[1]),(p0.x+m[0],p0.y+m[1])]).buffer(0),R2 if i%2 else C2)
    dentro=SUO.buffer(-18.6)
    for u,v,r0,r1,n in((66,-50,10.5,20,24),(-34,42,8,15,20),(-66,38,8,14,18),(-60,-46,15,20,24)):
        for k in range(0,n,2):
            f=lambda t,r:sP(u+r*np.cos(t),v+r*np.sin(t));t0,t1=2*np.pi*k/n,2*np.pi*(k+1)/n;pinta(Polygon([f(t0,r0),f(t1,r0),f(t1,r1),f(t0,r1)]).intersection(dentro),R2 if k%4 else C2)
    f=lambda t,r:sP(36+r*np.cos(t),6+r*np.sin(t)) # rosa de los vientos en la plaza central
    for k in range(16):
        t=2*np.pi*k/16;R_=15 if k%4==0 else 10.5 if k%2==0 else 7
        for e in(-1,1):pinta(Polygon([f(t,R_),f(t+e*np.pi/16,3.2),f(0,0)]).buffer(0).intersection(dentro),R2 if e<0 else C2,.2+.02*(k%4==0))
def plazas_s():
    global lod
    lod=0;piso_s()
    for lod in(0,1):
        cupula(-60,-46,14,0);cupula(-97,24,7.5,0)
        # fuentes, canteros con árboles, quioscos a rayas y farolas dobles
        for u,v,r in((96,-20,4.6),(-26,-38,4.),(-92,-16,3.6)):
            col3(u,v,[(r,0),(r,.7),(r-.4,.75)],CRE,14 if lod==0 else 8);sec_uv(u,v);techo(reg(*sP(u,v),r-.4,12),SUH+.6,(150,226,232));col3(u,v,[(.5,.5),(.3,2.4),(1.,2.6)],BRZ,7)
        for i,(u,v) in enumerate(((100,18),(104,2),(-18,26),(-18,62),(-52,62),(-85,48),(-86,-32),(-84,-62),(34,-74+2),(-34,-63),(-30,-58),(44,-24),(-44,20),(2,24),(56,26))):
            if circ.distance(Point(*sP(u,v)))<12 or any(((u-a)/(c+3))**2+((v-b)/(d+3))**2<1.15 for a,b,c,d in ESTQ):continue
            col3(u,v,[(2.2,0),(2.2,.6),(2.,.65)],ROJ if i%2 else CRE,9 if lod==0 else 6);x,z=sP(u,v);y=SUH+.5;cubo(x,z,0,.3,.3,y,y+3.,0,hx('8a7058'));s_=2.1
            for k in range(3 if lod==0 else 2):a=k*np.pi/3+i;dx,dz=np.cos(a)*s_,np.sin(a)*s_;q((x-dx,y+1.9,z-dz),(x+dx,y+1.9,z+dz),(x+dx,y+6.1,z+dz),(x-dx,y+6.1,z-dz),56,(215,240,190))
            if lod==0:mred(u,v,2.2,-1,2.)
        for i,(u,v) in enumerate(((88,18),(54,16),(-52,18),(-78,-14),(-8,18),(78,-24))):
            if circ.distance(Point(*sP(u,v)))<12:continue
            caja3(u-1.5,u+1.5,v-1.5,v+1.5,0,2.5,CRE);x,z=sP(u,v);sect(x,z);sombrilla(x,z,2.9,SUH+2.9,1.6,ROJ,CRE)
            if lod==0:aro3(u,v,2.5,2.7,AMC,.13,12);muro3(u-1.5,u+1.5,v-1.5,v+1.5,-1,3)
        # estanques con borde de bronce y juncos; el agua repite el turquesa de los flotadores
        for i,(u,v,a_,b_) in enumerate(ESTQ):
            x,z=sP(u,v);N=18 if lod==0 else 9;f=lambda t,k,h:S3(u+a_*k*np.cos(t)*(1+.12*np.sin(3*t+i)),v+b_*k*np.sin(t)*(1+.12*np.sin(3*t+i)),h);sect(x,z)
            for j in range(N):
                t0,t1=2*np.pi*j/N,2*np.pi*(j+1)/N;q(f(t1,1,.1),f(t0,1,.1),f(t0,1,.65),f(t1,1,.65),2,CRE);q(f(t1,1,.65),f(t0,1,.65),f(t0,.93,.65),f(t1,.93,.65),2,BRZ);q(f(t1,.94,.45),f(t0,.94,.45),f(t0,.0,.45),f(t1,.0,.45),62,(150,226,232))
            if lod==0:
                [luz3(f(2*np.pi*j/N,.95,.72),f(2*np.pi*(j+1)/N,.95,.72),.1,TUR) for j in range(N)];muro_h(SUH-1,SUH+2,Polygon([f(t,1.02,0)[::2] for t in np.arange(0,6.28,.5)]))
                for j in range(5):t=j*1.9+i;k_=f(t,.72,.5);[q((k_[0]-dx,k_[1],k_[2]-dz),(k_[0]+dx,k_[1],k_[2]+dz),(k_[0]+dx,k_[1]+1.5,k_[2]+dz),(k_[0]-dx,k_[1]+1.5,k_[2]-dz),47,(170,210,120)) for dx,dz in((.6,0),(0,.6))]
    lod=0;LA=[(95*np.cos(0)*0+u,v) for u,v in[(x,s*16.5) for x in range(-90,111,25) for s in(-1,1)]]
    g=SUO.buffer(-3.2).exterior;LA=[sP(u,v) for u,v in LA]+[g.interpolate(s).coords[0] for s in np.arange(6,g.length,26)];nf=0
    for x,z in LA:
        if any(Polygon(m[2]).buffer(.8).contains(Point(x,z)) for m in EXTRA_H) or circ.distance(Point(x,z))<11.8 or PIER.distance(Point(x,z))<3:continue
        sect(x,z)
        for lod in(0,1):
            rev(x,z,[(.3,SUH),(.16,SUH+.7),(.11,SUH+5.)],ACE,5)
            for e in(-1,1):rev(x+SUU[0]*e*.7,z+SUU[1]*e*.7,[(.1,SUH+4.6),(.36,SUH+4.9),(.3,SUH+5.5),(.05,SUH+5.7)],BRZ,5);viga((x,SUH+4.7,z),(x+SUU[0]*e*.7,SUH+4.7,z+SUU[1]*e*.7),.1,BRZ)
        lod=0;[anillo3(None,.34,SUH+5.2,AMC,.28,6,x+SUU[0]*e*.7,z+SUU[1]*e*.7) for e in(-1,1)];nf+=1;muro_h(SUH-1,SUH+5,Point(x,z).buffer(.3,quad_segs=1))
    print('sudestada: farolas',nf)
def sudestada():
    global lod
    plataforma();TRV=muelle();rueda_tiempo(4,-46);aerostatos(66,-50);piston(-34,42,34,0.);piston(-66,38,29,2.4);corriente();pampero();plazas_s()
    Q,L=recorrido(TRV,1.5);VIAS_M.append(dict(p=Q,v=np.minimum(7.,1+np.minimum(np.arange(len(Q)),len(Q)-1-np.arange(len(Q)))*.35),pausa=-1,espera=4.,vaiven=1));w=len(VIAS_M)-1
    for c in range(2):
        V=giro((0,0,0),'t',1.);VIV[-1]['ex']=[w,-c*8.4,0];en_giro();cubo(0,0,0,7.9,2.3,.3,1.3,2,ROJ,2,ROJ);cubo(0,0,0,7.7,2.2,1.3,2.5,18,(255,236,200));cubo(0,0,0,8.,2.4,2.5,2.9,2,CRE,2,ROJ);cubo(0,0,0,6.,1.4,2.9,3.2,2,ACC)
        for e in(-1,1):luz3((-3.8,1.25,e*1.22),(3.8,1.25,e*1.22),.1,AMC,V);luz3((-3.6,.2,e*.9),(3.6,.2,e*.9),.22,TUR,V)
    lod=0;print('sudestada: piezas',len(VIV),'recorridos',[round(len(k['p'])*1.5) for k in VIAS_M])
