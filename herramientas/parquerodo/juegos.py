# Juegos del Parque Rodó: cada uno en su lugar real (ortofoto IDE), con formas propias, neón fuerte y movimiento.
NEO=[(255,70,120),(255,205,60),(60,220,255),(120,255,170),(190,110,255),(255,140,50)];PIN=[hx('d8433c'),hx('f2b632'),hx('2f78c4'),hx('3c9c64'),hx('e87aa8'),hx('f4efe4')]
JUE=unary_union([p for a,b,p in OS_ if b.get('attraction') or b.get('tourism')=='attraction']+[Point(-145,-748).buffer(9),Point(-126,-607).buffer(9.5),Point(-128,-668).buffer(6),Point(-155,-685).buffer(11),Point(-240,-728).buffer(16),_box(-196,-570,-164,-545),Point(-190.5,-739).buffer(5)]).buffer(1.)
cosa=lambda t,r,y:(r*np.cos(t),y,r*np.sin(t))
def anillo3(L,r,y,c,w=.16,N=24,cx=0.,cz=0.,c2=None):
    for k in range(N):a,b=cosa(2*np.pi*k/N,r,y),cosa(2*np.pi*(k+1)/N,r,y);luz3((a[0]+cx,a[1],a[2]+cz),(b[0]+cx,b[1],b[2]+cz),w,c2 if c2 and k%2 else c,L)
def base_(x,z,r,c=hx('6c5a52'),h=.5,reja=1): # tarima redonda con baranda
    y=suelo(x,z);sect(x,z)
    for l_ in(0,1):
        globals()['lod']=l_;n=18 if l_==0 else 9;rev(x,z,[(r,y-.5),(r,y+h)],c,n,41);techo(reg(x,z,r,n),y+h,osc(c,1.2))
        if reja and l_==0:rev(x,z,[(r-.15,y+h),(r-.15,y+h+1.)],(235,)*3,n,48)
    globals()['lod']=0;muro_h(y-1,y+3,Point(x,z).buffer(r,quad_segs=4));return y+h
def sombrilla(x,z,r,y,h,c,c2,V=None): # techo cónico a gajos, en el sector actual
    N=12
    for k in range(N):a,b=2*np.pi*k/N,2*np.pi*(k+1)/N;A_,B_=(x+r*np.cos(a),y,z+r*np.sin(a)),(x+r*np.cos(b),y,z+r*np.sin(b));q(B_,A_,(x,y+h,z),(x,y+h,z),2,c if k%2 else c2);C_=Cara((A_[0],A_[2]),(B_[0],B_[2]));q((A_[0],y-.5,A_[2]),(B_[0],y-.5,B_[2]),B_,A_,2,c2 if k%2 else c);q((B_[0],y-.5,B_[2]),(A_[0],y-.5,A_[2]),A_,B_,2,c2 if k%2 else c)
