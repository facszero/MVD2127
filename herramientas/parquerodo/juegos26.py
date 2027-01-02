# Juegos del Parque Rodó como están desde 2026. Lugares: OpenStreetMap y ortofoto IDE; cuáles son, colores y orden: recorrido en video indicado por Fernando.
# Formas propias, sin logotipos. El trazado de la montaña rusa es una interpretación: estación, trepada, rizo y tirabuzón dentro de 42 x 25 m.
CEL=hx('2f9fd0');CEO=hx('1f6fa8');BLA=hx('eef1f2');NAR=hx('e8792c');AMA=hx('f0bd2e');ROS=hx('c8322f');NEG=hx('2b2d31');TAB=hx('7d848a')
def letrero(x,z,nx,nz,y,t,col,u=.28,marco=None,patas=0): # cartel suelto que mira hacia (nx,nz)
    global lod
    l=np.hypot(nx,nz);nx,nz=nx/l,nz/l;w=len(t)*6*u/2+1.;A_,B_=(x-nz*w,z+nx*w),(x+nz*w,z-nx*w);C=Cara(A_,B_);C=C if C.n[0]*nx+C.n[1]*nz>0 else Cara(B_,A_);sect(x,z);lod=0
    cartel(C,C.L/2,y,t,col,u=u,n=.45,marco=marco)
    if patas:
        for k in(.8,C.L-.8):v=C.p(k,0,0);viga((v[0],patas,v[2]),(v[0],y+7*u,v[2]),.22,NEG)
    return C
def reja_(pts,y,h=1.15,c=NEG): # baranda perimetral: dos largueros y parantes
    for a,b in zip(pts,pts[1:]):
        L=np.hypot(a[0]-b[0],a[1]-b[1]);n=max(1,int(L/1.9))
        for dy in(h,.25):viga((a[0],y+dy,a[1]),(b[0],y+dy,b[1]),.09,c)
        for k in range(n+1):t=k/n;X,Z_=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t;viga((X,y,Z_),(X,y+h,Z_),.09,c)
