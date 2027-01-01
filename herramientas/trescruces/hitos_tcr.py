# Emblemáticos de Tres Cruces y Parque Batlle. Alturas y plantas medidas con los modelos de la IDE; detalles interpretados.
GRA=hx('d8b0a0');BRO=hx('5c5a46');HOR=hx('d6d2c8');BLA=hx('f0eee8');CEL=(118,176,222);ES=Point(508,172);S_=MDS();T_=MDT()
LET.update({k:v.replace(' ','') for k,v in {'L':'10000 10000 10000 10000 10000 10000 11111','B':'11110 10001 10001 11110 10001 10001 11110','F':'11111 10000 10000 11110 10000 10000 10000'}.items()})
def sect(x,z,k='0'):
    global sec;sec='%sv%d_%d'%(k,int(x//130),int(z//170))
def prisma(pts,y0,y1,c,t=2,tapa=True,f=1.): # puntos en planta; f achica la punta
    p=orient(Polygon(pts));k=p.centroid;A=list(p.exterior.coords)[:-1];B_=[(k.x+(x-k.x)*f,k.y+(z-k.y)*f) for x,z in A];n=len(A)
    for i in range(n):a,b,d,e=A[i],A[(i+1)%n],B_[(i+1)%n],B_[i];q((b[0],y0,b[1]),(a[0],y0,a[1]),(e[0],y1,e[1]),(d[0],y1,d[1]),t,osc(c,.86+.2*abs(np.sin(i*1.9))))
    if tapa and f>.05:techo(orient(Polygon(B_)),y1,c)
def figura(x,z,y,h,c=BRO,a=0): # figura de bronce de pie
    rev(x,z,[(h*.16,y),(h*.13,y+h*.3),(h*.15,y+h*.55),(h*.17,y+h*.74),(h*.07,y+h*.82),(h*.075,y+h*.9),(h*.02,y+h)],c,7)
    k,s=np.cos(a),np.sin(a);cubo(x+k*h*.1,z+s*h*.1,a,h*.34,h*.07,y+h*.6,y+h*.68,2,c)
def caballo(x,z,y,a,h,c=BRO): # estatua ecuestre
    k,s=np.cos(a),np.sin(a);P_=lambda u,v:(x+k*u-s*v,z+s*u+k*v)
    for u in(-.34,.34):
        for v in(-.11,.11):X,Z_=P_(u*h,v*h);cubo(X,Z_,a,h*.07,h*.07,y,y+h*.42,2,c)
    cubo(x,z,a,h*.92,h*.3,y+h*.4,y+h*.68,2,c);X,Z_=P_(h*.5,0);cubo(X,Z_,a,h*.2,h*.16,y+h*.58,y+h*1.0,2,c);X,Z_=P_(h*.66,0);cubo(X,Z_,a,h*.3,h*.13,y+h*.86,y+h*1.02,2,c);figura(*P_(-h*.02,0),y+h*.62,h*.72,c,a)
# ---------- Estadio Centenario
def estadio():
    global lod,TR_E
    # malla polar sobre el modelo de superficie, en gradas; los pasajes entre tribunas quedan abiertos
    TR_=unary_union([Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>700]) for f in capa('tribunas') for p in polis(f['geometry']) if ES.distance(p.centroid)<170 and p.area>300]).buffer(.9).buffer(-.9).difference(unary_union([LineString([(u[0]-(v[0]-u[0])*.3,u[1]-(v[1]-u[1])*.3),v]).buffer(3.8,cap_style='flat') for u,v in [l.coords for l in SU['pasajes']]]));CAN=SU['can'].buffer(1.5)
    from shapely import contains_xy
    for lod in(0,1):
        dr,da=(2.,2.) if lod==0 else (6.,5.);ra=np.arange(54,142,dr);an=np.radians(np.arange(0,360,da));R_,A_=np.meshgrid(np.r_[ra,ra[-1]+dr],np.r_[an,2*np.pi],indexing='ij');X,Z_=508+R_*np.cos(A_),172+R_*np.sin(A_)
        ac=A_[0,:-1]+np.radians(da)/2
        xc,zc=508+(R_[:-1,:-1]+dr/2)*np.cos(A_[:-1,:-1]+np.radians(da)/2),172+(R_[:-1,:-1]+dr/2)*np.sin(A_[:-1,:-1]+np.radians(da)/2);M=contains_xy(TR_,xc,zc);ni,nj=M.shape
        # altura en cada radio, medida al medio de cada gajo: los pasajes vecinos no la contaminan
        rr=np.r_[ra,ra[-1]+dr];HC=np.full((ni,2,nj),np.nan)
        for e in(0,1):
            rm=rr[e:e+ni]+(.5 if e==0 else -.5)
            HC[:,e]=np.nanmedian([S_(508+(rm[:,None]+k)*np.cos(ac+w),172+(rm[:,None]+k)*np.sin(ac+w)) for k in(-.3,0,.3) for w in(-.01,0,.01)],0)
        HC=np.minimum(HC,28.6)
        for i in range(ni):
            for j in range(nj):
                if not M[i,j]:continue
                sect(xc[i,j],zc[i,j]);a=[(X[u,v],Z_[u,v]) for u,v in((i,j),(i,j+1),(i+1,j+1),(i+1,j))];cs=[(u,v) for u,v in((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
                # altura por vértice, tomada sólo de las celdas de tribuna que lo tocan
                hv=[max(float(np.mean([HC[i,e,w%nj] for w in(j,j+d_) if M[i,w%nj]])),suelo(*k)+.6) for (e,d_),k in zip(((0,-1),(0,1),(1,1),(1,-1)),a)];hm=sum(hv)/4;r=ra[i];th=(np.degrees(an[j])+360)%360
                cel=(int(th//11)+int(r//14))%5==0;base_=(206,208,210) if not cel else CEL
                if r<88:base_=(74,84,98) if (20>th or th>290 or 110<th<250) else (200,196,186)
                c=osc(base_,1.08 if (i%2) else .74) if lod==0 else osc(base_,.9)
                if lod==0: # escalón: huella plana y contrahuella
                    yb=(hv[0]+hv[1])/2;yt=(hv[2]+hv[3])/2;ym=min(yb,yt) if yt>yb else yb
                    q((a[1][0],ym,a[1][1]),(a[0][0],ym,a[0][1]),(a[3][0],ym,a[3][1]),(a[2][0],ym,a[2][1]),41,c)
                    if yt>yb+.05:q((a[2][0],yb,a[2][1]),(a[3][0],yb,a[3][1]),(a[3][0],yt,a[3][1]),(a[2][0],yt,a[2][1]),2,osc(c,.7))
                else:q((a[1][0],hv[1],a[1][1]),(a[0][0],hv[0],a[0][1]),(a[3][0],hv[3],a[3][1]),(a[2][0],hv[2],a[2][1]),41,c)
                # paredes donde termina la tribuna
                for (di,dj),(u,v) in zip(((-1,0),(1,0),(0,-1),(0,1)),((1,0),(3,2),(0,3),(2,1))):
                    k,l=i+di,(j+dj)%nj
                    if 0<=k<ni and M[k,l]:continue
                    p0,p1=a[u],a[v];g=min(suelo(*p0),suelo(*p1))-.6;h0,h1=hv[u],hv[v]
                    if di==1:h0=h1=max(h0,h1)+1.1
                    for a_,b_,ha,hb in((p0,p1,h0,h1),):
                        q((a_[0],g,a_[1]),(b_[0],g,b_[1]),(b_[0],hb,b_[1]),(a_[0],ha,a_[1]),41,osc(HOR,.82))
                        q((b_[0],g,b_[1]),(a_[0],g,a_[1]),(a_[0],ha,a_[1]),(b_[0],hb,b_[1]),41,osc(HOR,.9))
                    if di==1 and lod==0: # fachada exterior: pórticos de hormigón y huecos en sombra
                        C=Cara(p0,p1);C=C if C.n[0]*(p0[0]-508)+C.n[1]*(p0[1]-172)>0 else Cara(p1,p0);f=max(1,int((h0-g-1.5)//4.3))
                        for w in range(f):
                            y=g+.9+w*4.3
                            if y+3.4<h0-.6:C.r4(C.L*.14,C.L*.9,y,y+3.1,(21 if (j*7+w)%17==0 else 2),(255,)*3 if (j*7+w)%17==0 else (52,56,62),.06)
                            C.caja(0,C.L,y+3.5,y+3.9,.35,HOR,41,lados=0)
                        C.caja(0,C.L*.1,g,h0,.55,HOR,41,abajo=0)
    lod=0
    TR_E=TR_
    for g_ in (TR_.geoms if hasattr(TR_,'geoms') else [TR_]):
        if g_.area<60:continue
        EXTRA_H.append((0.,26.,[(float(a),float(b)) for a,b in Polygon(g_.exterior).simplify(.5).exterior.coords[:-1]]))
    # Torre de los Homenajes: fuste como una proa, nueve balcones y dos alas
    x,z=616.6,107.6;sect(x,z);y0=suelo(624,104);top=78.4;FU=[(618.3,104.2),(621.0,108.7),(619.7,109.4),(617.1,110.6),(614.7,106.2),(617.3,104.7)];ax=np.array([621-614.7,108.7-106.2]);ax=np.array([616.3-508,109.3-172]);ax/=np.hypot(*ax);tx=np.array([-ax[1],ax[0]])
    for lod in(0,1):
        prisma(FU,y0-1,62,BLA);prisma([(615.6,107.9),(617.2,107.),(618.9,107.6),(617.9,109.6),(616.3,109.3)],62,top-5,BLA);prisma([(616.0,108.),(617.1,107.5),(617.6,108.6),(616.5,109.)],top-5,top,hx('e6ecf0'))
        for al in([(614.7,106.2),(610.1,99.6),(612.1,98.6),(617.3,104.7)],[(617.1,110.6),(620.7,118.3),(622.8,117.2),(619.7,109.4)]):prisma(al,y0-1,31.5,BLA,2,True,.8)
        for k in range(9): # balcones semicirculares del lado de afuera
            y=30+k*3.6;cx,cz=x+ax[0]*2.6+1.,z+ax[1]*2.6;rev(cx,cz,[(2.3,y),(2.3,y+.35)],HOR,10 if lod==0 else 5);techo(Point(cx,cz).buffer(2.3,quad_segs=2),y+.36,HOR)
            if lod==0:rev(cx,cz,[(2.25,y+.35),(2.25,y+1.25)],BLA,10)
        C=Cara((x-tx[0]*1.1-ax[0]*2.4,z-tx[1]*1.1-ax[1]*2.4),(x+tx[0]*1.1-ax[0]*2.4,z+tx[1]*1.1-ax[1]*2.4))
        for k in range(12):C.r4(.5,C.L-.5,28+k*2.8,29.7+k*2.8,20+k%2,(255,)*3,.1)
    lod=0;EXTRA_H.append((y0-2,top,[(614,98.5),(622.8,104),(623,118),(619,118)]))
def obelisco():
    global lod
    x,z=-555,485;y=suelo(x,z);sect(x,z);a0=np.arctan2(-1,0)
    for lod in(0,1):
        N=6;hexa=lambda r:[(x+r*np.cos(a0+np.pi*k/3),z+r*np.sin(a0+np.pi*k/3)) for k in range(6)]
        prisma(hexa(10.6),y-.4,y+.75,GRA,1,False);prisma(hexa(9.6),y-.4,y+.76,GRA,1,False);H6=orient(Polygon(hexa(10.6)).difference(Polygon(hexa(9.6))));techo(H6,y+.76,GRA);techo(orient(Polygon(hexa(9.6))),y+.5,(90,170,190))
        prisma(hexa(5.),y,y+1.6,GRA,1);tri_=lambda r,f=0:[(x+r*np.cos(a0+2*np.pi*k/3+d),z+r*np.sin(a0+2*np.pi*k/3+d)) for k in range(3) for d in(-.22,.22)]
        prisma(tri_(3.3),y+1.6,y+7.5,GRA,1,True,.9);prisma(tri_(2.6),y+7.5,y+35.5,GRA,1,True,.52);prisma([(x+(u-x)*.52,z+(v-z)*.52) for u,v in tri_(2.6)],y+35.5,y+38.2,GRA,1,False,.02)
        for k in range(3):
            a=a0+np.pi/3+2*np.pi*k/3;px,pz=x+4.1*np.cos(a),z+4.1*np.sin(a);cubo(px,pz,a,1.9,2.2,y+1.6,y+3,1,GRA);figura(px,pz,y+3,5.,BRO,a+np.pi/2)
        for k in range(6):b=a0+np.pi*k/3;rev(x+11.9*np.cos(b),z+11.9*np.sin(b),[(.1,y),(.75,y+.35),(1.,y+1.),(.75,y+1.65),(.1,y+2.)],GRA,8 if lod==0 else 5,1)
    lod=0;EXTRA_H.append((y-1,y+3,[(float(a),float(b)) for a,b in hexa(10.7)]))
def plazas():
    global lod
    for lod in(0,1):
        # Cruz del Papa
        x,z=-600,249;y=suelo(x,z);sect(x,z);cubo(x,z,0,7,7,y,y+.8,1,hx('c8c4bc'));cubo(x,z,.35,1.15,1.15,y+.8,y+23.2,2,BLA);cubo(x,z,.35,9.4,1.1,y+15.6,y+16.8,2,BLA)
        # Monumento a la Bandera
        x,z=-526,68;y=suelo(x,z);sect(x,z);rev(x,z,[(2.,y),(2.,y+.6),(.4,y+.6),(.34,y+4),(.14,y+26.6),(.3,y+26.7),(.05,y+27.1)],hx('e4e6e8'),8);C=Cara((x+.2,z+.05),(x+11.,z+2.4));nf=9
        for D in(C,Cara((x+11.,z+2.4),(x+.2,z+.05))):
            inv=D is not C
            for f in range(nf):
                for k in range(5 if lod==0 else 2):
                    m=5 if lod==0 else 2;a_,b_=D.L*k/m,D.L*(k+1)/m;w=lambda s:.5*np.sin((D.L-s if inv else s)*.75)*(1 if not inv else -1);yy=y+19.2+f*.78;q(D.p(a_,yy,w(a_)),D.p(b_,yy,w(b_)),D.p(b_,yy+.78,w(b_)),D.p(a_,yy+.78,w(a_)),2,(246,246,244) if f%2==0 else (60,104,190))
            ca=(0,3.9) if inv else (D.L-3.9,D.L);D.r4(ca[0],ca[1],y+19.2+5*.78,y+19.2+7.02,2,(248,248,246),.62);m_=sum(ca)/2;yy=y+19.2+6*.78+.05;D.r4(m_-.75,m_+.75,yy-.75,yy+.75,2,(240,184,50),.68);V=[(m_+1.35*np.cos(t),yy+1.35*np.sin(t)) for t in np.arange(0,6.28,.785)]
            for a_,b_ in zip(V[::2],V[1::2]):D.r4(a_-.12,a_+.12,b_-.12,b_+.12,2,(240,184,50),.68) if 0 else None
        # General Rivera, frente a la Terminal
        x,z=-660,77;y=suelo(x,z);sect(x,z);cubo(x,z,0,6.4,4.4,y,y+.6,1,hx('bdb6aa'));cubo(x,z,0,4.4,2.5,y+.6,y+4.3,1,hx('b0a89c'));caballo(x,z,y+4.3,0,2.9)
        # La Carreta: tres yuntas, carreta y paisano a caballo
        x,z=288,-43;y=suelo(x,z)+.15;sect(x,z);a=.45;k,s=np.cos(a),np.sin(a);P_=lambda u,v:(x+k*u-s*v,z+s*u+k*v);BU=hx('6a6650');cubo(x,z,a,17,4.6,y-.3,y+.5,1,hx('a8a292'));y+=.5
        for u in(7.,4.3,1.6):
            for v in(-.75,.75):
                X,Z_=P_(u,v);cubo(X,Z_,a,2.1,.75,y+.65,y+1.6,2,BU);X,Z_=P_(u+1.25,v);cubo(X,Z_,a,.6,.5,y+.95,y+1.55,2,BU)
                if lod==0:
                    for e in(-.75,.75):X,Z_=P_(u+e,v);cubo(X,Z_,a,.22,.5,y,y+.7,2,BU)
            X,Z_=P_(u+1,0);cubo(X,Z_,a,.2,2.2,y+1.55,y+1.75,2,BU)
        X,Z_=P_(-3.4,0);cubo(X,Z_,a,4.2,1.9,y+1.3,y+1.9,2,BU);X,Z_=P_(-.5,0);cubo(X,Z_,a,3.6,.2,y+1.3,y+1.5,2,BU);n=7 if lod==0 else 4
        for j in range(n):
            t0,t1=np.pi*j/n,np.pi*(j+1)/n;f=lambda t,u:(*P_(u,-1.*np.cos(t)),y+1.9+1.75*np.sin(t))
            A_,B_,D_2,E_=f(t0,-5.5),f(t0,-1.3),f(t1,-1.3),f(t1,-5.5);g=lambda w:(w[0],w[2],w[1]);q(g(B_),g(A_),g(E_),g(D_2),2,osc(BU,1.15));q(g(A_),g(B_),g(D_2),g(E_),2,osc(BU,.7))
        for v in(-1.15,1.15):
            for j in range(10 if lod==0 else 6):
                m=10 if lod==0 else 6;t0,t1=2*np.pi*j/m,2*np.pi*(j+1)/m;f=lambda t,r:(lambda w:(w[0],y+1.25+r*np.sin(t),w[1]))(P_(-3.4+r*np.cos(t),v));q(f(t0,1.25),f(t1,1.25),f(t1,.95),f(t0,.95),2,BU);q(f(t1,1.25),f(t0,1.25),f(t0,.95),f(t1,.95),2,BU)
                if lod==0 and j%2==0:q(f(t0-.05,1.),f(t0+.05,1.),f(t0+.3,.15),f(t0-.3,.15),2,BU);q(f(t0+.05,1.),f(t0-.05,1.),f(t0-.3,.15),f(t0+.3,.15),2,BU)
        X,Z_=P_(-3,-3.6);caballo(X,Z_,y-.5,a,1.9)
        # Gattamelata, La Maestra, El Discóbolo, Soca
        for X,Z_,h,cab in((276,-189,2.9,1),(15,8,2.6,0),(272,-129,2.1,0),(208,-123,1.6,0),(-54,342,2.2,0),(-572,132,1.4,0)):
            y=suelo(X,Z_);sect(X,Z_);b=4.6 if cab else 2.;cubo(X,Z_,.4,3.6 if cab else 1.6,2. if cab else 1.6,y-.2,y+b,1,hx('cfc8ba'));caballo(X,Z_,y+b,.4,h) if cab else figura(X,Z_,y+b,h,BRO)
        # Fuente Luminosa de la rotonda
        x,z=-87,322;y=suelo(x,z);sect(x,z);n=20 if lod==0 else 10;rev(x,z,[(15.3,y-.3),(15.3,y+.8),(14.6,y+.8),(14.6,y+.45)],hx('cfcac0'),n,1);techo(Point(x,z).buffer(14.6,quad_segs=4),y+.5,(96,190,214));rev(x,z,[(5.,y+.4),(5.,y+1.5),(4.5,y+1.5)],hx('cfcac0'),12,1);techo(Point(x,z).buffer(4.5,quad_segs=3),y+1.4,(110,205,225))
        x,z=-577,138;y=suelo(x,z);sect(x,z);rev(x,z,[(5.4,y-.2),(5.4,y+.7),(4.9,y+.7)],hx('cfcac0'),12,1);techo(Point(x,z).buffer(4.9,quad_segs=3),y+.55,(96,200,214))
    lod=0
    for X,Z_,r,h in((-600,249,3.4,23),(-526,68,1.4,26),(-660,77,3,8),(276,-189,2,9),(15,8,1,7),(-87,322,15.2,2.2),(-577,138,5.3,2),(288,-43,0,0),(272,-129,.9,6)):
        y=suelo(X,Z_)
        if r:EXTRA_H.append((y-1,y+h,[(float(a),float(b)) for a,b in Point(X,Z_).buffer(r,quad_segs=3).exterior.coords[:-1]]))
    k,s=np.cos(.45),np.sin(.45);EXTRA_H.append((suelo(288,-43)-1,suelo(288,-43)+4,[(float(288+k*u-s*v),float(-43+s*u+k*v)) for u,v in((-8.5,-4.4),(8.5,-2.3),(8.5,2.3),(-8.5,2.3))]))
TERM=90223800
@hito(TERM)
def terminal(p,i,e): # Terminal y Shopping: caja de ladrillo y hormigón, frente vidriado al bulevar, lucernario y cúpula
    yr=e['su'];lad=(226,196,178);B_=orient(Polygon([(-793,-2),(-740,-5),(-737,8),(-716,7),(-713,-10),(-682,-8),(-672,162),(-706,171),(-712,150),(-726,152),(-724,172),(-782,178)]).buffer(0));B_=orient(p.simplify(1.2));yt=W[i][1];S=dict(c=lad,cl=HOR,tm=4,mod=6.4,pisos=[(4.4,'r',4.6,(.05,.86),{'v':20,'marco':0}),(1,'r',2.2,(.3,.72),{'v':18,'marco':0})],corn=.35,rem='.9',faja=1,fp=.25);Z,yy=cuerpo(B_,i,yt,S,yr=yr,rc=(150,148,142))
    C=hacia(Z,1,.05);L=C.L;m=L*.5
    C.caja(0,L,yt-2.6,yt+1.2,.7,HOR,41)
    muro_vidrio(rect(C,m-15,m+15,-4,3.4),yr-.3,yt+1.8,3.4,2.6,(150,190,205),hx('dfe3e4'),.3,.08)
    C.caja(m-20,m+20,yr+4.3,yr+4.9,7.5,hx('dfe3e4'),41)
    for k in range(-3,4):v=C.p(m+k*6,0,6.9);rev(v[0],v[2],[(.28,yr-.3),(.28,yr+4.3)],hx('dfe3e4'),6)
    t='TRES CRUCES';u=.42;texto(C,m-len(t)*6*u/2,yt+2.3,t,u,(255,236,206),3.2);C.caja(m-15,m+15,yt+1.8,yt+5.9,2.9,hx('3a4046'),2,n0=2.3)
    c=C.p(m,0,-18);R_=rect(C,L*.19,L*.83,-13,-20);bloque(R_,yt,yt+2.4,liso((196,214,220),58));talud(R_,yt+2.4,yt+4.,3.2,(200,220,226),58)
    x,z=-738,92;rev(x,z,[(8.6,yt),(8.6,yt+1.2),(7.9,yt+3.4),(6.,yt+5.4),(3.4,yt+6.8),(.1,yt+7.4)],(140,170,186),18 if lod==0 else 9,58)
    for xx,zz in((-756,25),(-750,150)):cubo(xx,zz,-.06,5,46,yt,yt+1.6,5,hx('a9acae'))
def anden(): # andenes: marquesina larga del lado de la playa de ómnibus
    global lod
    for lod in(0,1):
        for a,b in(((-829,112),(-819,166)),):
            sect(*a);C=Cara(a,b);y=suelo(*a);C.caja(0,C.L,y+4.4,y+4.8,8,hx('e2e4e4'),5)
            for k in range(7):v=C.p(C.L*(k+.5)/7,0,4);rev(v[0],v[2],[(.2,y-.2),(.2,y+4.4)],HOR,5)
    lod=0