def rueda_gigante(x,z,R,rum,n=14):
    """rueda de canto: pies en A fijos; aro, rayos y cabinas redondas giran"""
    global lod
    y0=suelo(x,z);Y=y0+R+3.4;k,s=np.cos(rum),np.sin(rum);P_=lambda u,v,h:(x+k*u-s*v,h,z+s*u+k*v);sect(x,z);B=orient(Polygon([P_(u,v,0)[::2] for u,v in((-9,-4.6),(9,-4.6),(9,4.6),(-9,4.6))]))
    for lod in(0,1):
        prisma(list(B.exterior.coords)[:-1],y0-.5,y0+.7,hx('6a5f66'),41)
        for v in(-2.5,2.5):
            for u in(-7.4,7.4):viga(P_(u,v*1.5,y0+.6),P_(0,v,Y),.62,hx('e9e4da'))
            viga(P_(-4.1,v*1.28,y0+(Y-y0)*.45),P_(4.1,v*1.28,y0+(Y-y0)*.45),.34,hx('e9e4da'))
        viga(P_(0,-3.1,Y),P_(0,3.1,Y),1.1,hx('f2b632'))
    lod=0;muro_h(y0-1,y0+4,B)
    for v in(-2.5,2.5):
        for u in(-7.4,7.4):luz3(P_(u,v*1.62,y0+1.2),P_(0,v*1.16,Y-.6),.2,NEO[2])
    V=giro((x,Y,z),'n',.16,rum);en_giro()
    for v in(-1.5,1.5):
        N=36
        for j in range(N):
            a,b=2*np.pi*j/N,2*np.pi*(j+1)/N;f=lambda t,r:(r*np.cos(t),r*np.sin(t),v);viga(f(a,R),f(b,R),.24,hx('f4efe4'));luz3((f(a,R)[0],f(a,R)[1],v*1.14),(f(b,R)[0],f(b,R)[1],v*1.14),.3,NEO[j//3%2],V)
            if j%2==0:viga(f(a,R*.8),f(2*np.pi*(j+2)/N,R*.8),.14,hx('f4efe4'))
        for j in range(n):
            a=2*np.pi*j/n;viga((.9*np.cos(a),.9*np.sin(a),v*.7),(R*np.cos(a),R*np.sin(a),v),.16,hx('e9e4da'));luz3((1.6*np.cos(a),1.6*np.sin(a),v*.84),(R*.97*np.cos(a),R*.97*np.sin(a),v*1.1),.17,NEO[2+j%2*2],V)
    for j in range(n): # cabinas esféricas: se ven igual en cualquier posición de la vuelta
        a=2*np.pi*(j+.5)/n;cx,cy=R*np.cos(a),R*np.sin(a);c=PIN[j%5];viga((cx,cy,-1.5),(cx,cy,1.5),.14,hx('8d949a'))
        for (r0,w0),(r1,w1) in zip(((.05,-1.25),(.95,-.75),(1.2,0),(.95,.75)),((.95,-.75),(1.2,0),(.95,.75),(.05,1.25))):
            for m in range(8):
                f=lambda t,r,w:(cx+r*np.cos(t),cy+r*np.sin(t),w);t0,t1=2*np.pi*m/8,2*np.pi*(m+1)/8;q(f(t0,r0,w0),f(t1,r0,w0),f(t1,r1,w1),f(t0,r1,w1),58 if abs(w0+w1)>1.3 else 2,(210,230,236) if abs(w0+w1)>1.3 else c)
def sillas(x,z,r,y_,rum,n=12,c=PIN[2],c2=PIN[4],alto=5.,vel=.8,colg=1): # torre central con brazos y asientos colgantes
    global lod
    y=base_(x,z,r);sect(x,z)
    for lod in(0,1):rev(x,z,[(.9,y),(.55,y+alto*.6),(.5,y+alto)],c,8)
    lod=0;V=giro((x,y+alto,z),'y',vel);en_giro();rev(0,0,[(1.5,-.3),(1.7,.3),(.9,1.2),(.1,2.)],c2,10)
    for j in range(n):
        a=2*np.pi*j/n;k,s=np.cos(a),np.sin(a);cc=NEO[j%3];viga((1.2*k,.1,1.2*s),(r*.86*k,.35,r*.86*s),.2,hx('f4efe4'));luz3((1.4*k,.36,1.4*s),(r*.86*k,.62,r*.86*s),.15,cc,V)
        X,Z_=r*.86*k,r*.86*s;h=alto-1.5 if colg else 1.2;viga((X,.3,Z_),(X*1.05,-h+.9,Z_*1.05),.08,hx('c9ccd0'));cubo(X*1.05,Z_*1.05,a,1.,1.3,-h,-h+.75,2,c if j%2 else c2);rev(X*1.05,Z_*1.05,[(.95,-h+1.75),(.05,-h+2.35)],c2 if j%2 else c,7)
    anillo3(V,r*.86,.5,NEO[1],.17,24,c2=NEO[0]);anillo3(V,r*.45,.75,NEO[2],.14,16)
def calesita_(x,z,r,c,c2,vel=.5,alto=3.4,caballos=8):
    global lod
    y=base_(x,z,r+.5,h=.35,reja=0);sect(x,z)
    for lod in(0,1):rev(x,z,[(.7,y),(.7,y+alto)],c2,8)
    lod=0;V=giro((x,y,z),'y',vel);en_giro();sombrilla(0,0,r,alto+.3,r*.34,c,c2);rev(0,0,[(r*.97,.02),(r*.97,.22)],c2,16)
    for j in range(caballos):
        a=2*np.pi*j/caballos;X,Z_=r*.74*np.cos(a),r*.74*np.sin(a);rev(X,Z_,[(.05,.1),(.05,alto+.3)],hx('e8c860'),4);h=.75+.3*(j%2);cubo(X,Z_,a+np.pi/2,1.25,.38,h,h+.5,2,PIN[j%6]);cubo(X-np.sin(a)*.55,Z_+np.cos(a)*.55,a+np.pi/2,.3,.28,h+.4,h+1.05,2,PIN[j%6]);luz3((X*1.22,.3,Z_*1.22),(X*1.22,alto,Z_*1.22),.07,NEO[j%3],V)
    anillo3(V,r+.03,alto-.1,NEO[1],.16,20,c2=NEO[0]);anillo3(V,r*.99,.3,NEO[2],.13,20)
def barco(x,z,rum):
    global lod
    y=suelo(x,z);sect(x,z);k,s=np.cos(rum),np.sin(rum);P_=lambda u,v,h:(x+k*u-s*v,h,z+s*u+k*v);H=8.6;B=orient(Polygon([P_(u,v,0)[::2] for u,v in((-8,-4.4),(8,-4.4),(8,4.4),(-8,4.4))]))
    for lod in(0,1):
        prisma(list(B.exterior.coords)[:-1],y-.5,y+.45,hx('5f5650'),41)
        for v in(-3.1,3.1):
            for u in(-4.6,4.6):viga(P_(u,v*1.15,y+.4),P_(0,v,y+H),.5,PIN[2])
        viga(P_(0,-3.4,y+H),P_(0,3.4,y+H),.6,PIN[1])
    lod=0;muro_h(y-1,y+4,B)
    for v in(-3.1,3.1):
        for u in(-4.6,4.6):luz3(P_(u,v*1.27,y+.8),P_(0,v*1.1,y+H),.18,NEO[2])
    V=giro((x,y+H,z),'p',.95,rum);en_giro();N=12;X=np.linspace(-7.,7.,N+1);hb=lambda u:-6.9+.055*u*u+.0009*u**4;ho=lambda u:hb(u)+1.9+(abs(u)/7)**3*1.4;an_=lambda u:1.35*np.sqrt(max(.02,1-(abs(u)/7.25)**3));ma=hx('8a5636')
    for a,b in zip(X,X[1:]):
        for sg in(-1,1):Q=[(a,hb(a),sg*an_(a)*.35),(b,hb(b),sg*an_(b)*.35),(b,ho(b),sg*an_(b)),(a,ho(a),sg*an_(a))];q(*(Q if sg>0 else [Q[1],Q[0],Q[3],Q[2]]),46,osc(ma,1.1 if sg>0 else .9));luz3((a,ho(a)+.1,sg*an_(a)*1.03),(b,ho(b)+.1,sg*an_(b)*1.03),.18,NEO[1],V)
        q((a,hb(a),an_(a)*.35),(a,hb(a),-an_(a)*.35),(b,hb(b),-an_(b)*.35),(b,hb(b),an_(b)*.35),46,osc(ma,.6));q((a,ho(a)-.9,an_(a)*.9),(b,ho(b)-.9,an_(b)*.9),(b,ho(b)-.9,-an_(b)*.9),(a,ho(a)-.9,-an_(a)*.9),2,PIN[0])
    for u in(-3.4,3.4):
        for v in(-1,1):viga((u,ho(u),v*an_(u)),(0,0,v*2.2),.2,hx('e9e4da'))
    for u in(-6.6,6.6):rev(u,0,[(.3,ho(u)),(.42,ho(u)+.5),(.1,ho(u)+1.1)],PIN[1],7)
def kamikaze(x,z,rum): # dos brazos que giran encontrados
    global lod
    y=suelo(x,z);sect(x,z);k,s=np.cos(rum),np.sin(rum);P_=lambda u,v,h:(x+k*u-s*v,h,z+s*u+k*v);H=11.;B=orient(Polygon([P_(u,v,0)[::2] for u,v in((-8.2,-4),(8.2,-4),(8.2,4),(-8.2,4))]))
    for lod in(0,1):
        prisma(list(B.exterior.coords)[:-1],y-.5,y+.45,hx('5f5650'),41)
        for v in(-3.3,3.3):
            for u in(-3.2,3.2):viga(P_(u,v*1.1,y+.4),P_(0,v,y+H),.55,PIN[0])
        viga(P_(0,-3.5,y+H),P_(0,3.5,y+H),.8,PIN[1])
    lod=0;muro_h(y-1,y+4,B)
    for v in(-3.3,3.3):
        for u in(-3.2,3.2):luz3(P_(u,v*1.2,y+.8),P_(0,v*1.08,y+H),.18,NEO[0])
    for w,sg,c in((-1.15,1,0),(1.15,-1,3)):
        V=giro((x,y+H,z),'n',1.05*sg,rum);en_giro();viga((0,-9.2,w),(0,4.2,w),.7,hx('e9e4da'));viga((0,2.6,w),(0,5.,w),1.5,PIN[2],2,1.2)
        for e in(-1,1):luz3((e*.42,-9.,w),(e*.42,4.,w),.16,NEO[c],V)
        for a_ in range(3):cubo((a_-1)*1.9,w,0,1.8,1.5,-10.1,-8.5,2,PIN[3 if sg>0 else 1]);cubo((a_-1)*1.9,w,0,1.5,1.3,-8.5,-7.9,58,(210,230,236))
        for e in(-1,1):luz3((-2.9,-8.45,w+e*.8),(2.9,-8.45,w+e*.8),.15,NEO[1],V)
def disco(x,z,r,c,c2,vel,coches=0): # plato inclinado (Mambo, Rock & Samba)
    global lod
    y=base_(x,z,r+.6,h=.7);V=giro((x,y+1.2,z),'y',vel);en_giro();N=20;f=lambda t,r_:(r_*np.cos(t),.14*r_*np.cos(t),r_*np.sin(t))
    for j in range(N):
        a,b=2*np.pi*j/N,2*np.pi*(j+1)/N;q(f(b,r),f(a,r),(0,0,0),(0,0,0),2,c if j%2 else c2);A_,B_=f(a,r),f(b,r);q(A_,B_,(B_[0]*1.02,B_[1]+1.,B_[2]*1.02),(A_[0]*1.02,A_[1]+1.,A_[2]*1.02),2,c2 if j%2 else c);q(B_,A_,(A_[0]*1.04,A_[1]+1.,A_[2]*1.04),(B_[0]*1.04,B_[1]+1.,B_[2]*1.04),2,c)
        luz3((A_[0]*1.05,A_[1]+1.05,A_[2]*1.05),(B_[0]*1.05,B_[1]+1.05,B_[2]*1.05),.17,NEO[j%2],V);luz3((A_[0]*1.05,A_[1]-.05,A_[2]*1.05),(B_[0]*1.05,B_[1]-.05,B_[2]*1.05),.13,NEO[2],V)
    for j in range(coches):a=2*np.pi*j/coches;X,Y,Z_=f(a,r*.7);rev(X,Z_,[(.9,Y+.1),(1.05,Y+.9)],PIN[j%5],8);rev(X,Z_,[(.25,Y+.1),(.2,Y+1.)],hx('e9e4da'),5)
def pabellon(p,h,hc,c,ct,t,tejado='nave',letra=None,cara=(0,1),ab=1): # autitos chocadores: techo sobre columnas, piso oscuro y coches
    global lod
    R=orient(p.minimum_rotated_rectangle);m=R.centroid;y=max(suelo(*k) for k in R.exterior.coords)+.25;sect(m.x,m.y);S=dict(c=c,pisos=[(1,None,0,(0,1))]);co=list(R.exterior.coords);a_=np.arctan2(co[1][1]-co[0][1],co[1][0]-co[0][0]);pi=R.buffer(-.5)
    for lod in(0,1):
        prisma(co[:-1],y-1,y,hx('3c3f46'),41)
        for a,b in zip(co,co[1:]):
            L=np.hypot(a[0]-b[0],a[1]-b[1]);n=max(2,round(L/4.5));C=Cara(a,b)
            for k in range(n):v=C.p(L*k/n+.3,0,-.3);cubo(v[0],v[2],a_,.4,.4,y,y+h,2,c)
            C.caja(0,L,y+h-.9,y+h,.25,c,2,n0=-.35);C.r4(0,L,y,y+.55,2,osc(c,.8),.02);D=Cara(b,a);D.r4(0,L,y,y+.55,2,osc(c,.6),.02)
        techo(R.buffer(-.1),y+h-.3,osc(ct,.4));X=G[sec,lod]
        if tejado=='cuatro':
            C=Cara(co[0],co[1]);L1=C.L;L2=np.hypot(co[1][0]-co[2][0],co[1][1]-co[2][1]);al=min(L1,L2)/2;r_=R.buffer(.5,join_style=2);ej=R.buffer(-al+.05,join_style=2);e_=ej.minimum_rotated_rectangle if ej.area>.001 else m;ex=list(e_.exterior.coords) if hasattr(e_,'exterior') else [m.coords[0]]
            for a,b in zip(r_.exterior.coords,r_.exterior.coords[1:]):
                g=lambda P_:min(ex,key=lambda k:np.hypot(k[0]-P_[0],k[1]-P_[1]));A_,B_=g(a),g(b);q((b[0],y+h,b[1]),(a[0],y+h,a[1]),(A_[0],y+hc,A_[1]),(B_[0],y+hc,B_[1]),t,osc(ct,.82+.25*abs(np.sin(a[0]))))
        else:
            c_=co;k=0 if np.hypot(c_[0][0]-c_[1][0],c_[0][1]-c_[1][1])<np.hypot(c_[1][0]-c_[2][0],c_[1][1]-c_[2][1]) else 1;C=Cara(c_[k],c_[k+1]);G_=np.hypot(c_[k+1][0]-c_[(k+2)%4][0],c_[k+1][1]-c_[(k+2)%4][1]);dosaguas(C,-.5,C.L+.5,.5,-G_-.5,y+h,y+hc,ct,t)
    lod=0;rg=np.random.default_rng(int(abs(m.x)*7));x0,z0,x1,z1=pi.bounds;us=[];nn=0
    for _ in range(200):
        x,z=rg.uniform(x0,x1),rg.uniform(z0,z1)
        if nn<(12 if ab else 0) and pi.buffer(-1.2).contains(Point(x,z)) and all(np.hypot(x-u,z-v)>2.8 for u,v in us):us.append((x,z));an=rg.uniform(0,6);cc=PIN[nn%5];cubo(x,z,an,2.,1.25,y+.05,y+.55,2,cc);cubo(x-np.cos(an)*.5,z-np.sin(an)*.5,an,.5,1.,y+.55,y+1.1,2,osc(cc,.8));rev(x-np.cos(an)*.9,z-np.sin(an)*.9,[(.03,y+.5),(.03,y+h-.4)],hx('c9ccd0'),3);nn+=1
    for a,b in zip(co,co[1:]):
        C=Cara(a,b)
        for dy,cc in((-.85,NEO[0]),(-.08,NEO[1])):luz3(C.p(0,y+h+dy,.34),C.p(C.L,y+h+dy,.34),.17,cc)
        L=C.L;n=int(L/1.6)
        for k in range(n):en_(C,L*(k+.35)/n,L*(k+.65)/n,y+h-.62,y+h-.32,.3,NEO[(k+2)%4])
    if letra:
        C=max([Cara(a,b) for a,b in zip(co,co[1:])],key=lambda C:C.n[0]*cara[0]+C.n[1]*cara[1]);cartel(C,C.L/2,y+h+.25,letra,NEO[1],u=min(.34,(C.L-2)/(len(letra)*6)))
    muro_h(y-1,y+h+1,R)
def en_(C,x0,x1,y0,y1,n,col):fq(C.p(x0,y0,n),C.p(x1,y0,n),C.p(x1,y1,n),C.p(x0,y1,n),None,col)
def cartel(C,xc,y,t,col,u=.3,n=.45,marco=None): # letras de tubo sobre un tablero oscuro
    w=len(t)*6*u;C.caja(xc-w/2-.7,xc+w/2+.5,y-.5,y+7*u+.5,n,hx('1c2026'),2,n0=n-.3);D=Cara(C.p(C.L,0,0)[::2],C.p(0,0,0)[::2])
    D.r4(D.L-(xc+w/2+.5),D.L-(xc-w/2-.7),y-.5,y+7*u+.5,2,hx('2a2f36'),-(n-.3)) if n<1 else None
    for k,ch in enumerate(t):
        for f in range(7):
            j=0
            while j<5:
                if LET[ch][f*5+j]=='1':
                    a=j
                    while j<5 and LET[ch][f*5+j]=='1':j+=1
                    en_(C,xc-w/2+(k*6+a)*u,xc-w/2+(k*6+j)*u+.01,y+(6-f)*u,y+(7-f)*u+.01,n+.05,col)
                else:j+=1
    m=marco or NEO[0]
    for a,b in(((xc-w/2-.6,y-.4),(xc+w/2+.4,y-.4)),((xc+w/2+.4,y-.4),(xc+w/2+.4,y+7*u+.4)),((xc+w/2+.4,y+7*u+.4),(xc-w/2-.6,y+7*u+.4)),((xc-w/2-.6,y+7*u+.4),(xc-w/2-.6,y-.4))):luz3(C.p(a[0],a[1],n+.06),C.p(b[0],b[1],n+.06),.14,m)
def tren_fantasma():
    global lod
    p=orient(Polygon([(-164.9,-591.5),(-162.6,-606.),(-138.4,-602.2),(-140.2,-587.6)]));R=p;y=min(suelo(*k) for k in R.exterior.coords);co=list(R.exterior.coords);sect(-151,-597);ne=hx('3a2f4c');h=6.4
    for lod in(0,1):
        nave(R,y-.5,y+h,y+h+1.7,liso(ne),hx('e8e8e4'),46);F=max([Cara(a,b) for a,b in zip(co,co[1:])],key=lambda C:C.n[1]*C.L);L=F.L
        # frente almenado, dos torres y una boca por donde entra el carrito
        F.caja(0,L,y+h-.5,y+h+2.2,.5,osc(ne,1.25),3)
        for x0 in(0,L-3.4):
            b=rect(F,x0,x0+3.4,1.1,-1.6);bloque(b,y-.5,y+h+4.2,liso(osc(ne,1.45),3));almena(orient(b),y+h+4.2,osc(ne,1.45))
        for k,xm in enumerate((L*.3,L*.7)):arco(F,xm,y,y+2.1,1.7,2,(10,8,14),.56,aro=(116,70,140),ra=.35)
        x,z=F.p(L/2,0,.9)[::2];F.caja(L/2-2.2,L/2+2.2,y+h+.2,y+h+3.6,.75,(226,222,204),2) # calavera propia, de planos
        for e in(-1,1):F.r4(L/2+e*.95-.55,L/2+e*.95+.55,y+h+1.7,y+h+2.9,2,(14,10,18),.8)
        F.r4(L/2-.25,L/2+.25,y+h+1.05,y+h+1.5,2,(14,10,18),.8)
        for k in range(5):F.r4(L/2-1.5+k*.62,L/2-1.5+k*.62+.5,y+h+.3,y+h+.85,2,(150,144,128),.8)
    lod=0
    for e in(-1,1):en_(F,L/2+e*.95-.28,L/2+e*.95+.28,y+h+2.,y+h+2.55,.84,(255,60,60))
    cartel(F,L/2,y+4.2,'TREN FANTASMA',NEO[3],u=.24,n=.62,marco=NEO[4])
    for xm in(L*.3,L*.7):
        for k in range(8):a,b=np.pi*k/8,np.pi*(k+1)/8;luz3(F.p(xm-2.15*np.cos(a),y+2.1+2.15*np.sin(a),.72),F.p(xm-2.15*np.cos(b),y+2.1+2.15*np.sin(b),.72),.15,NEO[4])
    muro_h(y-1,y+h+3,R)
def indianapolis(): # pista ovalada de autos con andén techado
    global lod
    p=osm('Indianapolis');c=p.centroid;y=suelo(c.x,c.y)+.15;sect(c.x,c.y);g=p.exterior
    for lod in(0,1):
        prisma(list(p.simplify(.3).exterior.coords)[:-1],y-.6,y,hx('55585e'),41);i_=orient(p.buffer(-3.4));nave(p.buffer(-4.6).minimum_rotated_rectangle.buffer(0),y,y+3.,y+4.4,liso(hx('efe9da')),hx('3f7a52'),46) if p.buffer(-4.6).area>6 else None
    lod=0
    for s in np.arange(0,g.length,1.6):
        a,b=g.interpolate(s).coords[0],g.interpolate(min(g.length,s+1.6)).coords[0];cc=PIN[0] if int(s/1.6)%2 else PIN[5];cubo((a[0]+b[0])/2,(a[1]+b[1])/2,np.arctan2(b[1]-a[1],b[0]-a[0]),1.65,.35,y,y+.5,2,cc);luz3((a[0],y+.62,a[1]),(b[0],y+.62,b[1]),.11,NEO[0] if int(s/1.6)%2 else NEO[5])
    l=p.buffer(-1.8).exterior
    for k in range(7):
        s=l.length*k/7;a,b=l.interpolate(s),l.interpolate(s+.5);an=np.arctan2(b.y-a.y,b.x-a.x);cubo(a.x,a.y,an,2.1,1.1,y+.1,y+.5,2,PIN[k%5]);cubo(a.x-np.cos(an)*.3,a.y-np.sin(an)*.3,an,.6,.6,y+.5,y+.95,2,hx('22262c'))
    muro_h(y-1,y+1.2,p)
def juegos_():
    global lod
    rueda_gigante(-180.,-557.5,19.,.2)
    barco(-214,-602,1.36);kamikaze(-181.,-575.3,.49);tren_fantasma();indianapolis()
    sillas(-198.5,-586.6,8.1,0,0,12,PIN[2],PIN[4],6.2,.75);sillas(-126.,-607.,8.,0,0,12,PIN[5],PIN[1],5.4,-.62)
    sillas(-145.,-748.3,8.,0,0,12,PIN[3],PIN[1],3.4,.55,0);calesita_(-152.3,-729.4,5.9,PIN[5],PIN[2],.42,3.6,10);calesita_(-170.4,-731.,3.6,PIN[3],PIN[1],-.55,2.8,6);calesita_(-190.5,-739.,3.8,PIN[0],PIN[5],.6,2.8,6)
    disco(-173.2,-600.,6.,PIN[0],PIN[1],.95,8);disco(-128.5,-668.,4.9,PIN[4],PIN[2],1.15)
    pabellon(osm('Autitos Chocadores'),4.6,7.6,hx('f2e9d2'),hx('6e675c'),5,'cuatro','AUTITOS CHOCADORES',(-1,.6));pabellon(osm('Autitos chocadores'),4.4,5.8,hx('e9eef2'),hx('ecebe6'),46,'nave','PISTA LOCA',(-1,0));pabellon(osm('Mini Scooter'),3.,4.,hx('e8c860'),hx('b9b2a2'),46,'nave',None)
    # gusano loco: anillo ondulado con el trencito girando encima
    x,z=-175.5,-746.;y=base_(x,z,7.9,h=.3);sect(x,z);N=28;hg=lambda t:y+1.3+.9*np.sin(2*t)
    for k in range(N):
        a,b=2*np.pi*k/N,2*np.pi*(k+1)/N
        for r in(5.9,7.1):viga((x+r*np.cos(a),hg(a),z+r*np.sin(a)),(x+r*np.cos(b),hg(b),z+r*np.sin(b)),.2,PIN[1])
        luz3((x+7.35*np.cos(a),hg(a),z+7.35*np.sin(a)),(x+7.35*np.cos(b),hg(b),z+7.35*np.sin(b)),.14,NEO[1] if k%2 else NEO[5])
        if k%3==0:rev(x+6.5*np.cos(a),z+6.5*np.sin(a),[(.12,y-.3),(.12,hg(a))],PIN[5],4)
    V=giro((x,y+2.2,z),'y',.7);en_giro()
    for k in range(7):
        a=.27*k;X,Z_=6.5*np.cos(a),6.5*np.sin(a);rev(X,Z_,[(.3,-.1),(.95,.25),(.95,.8),(.6,1.1)],PIN[3] if k%2 else PIN[1],8)
        if k==6:rev(X,Z_,[(.8,1.),(.95,1.5),(.5,2.1),(.05,2.3)],PIN[3],8)
    # boleterías, carpa grande y plaza con toldo tensado
    for X,Z_,c in((-205.,-612.,0),(-162.,-742.,1),(-163.,-735.5,3),(-175.,-722.5,2),(-186.,-602.,4),(-141.,-717.,0)):
        y=suelo(X,Z_);sect(X,Z_)
        for lod in(0,1):cubo(X,Z_,.2,2.3,2.3,y-.2,y+2.5,2,hx('f4efe4'));cuatro(orient(reg(X,Z_,2.1,4,.985)),y+2.5,y+3.9,PIN[c],2);C=Cara((X-1.2,Z_+1.1),(X+1.,Z_+1.5))
        lod=0;anillo3(None,1.75,y+2.55,NEO[c%4],.12,8,X,Z_);muro_h(y-1,y+3,Point(X,Z_).buffer(1.5,quad_segs=2))
    for lod in(0,1):
        p=orient(Polygon([(-249.5,-740.),(-243.,-745.5),(-227.,-746.),(-221.5,-736.5),(-227.5,-722.),(-239.,-717.5),(-249.,-726.)]));y=suelo(-236,-732);sect(-236,-732);manto(p,2. if lod==0 else 4.5,hx('faf9f5'),2,0,1,y+3.2)
        for a,b in list(p.exterior.coords)[:-1]:rev(a,b,[(.14,y-.3),(.1,y+3.6)],hx('c9ccd0'),5)
        p=Polygon([(-162.,-686.),(-155.5,-693.),(-151.5,-685.5),(-157.5,-679.8)]);y=suelo(-156,-686);sect(-156,-686);T_s=[(-163.,-686.5,5.6),(-155.5,-694.,3.8),(-150.5,-685.,5.6),(-157.,-679.,3.8)]
        rev(-155.5,-685.5,[(6.8,y-.3),(6.8,y+.5)],hx('b0603f'),16,3);techo(reg(-155.5,-685.5,6.8,16),y+.5,hx('c4714e'))
        for (a,b,h),(a2,b2,h2) in zip(T_s,T_s[1:]+T_s[:1]):rev(a,b,[(.13,y),(.1,y+h)],hx('d8dcdf'),5);q((a,y+h,b),(a2,y+h2,b2),(-156.3,y+4.6,-686),(-156.3,y+4.6,-686),2,hx('fbfaf6'));q((a2,y+h2,b2),(a,y+h,b),(-156.3,y+4.6,-686),(-156.3,y+4.6,-686),2,osc(hx('fbfaf6'),.7))
    lod=0
    # parador de comidas junto a la rambla, de formas redondas
    p=orient(Polygon([(-221.5,-698.5),(-216.5,-702.5),(-208.,-701.5),(-203.5,-697.),(-196.5,-683.5),(-196.,-676.),(-200.5,-671.),(-210.5,-667.),(-217.,-670.5),(-216.5,-684.)]).buffer(-1.5).buffer(1.5,quad_segs=3));y=min(suelo(*k) for k in p.exterior.coords);sect(-208,-685)
    for lod in(0,1):
        bloque(p,y-.5,y+4.4,dict(c=hx('efe7d6'),cl=hx('fff8ea'),mod=3.1,pisos=[(3.6,'r',2.7,(.06,.84),{'v':18,'marco':0}),(.8,None,0,(0,1))],corn=.5),rc=(168,164,158));bloque(orient(Polygon([(-212.,-696.),(-205.,-694.5),(-201.,-683.),(-208.,-680.)])),y+4.4,y+6.2,liso(hx('d8433c')))
    lod=0;muro_h(y-1,y+6,p);C=max(cara_s(p),key=lambda C:C.L*(C.n[0]<-.5));cartel(C,C.L/2,y+4.7,'PARADOR',NEO[5],u=.22,n=.5)
    # pórticos con el nombre del parque y guirnaldas de lamparitas sobre los senderos
    for (a,b),t in((((-225.,-630.),(-225.,-613.)),'PARQUE RODÓ'),(((-212.,-574.),(-212.,-560.)),'JUEGOS')):
        C=Cara(a,b);C=C if C.n[0]<0 else Cara(b,a);y=suelo(*a);sect(*a)
        for lod in(0,1):
            for x0 in(.5,C.L-.5):v=C.p(x0,0,0);cubo(v[0],v[2],np.arctan2(C.r[1],C.r[0]),.8,.8,y-.4,y+7.4,2,PIN[0]);rev(v[0],v[2],[(.7,y+7.4),(.1,y+8.6)],PIN[1],8)
        lod=0;u=min(.42,(C.L-3)/(len(t)*6));cartel(C,C.L/2,y+5.,t,NEO[1],u=u,n=.45);D=Cara(C.p(C.L,0,0)[::2],C.p(0,0,0)[::2]);cartel(D,D.L/2,y+5.,t,NEO[2],u=u,n=.5)
        for x0 in(.5,C.L-.5):
            for e in(-.45,.45):luz3(C.p(x0+e,y+.5,.45),C.p(x0+e,y+7.2,.45),.13,NEO[0]);luz3(C.p(x0+e,y+.5,-.45),C.p(x0+e,y+7.2,-.45),.13,NEO[0])
            v=C.p(x0,0,0);muro_h(y-1,y+7,Point(v[0],v[2]).buffer(.6,quad_segs=2))
    rg=np.random.default_rng(9);PO=[(-207,-616),(-188,-613),(-190,-597),(-207,-578),(-188,-584),(-166,-582),(-166,-566),(-160,-694),(-142,-690),(-142,-712),(-160,-706),(-184,-691),(-165,-758),(-186,-757),(-180,-733),(-137,-735),(-136,-760),(-118,-596),(-118,-580),(-124,-640),(-148,-656)];PO=[p for p in PO if not muro_(*p) and not any(Polygon(m[2]).buffer(.3).contains(Point(p)) for m in EXTRA_H)]
    for X,Z_ in PO:
        y=suelo(X,Z_);sect(X,Z_)
        for lod in(0,1):rev(X,Z_,[(.14,y-.2),(.1,y+5.6)],hx('2c3238'),5)
    lod=0;bo=0
    for i,a in enumerate(PO):
        for b in PO[i+1:]:
            d=np.hypot(a[0]-b[0],a[1]-b[1])
            if not 8<d<27:continue
            n=int(d/1.15);ya,yb=suelo(*a)+5.5,suelo(*b)+5.5
            if circ.distance(LineString([a,b]))<11:continue
            for k in range(1,n):
                t=k/n;X,Z_=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t;Y=ya+(yb-ya)*t-1.3*4*t*(1-t);c=NEO[(k+i)%5] if (i%2) else (255,214,140);w=.13;fq((X-w,Y-.22,Z_),(X+w,Y-.22,Z_),(X+w,Y,Z_),(X-w,Y,Z_),None,c);fq((X,Y-.22,Z_-w),(X,Y-.22,Z_+w),(X,Y,Z_+w),(X,Y,Z_-w),None,c);bo+=1
    print('juegos: piezas que giran',len(VIV),'lamparitas',bo)
muro_=lambda x,z:len(tr.query(Point(x,z),predicate='dwithin',distance=.8))>0
