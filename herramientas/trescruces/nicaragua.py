# Nicaragua entre Acevedo Díaz y Duvimioso Terra, casa por casa. Lo ejecuta gen_tcr.py en dos partes:
# PARTE 1 reemplaza los volúmenes genéricos por frentes medidos (modelo de superficie IDE); PARTE 2 los dibuja con el atlas de nic_pinta.py.
# Marco local: u a lo largo de Nicaragua desde Acevedo Díaz, v hacia el sur.
NA=np.array([-861.,-245.]);_d=np.array([-757.,-256.])-NA;NU=_d/np.hypot(*_d);NV=np.array([-NU[1],NU[0]])
nw=lambda u,v:tuple(map(float,NA+NU*u+NV*v))
# nombre: planta (u,v), altura total, baja de la azotea respecto del pretil
NIC={'N1':([(9.5,-7.7),(18.7,-7.7),(18.7,-13.5),(9.5,-13.5)],6.3,1.3),'N2':([(18.7,-7.7),(26.8,-7.7),(26.8,-16),(18.7,-16)],6.3,.15),'N3':([(26.8,-7.7),(35.7,-7.7),(35.7,-16),(26.8,-16)],5.5,.8),
'N4':([(35.7,-7.7),(44.8,-7.7),(44.8,-16.4),(35.7,-16.4)],7.7,.5),'N5':([(44.8,-7.7),(53,-7.7),(53,-15.8),(44.8,-15.8)],5.6,.9),'N6':([(53,-7.7),(61.5,-7.7),(61.5,-13),(53,-13)],6.3,.1),'N7':([(61.5,-7.7),(70.7,-7.7),(70.7,-16),(61.5,-16)],7.9,.4),
'N8':([(70.7,-7.7),(78.3,-7.7),(78.3,-14),(70.7,-14)],4.3,.35),'N9':([(78.3,-7.7),(87,-7.7),(87,-17.5),(78.3,-17.5)],6.9,.5),'N10':([(87,-8.),(91.6,-8.),(94.8,-9.7),(94.8,-21),(87,-21)],9.2,.25),
'S1':([(21.2,8.3),(10.8,8.3),(9.5,9.6),(9.5,16.2),(21.2,16.2)],6.4,.15),'S2':([(29.6,8.3),(21.2,8.3),(21.2,16.2),(29.6,16.2)],6.8,.4),'S3':([(38,8.3),(29.6,8.3),(29.6,16.4),(38,16.4)],5.6,.8),'S4':([(44.2,8.3),(38,8.3),(38,16.4),(44.2,16.4)],4.2,.5),
'S5':([(50.6,8.3),(44.2,8.3),(44.2,16.5),(50.6,16.5)],4.4,.6),'S6':([(57.5,8.3),(50.6,8.3),(50.6,16.6),(57.5,16.6)],4.5,.65),'S7':([(65.2,8.3),(57.5,8.3),(57.5,17.2),(65.2,17.2)],4.2,.4),'S8':([(78,8.3),(65.2,8.3),(65.2,17.7),(68.1,17.8)],4.2,.4),
'S9':([(92.8,8.6),(84.6,8.9),(81.3,12.4),(89.4,20.6),(93,24.3),(96,21.8),(96,11.8)],3.9,.4)}
NPOL={k:orient(Polygon([nw(*q_) for q_ in v[0]])) for k,v in NIC.items()};NGID={k:990001+j for j,k in enumerate(NIC)};NIC_Z=Polygon([nw(*q_) for q_ in((2,-12),(102,-12),(102,12),(2,12))]);NTOD=unary_union([p.buffer(.06,join_style=2) for p in NPOL.values()]+[Polygon([nw(*q_) for q_ in((87,-7),(97,-7),(97,-21),(87,-21))])])
def _parte1(AL):
    out=[]
    for r in AL:
        if not r[1].intersects(NTOD) and not any(c[0].intersects(NTOD) for c in r[4]):out.append(r);continue
        cu=[]
        for k,(c,y) in enumerate(r[4]):
            d=c.difference(NTOD).buffer(-.3).buffer(.3);d=max(d.geoms,key=lambda g:g.area) if hasattr(d,'geoms') and len(d.geoms) else d
            if d.is_empty or d.area<(12 if k==0 else 6):
                if k==0:break
                continue
            cu.append((orient(Polygon(d.exterior)),y))
        if cu:out.append((r[0],cu[0][0],*r[2:4],cu,*r[5:]))
    for k,p in NPOL.items():
        su=NYS[k];out.append((NGID[k],p,su,su-.5,[(p,su+NIC[k][1]-(0 if k!='N6' else 2.4))],True))
    return out