def jetloop():
    global lod
    cx,cz=-180.,-708.;ax,az=.511,.86;J=lambda a,b:(cx+ax*a+az*b,cz+az*a-ax*b);y=max(suelo(*J(a,b)) for a in(-20,0,20) for b in(-11,0,11))+.1;P3=lambda a,b,h:(J(a,b)[0],y+h,J(a,b)[1]);B=orient(Polygon([J(-21,-12.4),J(21,-12.4),J(21,12.4),J(-21,12.4)]))
    sect(cx,cz)
    for lod in(0,1):prisma(list(B.exterior.coords)[:-1],y-1.6,y,hx('5a5d61'),41)
    # recorrido: (a, b, altura, vertical hacia b, vertical hacia arriba)
    v3=lambda da,db,dh:(ax*da+az*db,dh,az*da-ax*db)
    def tramo(C,n=14):Q=suave_c(C,n);return [(*P3(*q_),None) for q_ in Q]
    T1=tramo([(17.2,9,1.5),(17.2,2,1.5),(17.2,-4.5,1.5),(15.6,-8.9,1.55),(11.5,-10.4,1.9),(7,-10.4,4.2),(0,-10.4,8.1),(-6.5,-10.4,11.1),(-10.5,-10.2,11.5),(-15,-8.6,11.1),(-18.2,-4.2,10.2),(-18.4,1,8.8),(-17,4.6,6.),(-13.5,6.1,2.9),(-9.5,6.3,1.55)])
    R=4.3;LO=[]
    for th in np.linspace(0,2*np.pi,44)[1:-1]:
        a=-6.+R*.9*np.sin(th);b=6.4+2.9*th/(2*np.pi);h=1.5+R-R*np.cos(th);LO.append((*P3(a,b,h),v3(-np.sin(th)*.9,0,np.cos(th))))
    T2=tramo([(-2.5,9.4,1.55),(2.5,9.6,2.9),(7.,9.2,5.2),(11.,6.6,6.9),(12.6,2.4,7.5),(11.6,-2.2,7.5),(8.2,-4.9,7.)])
    CO=[]
    for t in np.linspace(0,1,40)[1:-1]:
        f=2*np.pi*(t-np.sin(2*np.pi*t)/(2*np.pi)*.35);a=7.-13.5*t;r=1.5;CO.append((*P3(a,-4.9+r*np.sin(f),5.4-r*np.cos(f)+1.5-1.6*t),v3(0,-np.sin(f),np.cos(f))))
    T3=tramo([(-8.6,-4.8,5.2),(-12.2,-3.4,4.9),(-14.2,-.4,4.2),(-12.4,2.4,3.4),(-7.5,3.,3.),(0,2.2,2.9),(6,2.3,2.6),(10.2,4.4,2.1),(12.6,8.,1.7),(15.,10.8,1.5)])
    P=[];X=np.array([p[:3] for p in T1+LO+T2+CO+T3]);t=np.gradient(X,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;k=np.gradient(t,axis=0)/(np.linalg.norm(np.gradient(X,axis=0),axis=1)[:,None]+1e-9);k[:,1]=0
    from scipy.ndimage import gaussian_filter1d as g1
    k=g1(k,5,axis=0)
    for i,p in enumerate(T1+LO+T2+CO+T3):P.append((*p[:3],*(p[3] if p[3] is not None else np.array([0,1.,0])+np.clip(k[i]*3.2,-.8,.8))))
    P.append(P[0]);P=np.array(P);P[:,3:]=g1(P[:,3:],2.2,axis=0,mode='wrap');Q,L=recorrido(P,.75);n=len(Q);T_=np.roll(Q[:,:3],-1,0)-np.roll(Q[:,:3],1,0);T_/=np.linalg.norm(T_,axis=1)[:,None];B_=np.cross(T_,Q[:,3:]);B_/=np.linalg.norm(B_,axis=1)[:,None];N_=np.cross(B_,T_);Q[:,3:]=N_
    for lod in(0,1):
        st=2 if lod==0 else 4
        for i in range(0,n,st):
            j=(i+st)%n;a,b=Q[i],Q[j];sect(a[0],a[2])
            if lod==0:
                for e in(-1,1):viga(a[:3]+B_[i]*e*.5,b[:3]+B_[j]*e*.5,.2,CEL)
                viga(a[:3]-a[3:]*.42,b[:3]-b[3:]*.42,.3,CEO);viga(a[:3]-B_[i]*.5,a[:3]+B_[i]*.5,.12,CEL)
            else:viga(a[:3]-a[3:]*.2,b[:3]-b[3:]*.2,.9,CEL,2,.5)
        ul=-9 # apoyos blancos en V
        for i in range(0,n,2):
            x,yy,z=Q[i,:3];h=yy-y
            if (i-ul)*.75<5.2 or h<2.3 or Q[i,4]<.55:continue
            if min((np.hypot(Q[j,0]-x,Q[j,2]-z) for j in range(n) if min((i-j)%n,(j-i)%n)>12 and Q[j,1]<yy-1),default=9)<1.3:continue
            ul=i;sect(x,z);b_=B_[i]*np.array([1,0,1]);w=.5+h*.13
            for e in(-1,1):viga((x+b_[0]*e*w,y,z+b_[2]*e*w),(x+b_[0]*e*.25,yy-.5,z+b_[2]*e*.25),.34,BLA)
        a0,a1,b0,b1=15.1,20.4,-4.6,9.6;sect(*J(17,2)) # estación: andén alto, techo celeste plano
        E=lambda a0,a1,b0,b1,h0,h1,c:prisma(list(orient(Polygon([J(a0,b0),J(a1,b0),J(a1,b1),J(a0,b1)])).exterior.coords)[:-1],y+h0,y+h1,c,2)
        E(18.3,a1,b0,b1,0,1.5,BLA);E(a0-1.1,a0+.9,b0,b1,0,1.5,BLA);E(a0-1.3,a1+.4,b0-.5,b1+.5,4.6,4.95,CEL)
        for b in np.linspace(b0,b1,5):
            for a in(a0-1.,a1):viga(P3(a,b,0),P3(a,b,4.6),.2,CEO)
        for b in(b0-1.2,):E(18.5,a1,b-1.4,b0,0,.75,CEO)
        viga(P3(7,-11.3,4.1),P3(-10,-11.3,12.2),.1,CEO) # pasarela de la trepada
        for k in range(7):t_=k/6;a=7-17*t_;h=4.2+7.4*t_;viga(P3(a,-11.3,h-.9),P3(a,-11.3,h),.08,CEO);viga(P3(a,-10.9,h-1.),P3(a,-11.4,h-1.),.5,CEO,2,.1)
    lod=0;c_=[k for k in B.exterior.coords];reja_([J(-20.8,-12.2),J(20.8,-12.2),J(20.8,12.2),J(-20.8,12.2),J(-20.8,-12.2)],y);muro_h(y-2,y+1.3,B)
    m=J(20.9,2.5);letrero(m[0]+.2,m[1]+.3,ax,az,y+5.3,'JETLOOP',(255,80,70),.26,NEO[2])
    for i in range(0,n,4):a,b=Q[i],Q[(i+4)%n];luz3(a[:3]-a[3:]*.68,b[:3]-b[3:]*.68,.11,NEO[2] if (i//4)%3 else (235,240,255))
    yy=Q[:,1];im=int(np.argmax(yy));s0=J(17.2,-2.2);st0=int(np.argmin(np.hypot(Q[:,0]-s0[0],Q[:,2]-s0[1])+abs(yy-y-1.5)*3));v_=np.sqrt(np.maximum(20,2*9.8*(yy.max()+1.3-yy)*.62))
    for k_ in range(n):
        d1=(k_-st0)%n;d2=(st0-k_)%n
        if d1<=(im-st0)%n+6:v_[k_]=3.4
        if d1<10:v_[k_]=min(v_[k_],.8+d1*.3)
        if d2<36:v_[k_]=min(v_[k_],.9+d2*.3)
    VIAS_M.append(dict(p=Q,v=v_,pausa=st0,espera=6.,vaiven=0));w=len(VIAS_M)-1
    for c in range(6):
        V=giro((0,0,0),'t',1.);VIV[-1]['ex']=[w,-c*2.05,0];en_giro()
        cubo(0,0,0,1.85,1.25,.12,.62,2,BLA)
        for k in range(3):cubo(-.55+k*.5,0,0,.2,1.3,.14,.6,2,CEL)
        if c==0:
            for e in(-1,1):q((.9,.15,.6*e),(1.9,.12,.25*e),(1.75,.5,.25*e),(.9,.7,.6*e),2,CEL);q((1.9,.12,.25*e),(.9,.15,.6*e),(.9,.7,.6*e),(1.75,.5,.25*e),2,CEL)
            q((.9,.7,-.6),(.9,.7,.6),(1.75,.5,.25),(1.75,.5,-.25),2,BLA);q((1.9,.12,-.25),(1.75,.5,-.25),(1.75,.5,.25),(1.9,.12,.25),2,BLA)
        for e in(-.32,.32):cubo(-.3,e,0,.35,.52,.6,1.72,2,BLA);cubo(-.1,e,0,.3,.36,.62,1.3,2,(74,92,120) if (c+int(e>0))%2 else (150,112,90));cubo(-.08,e,0,.24,.24,1.3,1.56,2,(168,128,100))
        for e in(-1,1):luz3((-.9,.1,e*.64),(.9,.1,e*.64),.07,NEO[2],V)
    print('jetloop: largo',round(L if np.isscalar(L) else n*.75),'alto',round(float(yy.max()-y),1),'apoyo sobre',y)
def torre_caida(x,z,H=29.):
    global lod
    y=suelo(x,z);sect(x,z);A_=.95
    for lod in(0,1):
        prisma(list(orient(reg(x,z,4.2,4,.785)).exterior.coords)[:-1],y-.6,y+.9,hx('3c5f8c'),2)
        for e,f in((-1,-1),(1,-1),(1,1),(-1,1)):viga((x+e*A_,y+.9,z+f*A_),(x+e*A_,y+H,z+f*A_),.3,CEO if e*f>0 else ROS)
        m=15 if lod==0 else 5
        for k in range(m):
            h0,h1=y+.9+(H-.9)*k/m,y+.9+(H-.9)*(k+1)/m
            for (e,f),(g_,l_) in zip(((-1,-1),(1,-1),(1,1),(-1,1)),((1,-1),(1,1),(-1,1),(-1,-1))):
                viga((x+e*A_,h0,z+f*A_),(x+g_*A_,h1,z+l_*A_),.13 if lod==0 else .25,ROS if k%2 else CEO)
                if lod==0:viga((x+e*A_,h1,z+f*A_),(x+g_*A_,h1,z+l_*A_),.12,CEO)
        rev(x,z,[(1.3,y+H-.4),(2.3,y+H+.3),(2.3,y+H+1.5),(1.,y+H+2.1),(.1,y+H+2.5)],ROS,8)
    lod=0;muro_h(y-1,y+3,Point(x,z).buffer(4.4,quad_segs=2));e_=5.2;reja_([(x-e_,z-e_),(x+e_,z-e_),(x+e_,z+e_),(x-e_,z+e_),(x-e_,z-e_)],y)
    for e,f in((-1,-1),(1,-1),(1,1),(-1,1)):luz3((x+e*1.2,y+1,z+f*1.2),(x+e*1.2,y+H,z+f*1.2),.17,NEO[0] if e*f>0 else NEO[2])
    anillo3(None,2.38,y+H+.9,NEO[1],.24,8,x,z);luz3((x,y+H+2.5,z),(x,y+H+3.6,z),.2,(255,60,60))
    V=giro((x,y+2.1,z),'s',1.);VIV[-1]['ex']=[H-5.,.3,0];en_giro()
    for (r0,h0),(r1,h1) in zip(((1.35,-.5),(2.1,-.5),(2.1,.3),(1.35,.3)),((2.1,-.5),(2.1,.3),(1.35,.3),(1.35,-.5))):
        for k in range(12):f=lambda t,r,h:(r*np.cos(t),h,r*np.sin(t));a,b=2*np.pi*k/12,2*np.pi*(k+1)/12;q(f(b,r0,h0),f(a,r0,h0),f(a,r1,h1),f(b,r1,h1),2,ROS if k%2 else AMA)
    for k in range(12):a=2*np.pi*k/12;X,Z_=2.3*np.cos(a),2.3*np.sin(a);cubo(X,Z_,a,.5,.6,-.4,1.25,2,NEG);cubo(X*1.12,Z_*1.12,a,.35,.42,0,.95,2,(150,112,90) if k%2 else (74,92,120))
    anillo3(V,2.75,-.5,NEO[1],.14,12)
    letrero(x+5.3,z,1,0,y+2.2,'TORRE',NEO[1],.17,NEO[0],y)
def ufo(x,z,rum,L_=27.): # medio tubo con plato de motos que va y viene
    global lod
    k,s=np.cos(rum),np.sin(rum);y=max(suelo(x+k*a,z+s*a) for a in(-12,0,12))+.1;P_=lambda u,v,h:(x+k*u-s*v,y+h,z+s*u+k*v);hv=lambda u:1.1+7.*(abs(u)/(L_/2))**2.4;B=orient(Polygon([P_(u,v,0)[::2] for u,v in((-14,-4.5),(14,-4.5),(14,4.5),(-14,4.5))]));U=np.linspace(-L_/2,L_/2,27)
    sect(x,z)
    for lod in(0,1):
        prisma(list(B.exterior.coords)[:-1],y-1.2,y,hx('5a5d61'),41);W=U if lod==0 else U[::2]
        for e in(-1,1):
            for a,b in zip(W,W[1:]):viga(P_(a,e*1.5,hv(a)),P_(b,e*1.5,hv(b)),.34,AMA)
            for u in(-11.6,11.6):
                viga(P_(u,e*1.5,hv(u)-.2),P_(u*.78,e*2.6,0),.34,AMA);viga(P_(u,e*1.5,hv(u)-.2),P_(u*1.14,e*2.6,0),.34,AMA)
                if lod==0:viga(P_(u*.9,e*2.1,2.4),P_(u*1.08,e*2.1,2.4),.18,CEO)
        if lod==0:
            for a in W[1::1]:viga(P_(a,-1.5,hv(a)),P_(a,1.5,hv(a)),.17,CEO)
        prisma([P_(u,v,0)[::2] for u,v in ((-9,2.9),(9,2.9),(9,4.3),(-9,4.3))],y,y+1.,CEO,2)
    lod=0;muro_h(y-2,y+2,B);reja_([P_(u,v,0)[::2] for u,v in((-14,-4.5),(14,-4.5),(14,4.5),(-14,4.5),(-14,-4.5))],y,c=CEO)
    for e in(-1,1):
        for a,b in zip(U,U[1:]):luz3(P_(a,e*1.75,hv(a)),P_(b,e*1.75,hv(b)),.15,NEO[1] if int((a+20)*.5)%2 else NEO[2])
    W=np.linspace(-9.6,9.6,40);Q,L=recorrido([(*P_(u,0,hv(u)+.75),0,1,0) for u in W],.5);T_=np.gradient(Q[:,:3],axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None];lat=np.array([-s,0,k]);N_=np.cross(lat,T_);N_*=np.sign(N_[:,1])[:,None];Q[:,3:]=N_;yy=Q[:,1];v_=np.maximum(.7,np.sqrt(np.maximum(0,2*9.8*(yy.max()+.02-yy)*.5)))
    VIAS_M.append(dict(p=Q,v=v_,pausa=-1,espera=.1,vaiven=1));w=len(VIAS_M)-1;V=giro((0,0,0),'t',1.);VIV[-1]['ex']=[w,0,0];en_giro();N=20;f=lambda t,r,h:(r*np.cos(t),h,r*np.sin(t));PR=[(1.2,-.3),(2.6,-.1),(3.7,.5),(3.9,1.),(2.6,1.35),(1.2,1.75),(.05,1.9)];CO=[CEO,NAR,CEO,AMA,CEO,ROS]
    for i,((r0,h0),(r1,h1)) in enumerate(zip(PR,PR[1:])):
        for j in range(N):a,b=2*np.pi*j/N,2*np.pi*(j+1)/N;q(f(b,r0,h0),f(a,r0,h0),f(a,r1,h1),f(b,r1,h1),2,NAR if (j+i)%7 in(0,1) and i in(1,2,3) else CO[i])
    for j in range(N):a=2*np.pi*j/N;luz3(f(a,3.95,.75),f(a+.12,3.95,.75),.2,(255,255,255) if j%2 else NEO[1],V);luz3(f(a,3.1,.25),f(a+.12,3.1,.25),.2,(255,255,255),V)
    for j in range(12):a=2*np.pi*j/12;X,Z_=3.1*np.cos(a),3.1*np.sin(a);cubo(X,Z_,a+np.pi/2,1.2,.42,1.3,1.85,2,PIN[j%5]);cubo(X,Z_,a+np.pi/2,.4,.45,1.85,2.65,2,(74,92,120) if j%2 else (150,112,90));cubo(X,Z_,a+np.pi/2,.26,.26,2.65,2.9,2,(168,128,100))
    c=P_(11.,4.8,0);letrero(c[0],c[2],c[0]-P_(11,0,0)[0],c[2]-P_(11,0,0)[2],y+1.7,'UFO',NEO[2],.22,NEO[1],y)
def saltamontes(x,z,r=8.):
    global lod
    y=base_(x,z,r,AMA,1.5,0);sect(x,z);n=6
    for lod in(0,1):
        m=24 if lod==0 else 12;y0=y-1.5
        for j in range(m): # zócalo amarillo con zigzag rojo
            a,b=2*np.pi*j/m,2*np.pi*(j+1)/m;f=lambda t,h,o=.05:(x+(r+o)*np.cos(t),h,z+(r+o)*np.sin(t));c=(a+b)/2
            if lod==0:viga(f(a,y0+.35),f(c,y0+1.15),.2,ROS);viga(f(c,y0+1.15),f(b,y0+.35),.2,ROS)
        rev(x,z,[(1.5,y),(1.1,y+1.2),(.8,y+2.2)],CEO,8)
    lod=0;[reja_([(x+r*np.cos(a),z+r*np.sin(a)),(x+r*np.cos(a+.45),z+r*np.sin(a+.45))],y,1.2,BLA) for a in np.arange(0,5.9,.45)]
    for g in(0,1): # dos tandas de brazos que suben a destiempo
        V=giro((x,y+2.,z),'y',.85);en_giro()
        if g==0:rev(0,0,[(1.3,-.2),(1.5,.5),(.8,1.2),(.1,2.2)],ROS,8)
        for j in range(3):
            a=2*np.pi*(j*2+g)/n;k,s=np.cos(a),np.sin(a);h=1.2+2.3*g;R=r*.72;viga((.9*k,.3,.9*s),(R*k,h-.5,R*s),.42,ROS);viga((.9*k,-.6,.9*s),(R*.6*k,h*.6-.5,R*.6*s),.24,hx('5a3f8c'));luz3((1.2*k,.6,1.2*s),(R*k,h-.2,R*s),.15,NEO[1],V)
            X,Z_=R*k,R*s;cubo(X,Z_,a,1.5,2.5,h-.5,h+.35,2,NAR);cubo(X,Z_,a,1.55,2.55,h-.15,h+.05,2,AMA);cubo(X-k*.65,Z_-s*.65,a,.2,2.5,h+.35,h+1.35,2,ROS)
            for e in(-.75,0,.75):cubo(X-s*e,Z_+k*e,a,.4,.45,h+.35,h+1.15,2,(74,92,120) if (j+g)%2 else (150,112,90));cubo(X-s*e,Z_+k*e,a,.27,.27,h+1.15,h+1.42,2,(168,128,100))
    c=(x+r*.76,z+r*.76);letrero(*c,1,1,y+1.7,'SALTAMONTES',NEO[1],.12,NEO[0],y-1)
def spin(x,z,rum): # dos torres amarillas y rojas con una hamaca que da vueltas entre ellas
    global lod
    y=suelo(x,z);sect(x,z);k,s=np.cos(rum),np.sin(rum);P_=lambda u,v,h:(x+k*u-s*v,y+h,z+s*u+k*v);B=orient(Polygon([P_(u,v,0)[::2] for u,v in((-4.6,-4.6),(4.6,-4.6),(4.6,4.6),(-4.6,4.6))]));H=6.6
    for lod in(0,1):
        prisma(list(B.exterior.coords)[:-1],y-.8,y+1.1,CEO,2)
        for e in(-1,1):
            for u in(-2.2,2.2):viga(P_(u,e*3.7,1.1),P_(0,e*3.4,H),.42,AMA)
            viga(P_(0,e*3.4,H-.4),P_(0,e*3.4,H+2.),.5,ROS);viga(P_(-1.1,e*3.55,3.6),P_(1.1,e*3.55,3.6),.25,ROS);m=P_(0,e*3.4,0);rev(m[0],m[2],[(.05,y+H+1.9),(.5,y+H+2.3),(.5,y+H+2.7),(.05,y+H+3.1)],ROS,8)
    lod=0;muro_h(y-1,y+3,B);reja_([P_(u,v,0)[::2] for u,v in((-4.5,-4.5),(4.5,-4.5),(4.5,4.5),(-4.5,4.5),(-4.5,-4.5))],y+1.1,1.1,BLA)
    for e in(-1,1):
        for u in(-2.2,2.2):luz3(P_(u,e*3.95,1.3),P_(0,e*3.65,H),.14,NEO[0])
    V=giro(P_(0,0,H),'p',1.15,rum);en_giro()
    for e in(-1,1):viga((0,1.2,e*3.),(0,-3.6,e*3.),.35,AMA);luz3((.25,1.,e*3.),(.25,-3.5,e*3.),.12,NEO[1],V)
    cubo(0,0,0,1.5,6.,-4.2,-3.6,2,ROS);cubo(-.6,0,0,.25,6.,-3.6,-2.5,2,CEO)
    for j in range(7):e=-2.6+j*.87;cubo(-.2,e,0,.45,.5,-3.6,-2.8,2,(74,92,120) if j%2 else (150,112,90));cubo(-.2,e,0,.28,.28,-2.8,-2.52,2,(168,128,100))
    luz3((.78,-3.9,-3.),(.78,-3.9,3.),.15,NEO[2],V);c=P_(0,5.,0);letrero(c[0],c[2],c[0]-x,c[2]-z,y+1.5,'SPIN',NEO[1],.17,NEO[0],y)
def casa_terror():
    """casona de tablas grises, dos plantas, con techos negros y galería; reemplaza al Tren Fantasma"""
    global lod
    R=orient(Polygon([(-164.9,-591.5),(-162.6,-606.),(-138.4,-602.2),(-140.2,-587.6)]));y=min(suelo(*k) for k in R.exterior.coords);co=list(R.exterior.coords);sect(-151,-597);F=max([Cara(a,b) for a,b in zip(co,co[1:])],key=lambda C:C.n[1]*C.L);L=F.L;h=6.1;TE=hx('25272b')
    def tablas(u0,u1,y0,y1,n_): # tablones con juntas
        m=int((y1-y0)/.42)
        for k in range(m):F.r4(u0,u1,y0+(y1-y0)*k/m+.03,y0+(y1-y0)*(k+1)/m,46,osc(TAB,.82+.3*((k*7+int(u0*3))%5)/5),n_)
        F.r4(u0,u1,y0,y1,2,osc(TAB,.45),n_-.02)
    def manzarda(C,u0,u1,n0,n1,yb,al,d):
        f=lambda u,n,h_:C.p(u,h_,n);a=[(u0,n1),(u1,n1),(u1,n0),(u0,n0)];c_=[(u0+d,n1-d),(u1-d,n1-d),(u1-d,n0+d),(u0+d,n0+d)]
        for i in range(4):j=(i+1)%4;A_,B_,D_,E_=f(*a[i],yb),f(*a[j],yb),f(*c_[j],yb+al),f(*c_[i],yb+al);q(A_,B_,D_,E_,46,TE);q(B_,A_,E_,D_,46,TE)
        q(*[f(*k,yb+al) for k in c_],2,osc(TE,1.3));q(*[f(*k,yb+al) for k in c_[::-1]],2,osc(TE,1.3))
    for lod in(0,1):
        nave(R,y-.5,y+h,y+h+1.5,liso(osc(TAB,.8)),TE,46)
        T_=((.4,6.,.9,h+.9),(L*.36,L*.66,1.7,h+1.7),(L-6.2,L-.3,1.1,h+1.3)) # dos cuerpos laterales y el central
        for i,(u0,u1,n_,ht) in enumerate(T_):
            if lod==0 and i!=1:tablas(u0,u1,y,y+ht,n_)
            elif lod==0:tablas(u0,u1,y+h-.6,y+ht,n_)
            else:F.r4(u0,u1,y,y+ht,2,TAB,n_)
            for uu in(u0,u1):
                a,b=F.p(uu,y,0),F.p(uu,y,n_);q(a,b,(b[0],y+ht,b[2]),(a[0],y+ht,a[2]),46,osc(TAB,.7));q(b,a,(a[0],y+ht,a[2]),(b[0],y+ht,b[2]),46,osc(TAB,.7))
            manzarda(F,u0-.35,u1+.35,-3.2,n_+.35,y+ht,2.6,1.)
        for u0,u1 in((6.,L*.36),(L*.66,L-6.2)):
            if lod==0:tablas(u0,u1,y,y+h,.12)
            F.caja(u0,u1,y+3.05,y+3.25,1.5,osc(TAB,.6),46) # galería
            if lod==0:
                for k in range(int((u1-u0)/.5)):a=F.p(u0+.25+k*.5,0,1.42);viga((a[0],y+3.25,a[2]),(a[0],y+4.15,a[2]),.07,osc(TAB,.55))
                viga(F.p(u0,y+4.2,1.42),F.p(u1,y+4.2,1.42),.12,osc(TAB,.55))
                for k in np.linspace(u0+.3,u1-.3,3):viga(F.p(k,y,1.42),F.p(k,y+3.05,1.42),.2,osc(TAB,.55))
    lod=0
    def vent(u,yb,w,a_,n_,luz=0):F.r4(u-w/2-.12,u+w/2+.12,yb-.12,yb+a_+.12,2,osc(TAB,1.35),n_+.03);F.r4(u-w/2,u+w/2,yb,yb+a_,2,(20,20,26),n_+.05);(en_(F,u-w/2+.1,u+w/2-.1,yb+.1,yb+a_-.1,n_+.07,(120,150,60)) if luz else None);[F.r4(u-w/2,u+w/2,yb+a_/2-.04,yb+a_/2+.04,2,osc(TAB,1.2),n_+.1),F.r4(u-.04,u+.04,yb,yb+a_,2,osc(TAB,1.2),n_+.1)]
    for i,(u,yb,w,n_) in enumerate(((2.2,y+.9,1.3,.9),(4.3,y+4.3,1.2,.9),(2.,y+4.1,1.,.9),(L-4.7,y+.9,1.3,1.1),(L-1.9,y+1.1,1.2,1.1),(L-4.3,y+4.5,1.2,1.1),(L-2.,y+4.3,1.,1.1),(7.6,y+4.3,1.,.12),(L-7.7,y+4.3,1.,.12))):vent(u,yb,w,1.5,n_,i%2)
    a,b=L*.36,L*.66;F.r4(a+.3,b-.3,y+2.9,y+h-.7,58,(120,140,150),1.66);F.caja(a,b,y+2.7,y+2.95,1.75,osc(TAB,.55),46)
    for k in np.linspace(a+.3,b-.3,4):viga(F.p(k,y,1.7),F.p(k,y+h,1.7),.26,osc(TAB,.6))
    for k,xm in enumerate((a+(b-a)*.28,a+(b-a)*.72)):F.r4(xm-1.05,xm+1.05,y+.05,y+2.5,2,(8,8,12),.2);en_(F,xm-.9,xm+.9,y+2.3,y+2.42,.24,(150,40,40))
    cartel(F,(a+b)/2,y+h+.1,'LA CASA DEL TERROR',(150,230,110),u=(b-a-1)/(18*6),n=1.85,marco=NEO[4])
    for u,n_ in((.4,1.),(6.,1.),(L-6.2,1.2),(L-.3,1.2)):luz3(F.p(u,y+.2,n_),F.p(u,y+h+.8,n_),.13,NEO[4])
    muro_h(y-1,y+h+3,unary_union([R,orient(Polygon([F.p(*k)[::2] for k in((0,0,-1),(0,0,1.7),(L,0,1.7),(L,0,-1))]))]))
def gusano(x,z,r=7.7):
    global lod
    y=base_(x,z,r,hx('3c6e4a'),.9,0);sect(x,z);N=30;hg=lambda t:y+1.2+.9*np.sin(2*t);rr=r-1.5
    for lod in(0,1):
        for k in range(N if lod==0 else 15):
            m=N if lod==0 else 15;a,b=2*np.pi*k/m,2*np.pi*(k+1)/m
            for r_ in((rr-.6,rr+.6) if lod==0 else (rr,)):viga((x+r_*np.cos(a),hg(a),z+r_*np.sin(a)),(x+r_*np.cos(b),hg(b),z+r_*np.sin(b)),.2,BLA)
            if k%3==0:rev(x+rr*np.cos(a),z+rr*np.sin(a),[(.13,y-.3),(.13,hg(a))],NAR,4)
            C=Cara((x+(r+.06)*np.cos(b),z+(r+.06)*np.sin(b)),(x+(r+.06)*np.cos(a),z+(r+.06)*np.sin(a)));C=C if C.n[0]*np.cos(a)+C.n[1]*np.sin(a)>0 else Cara((x+(r+.06)*np.cos(a),z+(r+.06)*np.sin(a)),(x+(r+.06)*np.cos(b),z+(r+.06)*np.sin(b)))
            C.r4(0,C.L,y-.85,y-.45,2,(70,130,70),.02);C.r4(0,C.L,y-.45,y-.05,2,(110,180,200) if k%5 else (230,240,245),.02) # mural: pradera, cascadas y flores
            if lod==0 and k%2:C.r4(C.L*.3,C.L*.7,y-.7,y-.25,2,(ROS,AMA,NAR,hx('e87aa8'))[k//2%4],.04)
        for k in range(10):a=np.pi*.62+k*.15;b=a+.15;sect(x,z);p0,p1=[(x+(r-.1)*np.cos(t),z+(r-.1)*np.sin(t)) for t in(a,b)];q((p0[0],y,p0[1]),(p1[0],y,p1[1]),(p1[0],y+4.2,p1[1]),(p0[0],y+4.2,p0[1]),46,hx('33415c'));q((p1[0],y,p1[1]),(p0[0],y,p0[1]),(p0[0],y+4.2,p0[1]),(p1[0],y+4.2,p1[1]),46,hx('33415c'))
    lod=0;[reja_([(x+(r-.15)*np.cos(a),z+(r-.15)*np.sin(a)),(x+(r-.15)*np.cos(a+.4),z+(r-.15)*np.sin(a+.4))],y,1.1,AMA) for a in np.arange(-1.6,1.9,.4)]
    for k in range(N):a,b=2*np.pi*k/N,2*np.pi*(k+1)/N;luz3((x+(rr+.85)*np.cos(a),hg(a),z+(rr+.85)*np.sin(a)),(x+(rr+.85)*np.cos(b),hg(b),z+(rr+.85)*np.sin(b)),.13,NEO[1] if k%2 else NEO[5])
    an=np.pi*.62+.75;letrero(x+(r-.9)*np.cos(an),z+(r-.9)*np.sin(an),-np.cos(an),-np.sin(an),y+4.1,'GUSANO LOCO',NEO[1],.2,NEO[3])
    T=np.linspace(0,2*np.pi,60);Q,L=recorrido([(x+rr*np.cos(t),hg(t)+.1,z+rr*np.sin(t),0,1,0) for t in T],.5);VIAS_M.append(dict(p=Q,v=np.full(len(Q),4.6),pausa=-1,espera=0,vaiven=0));w=len(VIAS_M)-1
    for k in range(15): # anillos amarillos con franja roja; adelante la cabeza con antenas
        V=giro((0,0,0),'t',1.);VIV[-1]['ex']=[w,-k*1.02,0];en_giro()
        pr=[(-.5,.5),(-.45,.86),(-.15,.98),(.15,.98),(.45,.86),(.5,.5)] if k else [(-.6,.5),(-.4,1.),(.2,1.1),(.7,.85),(.95,.35),(1.02,.02)];m=9
        for i,((x0,r0),(x1,r1)) in enumerate(zip(pr,pr[1:])):
            for j in range(m):f=lambda t,X,R_:(X,.95+R_*np.sin(t),R_*np.cos(t));a,b=2*np.pi*j/m,2*np.pi*(j+1)/m;q(f(a,x0,r0),f(a,x1,r1),f(b,x1,r1),f(b,x0,r0),2,AMA if i!=2 or not k else ROS);
        if k==0:
            for e in(-1,1):cubo(.78,e*.38,0,.2,.34,1.25,1.7,2,BLA);cubo(.88,e*.38,0,.14,.18,1.35,1.6,2,(30,110,60));viga((.1,1.9,e*.3),(.1,2.6,e*.55),.09,NEG);luz3((.1,2.55,e*.55),(.1,2.8,e*.55),.22,NEO[3],V)
            cubo(1.02,0,0,.2,.3,.95,1.2,2,ROS)
        else:cubo(0,0,0,.4,.5,1.6,2.25,2,(74,92,120) if k%2 else (150,112,90));cubo(0,0,0,.28,.28,2.25,2.52,2,(168,128,100))
def samba(x,z,r,nx,nz,titulo,casco,fondo): # plato con barandas y respaldo pintado: Mambo y Rock and Samba
    global lod
    disco(x,z,r,casco[0],casco[1],.95 if fondo else 1.15,0);V=VIV[-1]['neon'];N=22
    for j in range(N): # bancada corrida con gente alrededor del borde
        a=2*np.pi*(j+.5)/N;X,Y,Z_=(r*.9)*np.cos(a),.14*r*.9*np.cos(a),(r*.9)*np.sin(a);cubo(X,Z_,a,.5,r*.26,Y+.1,Y+.55,2,CEO)
        if j%3:cubo(X*.97,Z_*.97,a,.4,.45,Y+.55,Y+1.2,2,PIN[(j*3)%6]);cubo(X*.97,Z_*.97,a,.27,.27,Y+1.2,Y+1.48,2,(168,128,100))
        if j%2==0:luz3((X*1.13,Y-.0,Z_*1.13),(X*1.13,Y+.5,Z_*1.13),.3,NEO[1] if j%4 else (255,255,255),V)
    l=np.hypot(nx,nz);nx,nz=nx/l,nz/l;y=suelo(x,z);R=r+1.1;f=lambda u,n_:(x-nz*u-nx*n_,z+nx*u-nz*n_);COL=[hx('e8557a'),hx('f2b632'),hx('3fa7c9'),hx('7a4fb0'),hx('ef7f35'),hx('49a86a')];sect(x-nx*R,z-nz*R);w=R*.98;m=14
    for lod in(0,1):
        K=m if lod==0 else 7
        for k in range(K):
            u0,u1=-w+2*w*k/K,-w+2*w*(k+1)/K;n0,n1=R-.02*u0*u0*(1.6 if fondo else .6),R-.02*u1*u1*(1.6 if fondo else .6);a,b=f(u0,n0),f(u1,n1)
            if fondo:h0,h1,hp=5.6+.02*u0*u0,5.6+.02*u1*u1,1.5 # perfil de picos
            else:h0=h1=4.6;hp=0
            c=((a[0]+b[0])/2,(a[1]+b[1])/2);P=[(a[0],y+.4,a[1]),(b[0],y+.4,b[1]),(b[0],y+h1,b[1]),(c[0],y+(h0+h1)/2+hp,c[1]),(a[0],y+h0,a[1])]
            for s_ in(P,P[::-1]):
                q(s_[0],s_[1],s_[2],s_[4],2,COL[k%6]) if s_ is P else q(s_[0],s_[2],s_[3],s_[4],2,osc(COL[k%6],.5))
                if hp:q(P[4],P[2],P[3],P[3],2,COL[(k+1)%6]) if s_ is P else q(P[2],P[4],P[3],P[3],2,osc(COL[k%6],.5))
            if lod==0:
                d=.08;p0,p1=(a[0]+nx*d,a[1]+nz*d),(b[0]+nx*d,b[1]+nz*d);hh=2.9+.9*((k*5)%7)/7;g=lambda t,h_:(p0[0]+(p1[0]-p0[0])*t,y+h_,p0[1]+(p1[1]-p0[1])*t)
                for o in range(3):q(g(0,hh+o*.5),g(1,2.9+.9*(((k+1)*5)%7)/7+o*.5),g(1,3.25+.9*(((k+1)*5)%7)/7+o*.5),g(0,hh+.35+o*.5),2,COL[(k+2+o)%6]);q(g(1,2.9+.9*(((k+1)*5)%7)/7+o*.5),g(0,hh+o*.5),g(0,hh+.35+o*.5),g(1,3.25+.9*(((k+1)*5)%7)/7+o*.5),2,COL[(k+2+o)%6])
    lod=0
    if fondo:letrero(*f(0,R-.35),nx,nz,y+7.6,titulo,(255,225,170),.19,NEO[0],y)
    else: # arco con el nombre, una letra por tramo
        n=len(titulo);A_=lambda t:(w*.95*np.cos(t),4.6+3.6*np.sin(t))
        for k in range(18):a,b=np.pi*k/18,np.pi*(k+1)/18;(u0,h0),(u1,h1)=A_(a),A_(b);p0,p1=f(u0,R-.2),f(u1,R-.2);viga((p0[0],y+h0,p0[1]),(p1[0],y+h1,p1[1]),.45,CEO);luz3((p0[0]+nx*.3,y+h0,p0[1]+nz*.3),(p1[0]+nx*.3,y+h1,p1[1]+nz*.3),.15,NEO[0] if k%2 else NEO[1])
        for e in(-1,1):p=f(e*w*.95,R-.2);viga((p[0],y,p[1]),(p[0],y+4.6,p[1]),.5,ROS)
        letrero(*f(0,R-.5),nx,nz,y+5.1,titulo,NEO[2],.23,NEO[1])
def juegos26():
    barco(-214,-602,1.36);kamikaze(-181.,-575.3,.49);casa_terror();gusano(-126,-607);torre_caida(-122.8,-627.4);jetloop();ufo(-178.,-746.,-.06);saltamontes(-145.,-748.3);spin(-152.,-729.,1.1)
    sillas(-198.5,-586.6,8.1,0,0,12,ROS,NEG,6.2,.75)
    samba(-173.2,-600.,6.,.25,1.,'MAMBO',(NAR,ROS),0);samba(-128.8,-669.5,5.3,-.8,-.45,'ROCK AND SAMBA',(ROS,hx('c9ced2')),1)
    a,b=-153.5,-664.2;y=suelo(a,b);letrero(a,b,-.62,-.78,y+4.1,'CHURROS',NEO[1],.2,NEO[5])