NYS={k:float(np.mean([suelo(*nw(*q_)) for q_ in v[0][:2]]))+.16 for k,v in NIC.items()}
AL=_parte1(AL);SU['arb']=[a for a in SU['arb'] if not NIC_Z.contains(Point(a[0],a[1]))]
#PARTE2
ND=pickle.load(open(AQ+'/nic/datos.pkl','rb'));NB={}
def ne(P_,UV,c=(255,)*3):X=G[sec,lod];X[0].append(tuple(P_));X[1].append(tuple(UV));X[2].append((c,)*4)
def nuv(n,x,y):d=ND[n];a,b,w,h=d['uv'];return a+w*min(1,max(0,x/d['W'])),b+h*(1-min(1,max(0,y/d['H'])))
def npan(C,n,x0,x1,y0,y1,yb,z=0,xo=0,c=(255,)*3): # panel con la textura de su propio lugar
    if x1-x0<.005 or y1-y0<.005:return
    ne([C.p(x-xo,yb+y,z) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[nuv(n,x,y) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],c)
def ncar(P_,n,x,y,c=(255,)*3,t=.03): # cara chica con el color de un punto
    ne(P_,[nuv(n,x-t,y-t),nuv(n,x+t,y-t),nuv(n,x+t,y+t),nuv(n,x-t,y+t)],c)
def ncaj(C,n,x0,x1,y0,y1,yb,z1,z0=0,xo=0,c=(255,)*3,frente=True):
    if frente:npan(C,n,x0,x1,y0,y1,yb,z1,xo,c)
    a,b=x0-xo,x1-xo;u,v=yb+y0,yb+y1;xm,ym=(x0+x1)/2,(y0+y1)/2
    def tira(P_,X0,X1,Y0,Y1,k):ne(P_,[nuv(n,X0,Y0),nuv(n,X1,Y0),nuv(n,X1,Y1),nuv(n,X0,Y1)],osc(c,k))
    tira([C.p(a,v,z1),C.p(b,v,z1),C.p(b,v,z0),C.p(a,v,z0)],x0,x1,y1-.04,y1-.01,1.);tira([C.p(a,u,z0),C.p(b,u,z0),C.p(b,u,z1),C.p(a,u,z1)],x0,x1,y0+.01,y0+.04,.6)
    tira([C.p(a,u,z0),C.p(a,u,z1),C.p(a,v,z1),C.p(a,v,z0)],x0+.01,x0+.05,y0,y1,.85);tira([C.p(b,u,z1),C.p(b,u,z0),C.p(b,v,z0),C.p(b,v,z1)],x1-.05,x1-.01,y0,y1,.85)
def nba(C,x0,x1,y0,y1,z,c,g=.02): # barra lisa (caja fina)
    a=nuv('BLA',.2,.2);U4=[a]*4;ne([C.p(x0,y0,z+g),C.p(x1,y0,z+g),C.p(x1,y1,z+g),C.p(x0,y1,z+g)],U4,c);ne([C.p(x0,y1,z+g),C.p(x1,y1,z+g),C.p(x1,y1,z),C.p(x0,y1,z)],U4,osc(c,1.1))
    for x,k in((x0,0),(x1,1)):
        Q_=[C.p(x,y0,z),C.p(x,y0,z+g),C.p(x,y1,z+g),C.p(x,y1,z)];ne(Q_ if k==0 else Q_[::-1],U4,osc(c,.8))
def nreja(C,x0,x1,y0,y1,z,c,px=.13,py=None,g=.018,lat=True):
    if lod:return
    for x in np.linspace(x0,x1,max(2,round((x1-x0)/px)+1)):nba(C,x-g/2,x+g/2,y0,y1,z,c,g)
    for y in [y0+.03,y1-.03]+(list(np.linspace(y0,y1,max(2,round((y1-y0)/py)+1))[1:-1]) if py else []):nba(C,x0,x1,y-.015,y+.015,z,c,g)
    if lat and z>.1:
        D_=[(C.p(x0,0,0)[::2],C.p(x0,0,z)[::2]),(C.p(x1,0,z)[::2],C.p(x1,0,0)[::2])]
        for a,b in D_:
            K=Cara(b,a);m=max(1,round(z/px/1.4))
            for k in range(m):nba(K,z*k/m,z*k/m+g,y0,y1,0,c,g)
            for y in(y0+.03,y1-.03):nba(K,0,z,y-.015,y+.015,0,c,g)
def npla(C,x,y,z,s,gr=230): # mata de hojas
    global sec;k=sec;sec=SCV
    for a in(0,1.1,2.2):
        p=C.p(x,y,z);dx,dz=np.cos(a+x),np.sin(a+x);q((p[0]-dx*s,p[1]-s*.5,p[2]-dz*s),(p[0]+dx*s,p[1]-s*.5,p[2]+dz*s),(p[0]+dx*s,p[1]+s*1.1,p[2]+dz*s),(p[0]-dx*s,p[1]+s*1.1,p[2]-dz*s),56,(int(gr*.85),gr,int(gr*.7)))
    sec=k
def nmuro(C,n,yb,xo=0,x1=None,vis=None,vac=(),cajas=True,tapa=True):
    # pared con vanos hundidos: se divide en celdas entre los bordes de los vanos
    d=ND[n];W_=d['W'];x1=W_ if x1 is None else x1;H_s=d['hue'] if not lod else [h for h in d['hue'] if h[4]>.9];vis=vis or [(xo,x1,0,d['H'])]
    for a,b,y0,y1 in vis:
        HH=[(max(a,h[0]),min(b,h[1]),max(y0,h[2]),min(y1,h[3]),h[4]) for h in H_s if min(b,h[1])-max(a,h[0])>.05 and min(y1,h[3])-max(y0,h[2])>.05];VV=[(max(a,h[0]),min(b,h[1]),h[2],h[3],None) for h in vac];XS=sorted({a,b,*[v for h in HH+VV for v in h[:2]]})
        for p,r in zip(XS,XS[1:]):
            if r-p<.004:continue
            xm=(p+r)/2;yy=y0
            for h in sorted([h for h in HH+VV if h[0]<xm<h[1]],key=lambda h:h[2]):
                if h[2]>yy:npan(C,n,p,r,yy,h[2],yb,0,xo)
                yy=max(yy,h[3])
            npan(C,n,p,r,yy,y1,yb,0,xo)
        for a_,b_,c_,d_,e_ in HH:
            npan(C,n,a_,b_,c_,d_,yb,-e_,xo);A,B=a_-xo,b_-xo;u,v=yb+c_,yb+d_;o=.05
            ncar([C.p(A,u,0),C.p(A,u,-e_),C.p(A,v,-e_),C.p(A,v,0)],n,max(.04,a_-o),(c_+d_)/2,osc((255,)*3,.8));ncar([C.p(B,u,-e_),C.p(B,u,0),C.p(B,v,0),C.p(B,v,-e_)],n,min(W_-.04,b_+o),(c_+d_)/2,osc((255,)*3,.8))
            ncar([C.p(A,v,-e_),C.p(B,v,-e_),C.p(B,v,0),C.p(A,v,0)],n,(a_+b_)/2,min(d['H']-.04,d_+o),osc((255,)*3,.6));ncar([C.p(A,u,0),C.p(B,u,0),C.p(B,u,-e_),C.p(A,u,-e_)],n,(a_+b_)/2,max(.04,c_-o))
        if y0==0:ncar([C.p(a-xo,yb-.9,0),C.p(b-xo,yb-.9,0),C.p(b-xo,yb,0),C.p(a-xo,yb,0)],n,(a+b)/2,.05,(150,)*3)
        if cajas:
            for a_,b_,c_,d_,e_,k in d['caj']:
                if (lod and e_<.3) or a_>=b or b_<=a or c_>=y1 or d_<=y0:continue
                ncaj(C,n,max(a,a_),min(b,b_),c_,d_,yb,e_,0,xo)
        if tapa:g=.22;ne([C.p(a-xo,yb+y1,0),C.p(b-xo,yb+y1,0),C.p(b-xo,yb+y1,-g),C.p(a-xo,yb+y1,-g)],[nuv('GRI',1,1),nuv('GRI',4,1),nuv('GRI',4,1.3),nuv('GRI',1,1.3)]);ne([C.p(b-xo,yb+max(y0,y1-1.4),-g),C.p(a-xo,yb+max(y0,y1-1.4),-g),C.p(a-xo,yb+y1,-g),C.p(b-xo,yb+y1,-g)],[nuv('GRI',0,2),nuv('GRI',5,2),nuv('GRI',5,3.4),nuv('GRI',0,3.4)])
def nlat(a,b,y0,y1,t='LAT',c=(255,)*3): # medianera
    C=Cara(a,b);m=max(1,round(C.L/5.8));H=y1-y0
    for k in range(m):
        x0,x1=C.L*k/m,C.L*(k+1)/m;ne([C.p(x0,y0),C.p(x1,y0),C.p(x1,y1),C.p(x0,y1)],[nuv(t,0,max(0,6-H)),nuv(t,min(6,x1-x0),max(0,6-H)),nuv(t,min(6,x1-x0),6),nuv(t,0,6)],c)
def ntecho(p,y,c=(178,172,164)):
    global sec;k=sec;sec=SCV0;techo(p,y,c);sec=k
def nbow(C,b,d,n,yb,N=8): # saliente curvo
    x0,x1,y0,y1=b;N=N if not lod else 4;X_=np.linspace(x0,x1,N+1);f=lambda x:d*max(0,1-abs((2*x-x0-x1)/(x1-x0))**3.2)**.5;Q_=[(x,f(x)) for x in X_]
    for (a,m),(e,k) in zip(Q_,Q_[1:]):
        ne([C.p(a,yb+y0,m),C.p(e,yb+y0,k),C.p(e,yb+y1,k),C.p(a,yb+y1,m)],[nuv(n,a,y0),nuv(n,e,y0),nuv(n,e,y1),nuv(n,a,y1)]);ncar([C.p(a,yb+y1,m),C.p(e,yb+y1,k),C.p(e,yb+y1,0),C.p(a,yb+y1,0)],n,(a+e)/2,y1-.05);ncar([C.p(a,yb+y0,0),C.p(e,yb+y0,0),C.p(e,yb+y0,k),C.p(a,yb+y0,m)],n,(a+e)/2,y0+.04,(150,)*3)
NEG=(30,30,32);BLN=(232,232,228)
def naire(C,n,yb,xo=0):
    for a,b,y0,y1 in ND[n].get('aire',[]):
        ncaj(C,'BLC',0+a-xo,b-xo,y0,y1,yb,.34) if 0 else None;x,w=a-xo,.82;h=.56;nba(C,x,x+w,yb+y0,yb+y0+h,.06,(222,222,218),.28)
        if lod==0:
            m=(x+w*.42,yb+y0+h/2);V=[C.p(m[0]+.2*np.cos(t),m[1]+.2*np.sin(t),.35) for t in np.arange(0,6.28,np.pi/4)];U4=[nuv('BLA',.2,.2)]*4;ne([V[0],V[1],V[2],V[3]],U4,(70,72,74));ne([V[3],V[4],V[7],V[0]],U4,(70,72,74));ne([V[4],V[5],V[6],V[7]],U4,(70,72,74))
def casa_nic(k):
    global sec,lod,SCV,SCV0
    pu,H,ba=NIC[k];yb=NYS[k];V=[nw(*q_) for q_ in pu];c_=NPOL[k].centroid;ce='v%d_%d'%(int(c_.x//130),int(c_.y//170));SCV0='0'+ce;SCV='0'+ce
    for lod in(0,1):
        sec='7nic';norte=k[0]=='N';C=Cara(V[1],V[0]);T=yb+H-ba;n=len(V);ini=1;ND_=ND[k]
        if k=='N1':
            nmuro(C,k,yb);[nreja(C,a,b,yb+c,yb+d,.2,NEG,.13,.55) for a,b,c,d in ND_['reja']]
            nmuro(Cara(V[0],V[3]),k,yb,0,5.8,[(0,2.35,0,H),(2.35,5.8,0,H)],cajas=False)
            a,b=nw(13.4,-9.2),nw(18.6,-9.2);a2,b2=nw(13.4,-12.8),nw(18.6,-12.8);S_2=orient(Polygon([a,b,b2,a2]))
            for e,f in((b,a),(b2,b),(a2,b2),(a,a2)):nlat(e,f,T,T+2.,'GRI',(190,184,176))
            ntecho(S_2.buffer(.25,join_style=2),T+2.02,(128,140,128));K=nw(17.6,-11);rev(K[0],K[1],[(.14,T+2),(.14,T+3.1),(.24,T+3.1),(.24,T+3.3)],(120,116,110),6);ini=1
        elif k=='N6':
            yT=3.84;xr=4.3;nmuro(C,k,yb,vis=[(0,8.5,0,yT),(xr,8.5,yT,H)],tapa=False);T=yb+yT-.08
            R0,R1,R2,R3=nw(53+xr,-7.7),nw(61.5,-7.7),nw(61.5,-11.6),nw(53+xr,-11.6);nlat(R0,R3,T,yb+H,'BLC');nlat(R2,R1,T,yb+H);nlat(R3,R2,T,yb+H,'BLC');ntecho(orient(Polygon([R0,R1,R2,R3]).buffer(.18,join_style=2)),yb+H+.04,(128,96,80))
            for y in(.18,.5,.82):nba(C,.15,xr-.05,T+y,T+y+.12,-.1,(74,52,44),.06)
            for x in(.15,1.5,2.85,xr-.12):nba(C,x,x+.1,T,T+1.,-.16,(64,46,40),.1)
            K=nw(53.+1.6,-10.6);cubo(K[0],K[1],np.arctan2(NU[1],NU[0]),1.2,.7,T,T+2.3,2,(122,54,52));[npla(C,x,T+.5,-.8,.55) for x in(.9,1.9,3.3)]
        elif k=='N10':
            yo=3.01;nmuro(C,k,yb,0,4.6,[(0,4.6,0,yo)],cajas=False,tapa=False);nmuro(Cara(V[2],V[1]),k,yb,4.6,8.2,[(4.6,8.2,0,yo)],cajas=False,tapa=False);nmuro(Cara(V[3],V[2]),k,yb,3.3,10,[(3.3,10,0,yo)],cajas=False,tapa=False);Q_=Cara(V[3],V[2]);nmuro(Cara(V[3],Q_.p(6.7,0)[::2]),k,yb,3.3,7.9,[(3.3,7.9,0,yo)],cajas=False,tapa=False)
            B=[nw(87,-7.),nw(97,-7.),nw(97,-21),nw(87,-21)];C=Cara(B[1],B[0]);nmuro(C,k,yb,0,10,[(0,10,yo,H)]);E_=Cara(B[2],B[1])
            ND['N10']['W'];nmuro(Cara(E_.p(7,0)[::2],B[1]),k,yb,0,7,[(0,7,yo,H)],cajas=False);nmuro(Cara(B[2],E_.p(7,0)[::2]),k,yb,0,7,[(0,7,yo,H)],cajas=False);nlat(B[0],B[3],yb+yo,yb+H,'BLC');nlat(B[3],B[2],yb+yo,yb+H,'BLC');P_=orient(Polygon(B));ntecho(P_,yb+H-.25,(150,146,138))
            U4=[nuv('BLC',1,1),nuv('BLC',5,1),nuv('BLC',5,5),nuv('BLC',1,5)];ne([(*[B[j][0]],yb+yo,B[j][1]) for j in range(4)],U4,(170,)*3);T=yb+yo
            for x in(3.5,6.8):nba(C,x,x+.05,yb+H,yb+H+1.3,-3,NEG,.05)
            nba(C,3.5,6.85,yb+H+1.25,yb+H+1.3,-3,NEG,.05)
        elif k=='S1':
            nmuro(C,k,yb);naire(C,k,yb);O=Cara(V[2],V[1]);S_2=Cara(V[3],V[2]);L0=O.L;nmuro(O,'S1b',yb,0,L0,cajas=False);nmuro(S_2,'S1b',yb,L0,L0+S_2.L,cajas=False)
            for a,b,c,d in ND_['porche']:nreja(C,a,b,yb+.3,yb+1.28,-.04,BLN,.12,lat=False);nba(C,a,b,yb+c-.05,yb+.32,-.12,(214,212,206),.14)
            for x in np.linspace(1.3,6.5,6):npla(C,x,yb+.9+.2*np.sin(x*3),-.9-.3*np.cos(x*5),.62,215)
            ini=3
        elif k=='S2':
            nmuro(C,k,yb);a,b,c,d=ND_['bal'];nreja(C,a+.04,b-.04,yb+d,yb+d+1.0,.98,NEG,.11,.35)
            if lod==0:[npla(C,x,yb+d+.25,.78,.3+.06*np.sin(x*7),225) for x in np.arange(a+.35,b-.2,.62)]
        elif k=='S3':
            xh,yl=5.83,3.33;nmuro(C,k,yb,vis=[(0,xh,0,H),(xh,8.4,0,yl)]);p_=C.p(xh,0);T=yb+yl-.35
            a,b=p_[::2],C.p(xh,0,-7.9)[::2];nlat(a,b,T,yb+H-.3) if 0 else nlat(b,a,T,yb+H-.3);nlat(a,b,T,yb+H-.3)
            e=V[0];ntecho(orient(Polygon([V[0],a,b,V[3]]).buffer(0)),yb+H-ba,(160,140,132))
            for x in np.arange(xh+.08,8.3,.17):nba(C,x,x+.11,yb+yl,yb+yl+.72+.05*np.sin(x*9),-.12,(132,34,30),.03)
        elif k=='S6':
            vac=[(2.75,4.77,3.83,4.24)];nmuro(C,k,yb,vac=vac,tapa=False);a,b,c,d=vac[0]
            K=nw(57.5-6.6,9.6);cubo(K[0],K[1],np.arctan2(NU[1],NU[0]),.6,.6,T,T+1.9,4,(216,150,130))
        elif k=='S9':
            nmuro(C,k,yb,x1=C.L);O=Cara(V[6],V[0]);nmuro(O,'S9b',yb,x1=O.L);M_=Cara(V[1],V[2]);nmuro(M_,'S9m',yb,x1=M_.L,vis=[(0,M_.L,0,3.4)],tapa=False);nlat(V[1],V[2],yb+3.4,yb+H,'AZO',(120,160,255));nmuro(Cara(V[5],V[6]),'S9b',yb,0,4.5,cajas=False);nmuro(Cara(V[5],Cara(V[5],V[6]).p(4.5,0)[::2]),'S9b',yb,0,4.5,cajas=False);ini=99;nlat(V[2],V[3],yb,T+.3,'GRI');nlat(V[3],V[4],yb,T+.3,'GRI');nlat(V[4],V[5],yb,T+.3,'GRI')
        else:nmuro(C,k,yb)
        if k=='N4':
            [nreja(C,a,b,yb+c,yb+d,.2,NEG,.16,.5) for a,b,c,d in ND_['reja']]
        if k in('N5','N9'):b,d=ND_['bow'];nbow(C,b,d,k,yb)
        if k=='N9':naire(C,k,yb)
        if k=='N7':
            a,b,c,d=ND_['bal'];ncaj(C,k,a,b,c,d,yb,.95);yy=yb+d;nba(C,a,b,yy+.62,yy+.74,.86,(70,48,42),.08);nba(C,a,b,yy+.3,yy+.36,.88,(70,48,42),.04)
            for x in(a+.02,a+3.1,a+6.3,b-.24):ncaj(C,k,x,x+.2,d,d+.72,yb,.95,.75) if 0 else nba(C,x,x+.2,yy,yy+.66,.75,(150,186,160),.19)
            for x0_ in(a,b-.05):K=Cara(*( (C.p(x0_,0,.9)[::2],C.p(x0_,0,0)[::2]) ));nba(K,0,.9,yy+.62,yy+.74,0,(70,48,42),.06)
            if lod==0:[npla(C,x,yy+y_,.8,s) for x,y_,s in((.4,.25,.5),(.9,.15,.4),(5.1,.0,.42),(5.9,-.3,.5),(6.7,-.25,.42),(7.9,-.2,.4))]
            nreja(C,*[v+(yb if j>1 else 0) for j,v in enumerate(ND_['reja'][0])],.16,NEG,.12);nreja(C,.2,9,yb+H,yb+H+.75,-.15,(190,194,186),.16,lat=False);nba(C,4.4,4.75,yb+H,yb+H+.85,-.3,(60,70,62),.3)
        if k=='N2':nba(C,3.9,3.94,yb+H,yb+H+.2,0,NEG,.03)
        # medianeras, fondo y azotea
        if ini<99:
            for j in range(ini,n):
                a,b=V[j],V[(j+1)%n]
                if k=='N1' and j==3 or k=='N10':continue
                nlat(a,b,yb-.6,(yb+H-.3) if k not in('N6','S3') else T+.3) if Cara(a,b).n[0]*(a[0]-c_.x)+Cara(a,b).n[1]*(a[1]-c_.y)>0 else nlat(b,a,yb-.6,(yb+H-.3) if k not in('N6','S3') else T+.3)
        if k!='N10':ntecho(NPOL[k],T,(176,170,160))
        # azotea: tanques y antenas
        for u_,v_ in {'N3':[(28.,-9.6),(32.9,-9.6)],'S4':[(39.6,10.5),(43.4,10.8)],'N9':[(85,-12)]}.get(k,[]):
            X_=nw(u_,v_);cubo(X_[0],X_[1],0,1.1,1.1,T,T+.5,2,(160,154,146)) ;rev(X_[0],X_[1],[(.5,T+.5),(.5,T+1.5),(.36,T+1.62),(.01,T+1.66)],(44,44,48),10 if lod==0 else 6)
        for u_,v_ in {'N2':[(20,-10)],'N3':[(34.5,-10)],'N6':[(58.6,-10.5)],'S2':[(23,11)],'S8':[(68,11)],'N10':[(95,-11)]}.get(k,[]):
            X_=nw(u_,v_);t0=yb+H;K=Cara(nw(u_+.5,v_),nw(u_-.5,v_));nba(K,.48,.52,t0-.5,t0+2.6,0,(110,110,112),.03)
            if lod==0:
                nba(K,-.1,1.1,t0+2.5,t0+2.53,0,(130,130,132),.02)
                for j in range(6):P_=K.p(j*.22-.05,t0+2.5,0);M_=Cara(K.p(j*.22-.05,0,.3)[::2],K.p(j*.22-.05,0,-.3)[::2]);nba(M_,0,.6,t0+2.5,t0+2.52,0,(130,130,132),.015)
    lod=0
for _k in NGID:H_[NGID[_k]]=(lambda k:lambda p,i,e:casa_nic(k))(_k)
def platano(u,v,h,r,sem,joven=False): # plátano con tronco ramificado y copa por racimos
    global sec,lod;x,z=nw(u,v);y=suelo(x,z)+.14;rn=np.random.default_rng(sem);ce='v%d_%d'%(int(x//130),int(z//170));ram=[];pun=[]
    def tramo(a,b,ra,rb):ram.append((np.array(a),np.array(b),ra,rb))
    base=np.array([x,y,z]);ho=h*(.27 if not joven else .4);top=base+[rn.uniform(-.25,.25),ho,rn.uniform(-.25,.25)];r0=.36*h/17+.05 if not joven else .05;tramo(base-[0,.1,0],base+[0,.5,0],r0*1.5,r0*1.08);tramo(base+[0,.5,0],top,r0*1.08,r0*.9);tramo(top,top+[0,r0*1.5,0],r0*.9,r0*.25)
    nb=4 if not joven else 3
    for k in range(nb):
        a=2*np.pi*k/nb+rn.uniform(-.35,.35);m1=top+np.array([np.cos(a)*r*.3,h*.2,np.sin(a)*r*.3]);tramo(top-(m1-top)*.12-[0,r0*.6,0],m1,r0*.74,r0*.42)
        for j in range(3):
            a2=a+(j-1)*.75+rn.uniform(-.2,.2);al=rn.uniform(.16,.4)*h;rr=r*rn.uniform(.4,.72);m2=m1+np.array([np.cos(a2)*rr,al,np.sin(a2)*rr]);tramo(m1,m2,r0*.36,r0*.12);pun+=[(m2,1.),((m1+m2)/2+[0,.5,0],.8)];
            for _ in range(6):pun.append((m2+rn.uniform(-1,1,3)*[r*.36,h*.1,r*.36],rn.uniform(.55,.95)))
    for lod in(0,1):
        sec='7nic'
        for a,b,ra,rb in ram:
            d=b-a;L_=np.linalg.norm(d);d=d/L_;e1=np.cross(d,[0,0,1.] if abs(d[2])<.8 else [1.,0,0]);e1/=np.linalg.norm(e1);e2=np.cross(d,e1);N=(8 if ra>.2 else 5) if not lod else 4
            for k in range(N):
                t0,t1=2*np.pi*k/N,2*np.pi*(k+1)/N;f=lambda o,t,rr:tuple(o+(e1*np.cos(t)+e2*np.sin(t))*rr);ne([f(a,t1,ra),f(a,t0,ra),f(b,t0,rb),f(b,t1,rb)],[nuv('COR',2*(k+1)/N,0),nuv('COR',2*k/N,0),nuv('COR',2*k/N,min(4,L_)),nuv('COR',2*(k+1)/N,min(4,L_))],(235,)*3)
        sec='1'+ce;S_2=pun if not lod else pun[::4]
        for o,k in S_2:
            s=(.1 if not joven else .2)*r*k*(1.35 if not lod else 2.7)+.34;a=rn.random()*3.1;gr=int(rn.uniform(165,235));cg=(min(255,int(gr*rn.uniform(1.08,1.45))),gr,int(gr*.62))
            for w in range(3 if not lod else 2):dx,dz=np.cos(a+w*1.05),np.sin(a+w*1.05);ti=rn.uniform(-.35,.35)*s;q((o[0]-dx*s,o[1]-s*.85,o[2]-dz*s),(o[0]+dx*s,o[1]-s*.85,o[2]+dz*s),(o[0]+dx*s+dz*ti,o[1]+s*.85,o[2]+dz*s-dx*ti),(o[0]-dx*s+dz*ti,o[1]+s*.85,o[2]-dz*s-dx*ti),56,cg)
    lod=0;ARB.append((x,z))
NARB=[(8.,-5.3,15.5,5.2,1,0),(18.9,-5.2,4.6,1.1,2,1),(47.6,-5.2,17.2,5.6,3,0),(61.9,-5.2,18.2,5.2,4,0),(75.6,-5.2,18.4,5.8,5,0),(8.6,4.5,12.5,4.4,6,0),(41.4,4.5,12.8,4.8,7,0),(59.4,4.5,12.2,4.4,8,0),(71.8,4.5,4.9,1.1,9,1),(88.6,4.6,13.2,4.6,10,0)]
def calle_nic():
    global sec,lod;lib=SU['ace'].intersection(Polygon([nw(*q_) for q_ in((5.5,-10.6),(98.6,-10.6),(98.6,10.6),(5.5,10.6))])).difference(unary_union(list(NPOL.values())));A4=Polygon([nw(*q_) for q_ in((5.5,-10.6),(98.6,-10.6),(98.6,10.6),(5.5,10.6))])
    lib=lib.union(A4.intersection(Polygon([nw(*q_) for q_ in((9,-10.5),(97.5,-10.5),(97.5,-6.6),(9,-6.6))]))).difference(unary_union(list(NPOL.values()))) # donde el frente real avanza o retrocede respecto del parcelario
    M=STRtree([lib]);lo=lambda x,z:((x-NA[0])*NU[0]+(z-NA[1])*NU[1],(x-NA[0])*NV[0]+(z-NA[1])*NV[1])
    for lod in(0,1):
        sec='7nic';p_=2. if lod else 1.
        for i in np.arange(4,100,p_):
            for j in np.arange(-11,11,p_):
                if -3<j+p_/2<2.5:continue
                c=Polygon([nw(i,j),nw(i+p_,j),nw(i+p_,j+p_),nw(i,j+p_)]).intersection(lib)
                for g in [k for k in (c.geoms if hasattr(c,'geoms') else [c]) if k.geom_type=='Polygon' and k.area>.02]:
                    for t in cdt(g).geoms:
                        V=orient(t).exterior.coords[:3][::-1];U_=[(lo(*v)[0]-i+i%4,lo(*v)[1]-j+(j+12)%4) for v in V];P_=[(v[0],suelo(*v)+NAL,v[1]) for v in V];W4=[nuv('VER',*w) for w in U_];ne([*P_,P_[2]],[*W4,W4[2]])
        pj=Polygon([nw(*q_) for q_ in((77.9,8.5),(84.6,9.),(81.3,12.5),(74.2,19.9),(66,20),(68.2,17.9))]).difference(unary_union([P[i_] for i_ in I]).buffer(.02)) # pasaje
        for g in [k for k in (pj.geoms if hasattr(pj,'geoms') else [pj]) if k.geom_type=='Polygon']:
            for t in cdt(g).geoms:V=orient(t).exterior.coords[:3][::-1];P_=[(v[0],suelo(*v)+NAL+.03,v[1]) for v in V];ne([*P_,P_[2]],[nuv('BLA',.2,.2)]*4,(92,92,96))
        for u,v,h,r,s,jv in NARB: # alcorque
            w=.72 if not jv else .5;V=[nw(u-w,v+w),nw(u+w,v+w),nw(u+w,v-w),nw(u-w,v-w)];ne([(x,suelo(x,z)+NAL+.015,z) for x,z in V],[nuv('TIE',*k) for k in((0,0),(1.5,0),(1.5,1.5),(0,1.5))])
        if not lod: # hojas caídas, sueltas: más contra el cordón y al pie de los árboles
            rn=np.random.default_rng(77);U4=[nuv('BLA',.2,.2)]*4
            for k in range(900):
                u=rn.uniform(6,98);m=rn.random()
                if m<.62:v=(-4.05+abs(rn.normal(0,.22))) if rn.random()<.5 else 3.35-abs(rn.normal(0,.22))
                else:t=NARB[rn.integers(len(NARB))];u,v=t[0]+rn.normal(0,1.6),t[1]+rn.normal(0,.9)
                e=.03 if -4.15<v<3.45 else NAL+.02;a=rn.uniform(0,6.3);w=rn.uniform(.05,.1);x,z=nw(u,v);y=suelo(x,z)+e;c=osc((188,122,48) if rn.random()<.6 else (150,92,44) if rn.random()<.6 else (176,164,70),rn.uniform(.7,1.15));k0,s0=np.cos(a)*w,np.sin(a)*w;ne([(x+k0,y,z+s0),(x+s0*.7,y+.015,z-k0*.7),(x-k0,y,z-s0),(x-s0*.7,y+.02,z+k0*.7)],U4,c)
    lod=0
    for u,v,h,r,s,jv in NARB:platano(u,v,h,r,s,bool(jv))
    # postes con luminaria y cables
    PO=[(10.4,-4.9,1),(44.2,-4.9,1),(85.2,-4.9,1),(25.6,4.3,-1),(66.2,4.3,-1)]
    for lod in(0,1):
        for u,v,s in PO:
            x,z=nw(u,v);y=suelo(x,z);sec='1v%d_%d'%(int(x//130),int(z//170));rev(x,z,[(.15,y-.1),(.11,y+5),(.085,y+8.6)],(140,128,112),7 if not lod else 3);e=NV*s;q((x,y+8.1,z),(x+e[0]*2,y+8.5,z+e[1]*2),(x+e[0]*2,y+8.58,z+e[1]*2),(x,y+8.2,z),2,(90,92,92));cubo(x+e[0]*2.1,z+e[1]*2.1,np.arctan2(e[1],e[0]),.75,.3,y+8.44,y+8.58,29,(255,240,214))
            LUZ.append((x,z)) if not lod else None
        sec='7nic';U4=[nuv('BLA',.2,.2)]*4
        def cable(a,b,fl,g=.03,n=10):
            n=n if not lod else 4;a,b=np.array(a),np.array(b);P_=[a+(b-a)*t-[0,fl*4*t*(1-t),0] for t in np.linspace(0,1,n+1)]
            for p0,p1 in zip(P_,P_[1:]):ne([p0,p1,p1+[0,g,0],p0+[0,g,0]],U4,(26,26,28))
        for A_,B_ in((PO[0],PO[1]),(PO[1],PO[2]),(PO[3],PO[4])):
            for dy in(7.9,7.55,7.1):(x0,z0),(x1,z1)=nw(*A_[:2]),nw(*B_[:2]);cable((x0,suelo(x0,z0)+dy,z0),(x1,suelo(x1,z1)+dy,z1),.55)
        if not lod:
            for A_,u1,v1,hh in((PO[0],16,-7.7,4.9),(PO[0],24,-7.7,3.6),(PO[1],38,-7.7,4.2),(PO[1],50,-7.7,4.9),(PO[2],80,-7.7,3.5),(PO[2],73,-7.7,3.9),(PO[3],31,8.3,3.6),(PO[3],20,8.3,5.9),(PO[4],60,8.3,3.6),(PO[4],70,8.3,3.6)):(x0,z0),(x1,z1)=nw(*A_[:2]),nw(u1,v1);cable((x0,suelo(x0,z0)+7.1,z0),(x1,suelo(x1,z1)+hh,z1),.35,.02)
        x,z=nw(11.2,5.);y=suelo(x,z);sec='1v%d_%d'%(int(x//130),int(z//170));rev(x,z,[(.045,y),(.045,y+2.9)],(44,66,60),5);cubo(x,z,np.arctan2(NU[1],NU[0]),.5,.04,y+2.45,y+2.85,2,(40,104,84))
    lod=0
    for k,p in NPOL.items():EXTRA_H.append((NYS[k]-1,NYS[k]+NIC[k][1],[(float(a),float(b)) for a,b in p.exterior.coords[:-1]]))
    EXTRA_H.append((NYS['N10']+3.,NYS['N10']+9.2,[nw(87,-7),nw(97,-7),nw(97,-21),nw(87,-21)]))
    for u,v,_,_,_,jv in NARB:
        if not jv:x,z=nw(u,v);y=suelo(x,z);EXTRA_H.append((y-1,y+4,[(float(a),float(b)) for a,b in Point(x,z).buffer(.45,quad_segs=2).exterior.coords[:-1]]))
