# Acevedo Díaz entre Nicaragua y Miguelete: iglesia, muros pintados, ocho frentes y la salida del pasaje. Lo ejecuta gen_tcr.py en dos partes, después de nicaragua.py.
# Marco local: u a lo largo de Acevedo Díaz desde Nicaragua, v hacia el oeste (la iglesia queda del lado positivo).
AA=np.array([-860.6025,-245.2508]);_d=np.array([-848.1912,-129.9829])-AA;AU=_d/np.hypot(*_d);AV=np.array([-AU[1],AU[0]])
aw=lambda u,v:tuple(map(float,AA+AU*u+AV*v))
ACE={'WN':([(57,7.1),(11.5,7.1),(8.8,10.4),(8.8,12.2),(12.3,8.5),(57,8.5)],6.8),'IGL':([(77.7,7.1),(57,7.1),(57,8.4),(77.7,8.4)],7.4),'WM':([(106.6,21),(93.2,7.1),(77.7,7.1),(77.7,8.4),(92.6,8.4),(105.6,21.9)],5.8),
'NAVE':([(65.2,8.45),(74.3,8.45),(74.3,24.5),(86.5,24.5),(86.5,33.5),(74.3,33.5),(74.3,47.5),(65.2,47.5),(65.2,33.5),(53.2,33.5),(53.2,24.5),(65.2,24.5)],9.6),'TORRE':([(61,8.45),(65.1,8.45),(65.1,12.4),(61,12.4)],13.2),
'E2':([(16.45,-9.2),(26.7,-9.2),(26.7,-20),(16.45,-20)],6.1),'E3':([(26.7,-9.2),(39.3,-9.2),(39.3,-18.6),(26.7,-18.6)],7.),'E4':([(39.3,-9.2),(57.2,-9.2),(57.2,-15.2),(39.3,-15.2)],7.1),
'E6':([(85.9,-10.9),(90.5,-9.3),(90.5,-21.8),(80.5,-21.8),(76.6,-19.1)],4.5),'E7':([(90.5,-9.3),(98.4,-9.3),(98.4,-21.6),(90.5,-21.6)],6.),'E8':([(98.4,-9.3),(104.6,-9.3),(108.2,-13),(108.2,-21.4),(98.4,-21.4)],4.8)}
APOL={k:orient(Polygon([aw(*q_) for q_ in v[0]])) for k,v in ACE.items()};AGID={k:990101+j for j,k in enumerate(ACE)};ACE_Z=Polygon([aw(*q_) for q_ in((-1,-10.5),(113,-10.5),(113,9),(-1,9))]);ATOD=unary_union([p.buffer(.06,join_style=2) for p in APOL.values()])
# resto de la manzana de la iglesia, medido: alas, patio, salón del fondo (antes era un solo bloque)
ALAS=[([(44,8.6),(61,8.6),(61,12.5),(65.1,12.5),(65.1,24.4),(44,24.4)],4.1),([(74.4,8.5),(92.6,8.5),(106,22.6),(106,23),(74.4,23)],4.4),([(87.8,23.2),(107,23.2),(107,33),(87.8,33)],10.4),([(44,24.5),(53.1,24.5),(53.1,37),(44,37)],4.9),([(53.2,33.6),(65.1,33.6),(65.1,37),(53.2,37)],4.),([(44,51),(72,51),(72,59.5),(44,59.5)],8.9),([(40,44),(43.9,44),(43.9,59.5),(40,59.5)],9.9),([(72.1,47.6),(79,47.6),(79,59.5),(72.1,59.5)],5.6),([(74.4,33.6),(80,33.6),(80,47.5),(74.4,47.5)],4.2),([(80.1,33.6),(107,33.6),(107,38.4),(80.1,38.4)],3.6)]
AYS={k:float(np.mean([suelo(*aw(*q_)) for q_ in v[0][:2]]))+.16 for k,v in ACE.items()};AYS['NAVE']=AYS['TORRE']=AYS['IGL']
def _parte_ace(AL):
    out=[]
    for r in AL:
        if r[0]==906212:continue
        if not r[1].intersects(ATOD) or 990000<r[0]<990100:out.append(r);continue
        cu=[]
        for k,(c,y) in enumerate(r[4]):
            d=c.difference(ATOD).buffer(-.3).buffer(.3);d=max(d.geoms,key=lambda g:g.area) if hasattr(d,'geoms') and len(d.geoms) else d
            if d.is_empty or d.area<(12 if k==0 else 6):
                if k==0:break
                continue
            cu.append((orient(Polygon(d.exterior)),y))
        if cu:out.append((r[0],cu[0][0],*r[2:4],cu,*r[5:]))
    for k,p in APOL.items():out.append((AGID[k],p,AYS[k],AYS[k]-.5,[(p,AYS[k]+ACE[k][1])],True))
    for j,(pu,h) in enumerate(ALAS):p=orient(Polygon([aw(*q_) for q_ in pu])).difference(ATOD);p=max(p.geoms,key=lambda g:g.area) if hasattr(p,'geoms') else p;out.append((990151+j,p,AYS['IGL'],AYS['IGL']-.5,[(p,AYS['IGL']+h)],False))
    return out
AL=_parte_ace(AL);SU['arb']=[a for a in SU['arb'] if not ACE_Z.contains(Point(a[0],a[1]))];NIC_Z=NIC_Z.union(ACE_Z)
#PARTE2
ND2=pickle.load(open(AQ+'/nic/datos2.pkl','rb'));ROS=(226,200,192);TEJ=(188,96,62)
def en_ace(fn): # cambia de marco y de atlas mientras dibuja
    def f(*a):
        global nw,ND,SECN;g=nw,ND,SECN;nw,ND,SECN=aw,ND2,'7ace'
        try:return fn(*a)
        finally:nw,ND,SECN=g
    return f
def falda(A_,B_,C_,D_,c,n=3.2): # paño de tejas: A-B alero, D-C cumbrera
    A_,B_,C_,D_=map(np.array,(A_,B_,C_,D_));m=max(1,round(np.linalg.norm(B_-A_)/n));k=max(1,round(np.linalg.norm(D_-A_)/n));f=lambda s,t:tuple((A_*(1-s)+B_*s)*(1-t)+(D_*(1-s)+C_*s)*t)
    for i in range(m):
        for j in range(k):q(f(i/m,j/k),f((i+1)/m,j/k),f((i+1)/m,(j+1)/k),f(i/m,(j+1)/k),5,c)
def anave(u0,u1,v0,v1,yb,al,cu,eje): # nave a dos aguas
    global sec
    E_=.35;P3=lambda u,v,y:(*aw(u,v)[:1],yb+y,aw(u,v)[1]);k=sec;sec=SCV0
    if eje=='v':m=(u0+u1)/2;falda(P3(u0-E_,v0,al),P3(u0-E_,v1,al),P3(m,v1,cu),P3(m,v0,cu),TEJ);falda(P3(u1+E_,v1,al),P3(u1+E_,v0,al),P3(m,v0,cu),P3(m,v1,cu),osc(TEJ,.92))
    else:m=(v0+v1)/2;falda(P3(u1,v0-E_,al),P3(u0,v0-E_,al),P3(u0,m,cu),P3(u1,m,cu),TEJ);falda(P3(u0,v1+E_,al),P3(u1,v1+E_,al),P3(u1,m,cu),P3(u0,m,cu),osc(TEJ,.92))
    sec=k
    if eje=='v':
        for a,b in(((u0,v1),(u0,v0)),((u1,v0),(u1,v1))):nlat(aw(*a),aw(*b),yb-.6,yb+al+.1,'ROS')
        ne([P3(u0,v1,al),P3(u1,v1,al),P3(m,v1,cu),P3(m,v1,cu)],[nuv('ROS',0,0),nuv('ROS',5,0),nuv('ROS',2.5,3),nuv('ROS',2.5,3)]);nlat(aw(u1,v1),aw(u0,v1),yb-.6,yb+al,'ROS')
    else:
        for a,b in(((u0,v0),(u1,v0)),((u1,v1),(u0,v1))):nlat(aw(*a),aw(*b),yb-.6,yb+al+.1,'ROS')
        for u,(a,b) in((u0,(v1,v0)),(u1,(v0,v1))):ne([P3(u,a,al),P3(u,b,al),P3(u,m,cu),P3(u,m,cu)],[nuv('ROS',0,0),nuv('ROS',5,0),nuv('ROS',2.5,3),nuv('ROS',2.5,3)]);nlat(aw(u,a),aw(u,b),yb-.6,yb+al,'ROS')
def frente_igl(yb):
    d=ND['IGL'];C=Cara(aw(57,7.1),aw(77.7,7.1));S_2=d['sil'];P_=Polygon(S_2).buffer(0)
    for t in cdt(P_).geoms:
        V=orient(t).exterior.coords[:3];W3=[C.p(x,yb+y,0) for x,y in V];U3=[nuv('IGL',x,y) for x,y in V];ne([*W3,W3[2]],[*U3,U3[2]])
        W3=[C.p(x,yb+y,-1.2) for x,y in V[::-1]];ne([*W3,W3[2]],[nuv('ROS',x%5,y%5) for x,y in (*V[::-1],V[0])])
    for (a,ya),(b,y2) in zip(S_2[1:-1],S_2[2:-1]):
        if abs(a-b)+abs(ya-y2)>.02:ne([C.p(a,yb+ya,0),C.p(b,yb+y2,0),C.p(b,yb+y2,-1.2),C.p(a,yb+ya,-1.2)],[nuv('GRI',0,1),nuv('GRI',abs(b-a)+.2,1),nuv('GRI',abs(b-a)+.2,2.2),nuv('GRI',0,2.2)])
    for x,s in((0,-1),(20.7,1)):y=S_2[1][1] if s<0 else S_2[-2][1];Q_=[C.p(x,yb-.6,-1.2),C.p(x,yb-.6,0),C.p(x,yb+y,0),C.p(x,yb+y,-1.2)];ne(Q_ if s<0 else Q_[::-1],[nuv('ROS',*k) for k in((0,0),(1.2,0),(1.2,5),(0,5))])
    ncar([C.p(0,yb-.9,0),C.p(20.7,yb-.9,0),C.p(20.7,yb,0),C.p(0,yb,0)],'GRI',2,2)
    for a_,b_,c_,d_,e_,k in d['caj']:
        if not lod or e_>=.3:ncaj(C,'IGL',a_,b_,c_,d_,yb,e_)
    # reja de la portada, adelantada
    x0,x1=d['W']*(1136-1022)/1115,d['W']*(1716-1022)/1115;nreja(C,x0,x1,yb+.05,yb+4.5,.95,NEG,.15,1.45,.028)
    if lod:nba(C,x0,x1,yb+4.4,yb+4.5,.9,NEG,.05)
def torre(yb):
    global sec
    a,b,c,e=(60.9,7.05),(66.7,7.05),(66.7,12.3),(60.9,12.3);V=[aw(*k) for k in(a,b,c,e)];y0,y1=yb+6.8,yb+13.1
    for i in range(4):nlat(V[i],V[(i+1)%4],y0 if i==0 else yb+3.5,y1,'ROS')
    x,z=aw(63.8,9.68);P4=orient(Polygon(V));k=sec
    for dy,e_,h in((0,.16,.22),(.22,.3,.16)):p4=P4.buffer(e_,join_style=2);co=list(orient(p4).exterior.coords);[nlat(s,t,y1+dy,y1+dy+h,'GRI') for s,t in zip(co,co[1:])];sec=SCV0;techo(p4,y1+dy+h,(150,140,128));sec=k
    r=2.95;y2=y1+.38;y3=yb+16.1;an=np.arctan2(AU[1],AU[0])+np.pi/8;K=[(x+r/np.cos(np.pi/8)*np.cos(an+j*np.pi/4),z+r/np.cos(np.pi/8)*np.sin(an+j*np.pi/4)) for j in range(9)]
    for s,t in zip(K,K[1:]):
        C=Cara(s,t)
        if C.n[0]*(s[0]-x)+C.n[1]*(s[1]-z)<0:C=Cara(t,s)
        npan(C,'CAM',0,2.5,0,2.9,y2,0) if 0 else ne([C.p(0,y2),C.p(C.L,y2),C.p(C.L,y3),C.p(0,y3)],[nuv('CAM',0,0),nuv('CAM',2.5,0),nuv('CAM',2.5,2.9),nuv('CAM',0,2.9)])
    N=8;rs=[(3.62,y3-.02),(3.62,y3+.18),(3.1,y3+.42),(2.75,y3+.95),(2.1,y3+1.55),(1.2,y3+2.0),(.3,y3+2.2)]
    for j in range(N):
        f0,f1=an+j*np.pi/4,an+(j+1)*np.pi/4;g=lambda rr,f,y:(x+rr*np.cos(f),y,z+rr*np.sin(f));ne([g(2.9,f1,y3),g(2.9,f0,y3),g(rs[0][0],f0,y3),g(rs[0][0],f1,y3)],[nuv('GRI',*w) for w in((0,0),(2,0),(2,1),(0,1))],(190,)*3)
        for i,((ra,ya),(rb,y_)) in enumerate(zip(rs,rs[1:])):n_='GRI' if i<2 else 'AZU';ne([g(ra,f1,ya),g(ra,f0,ya),g(rb,f0,y_),g(rb,f1,y_)],[nuv(n_,*w) for w in((0,i*.6),(ra*.76,i*.6),(rb*.76,i*.6+.6),(0,i*.6+.6))])
    sec=SCV0;rev(x,z,[(.3,y3+2.2),(.34,y3+2.45),(.12,y3+2.6),(.04,y3+2.7)],(140,130,118),8);sec=k;C=Cara(aw(64.1,9.68),aw(63.5,9.68));nba(C,.27,.33,y3+2.6,y3+3.9,0,NEG,.05);nba(C,.02,.58,y3+3.3,y3+3.36,0,NEG,.05)
def casa_ace(k):
    global sec,lod,SCV,SCV0
    pu,H=ACE[k];yb=AYS[k];V=[aw(*q_) for q_ in pu];c_=APOL[k].centroid;SCV=SCV0='0v%d_%d'%(int(c_.x//130),int(c_.y//170));T=yb+H-.35;n=len(V)
    for lod in(0,1):
        sec=SECN;C=Cara(V[1],V[0])
        if k=='WN':nmuro(C,'WN',yb,x1=45.5);O=Cara(V[2],V[1]);nmuro(O,'WO',yb,x1=min(4.3,O.L));nlat(V[3],V[2],yb-.5,yb+H);[nlat(V[a],V[(a+1)%n],yb+2,yb+H-.1,'GRI') for a in(3,4,5)];ntecho(APOL[k],yb+H-.02,(120,116,108))
        elif k=='IGL':frente_igl(yb)
        elif k=='WM':
            nmuro(Cara(V[2],V[1]),'WM',yb);D_=Cara(V[1],V[0]);nmuro(D_,'WD',yb,x1=min(19.6,D_.L));[nlat(V[a],V[(a+1)%n],yb+2,yb+H-.1,'GRI') for a in(3,4,5)];ntecho(APOL[k],yb+5.15,(120,116,108))
            g=sec;sec=SCV0;A_,B_,C_,D_2=[aw(*w) for w in((77.8,8.5),(87,8.5),(87,12.5),(77.8,12.5))];falda((B_[0],yb+5.7,B_[1]),(A_[0],yb+5.7,A_[1]),(D_2[0],yb+7.1,D_2[1]),(C_[0],yb+7.1,C_[1]),TEJ);sec=g;nlat(C_,B_,yb+4,yb+5.8,'ROS');nlat(D_2,C_,yb+4,yb+7.1,'ROS')
            X_=aw(90.5,12);cubo(X_[0],X_[1],0,1.7,1.7,yb+4.3,yb+6.4,2,(196,188,176));rev(X_[0],X_[1],[(.55,yb+6.5),(.55,yb+7.6),(.01,yb+7.75)],(44,50,58),8)
        elif k=='NAVE':
            anave(65.2,74.3,8.4,25,yb,5.7,9.9,'v');anave(65.2,74.3,33.5,47.5,yb,5.7,9.9,'v');anave(53.2,65.4,24.5,33.5,yb,5.8,10.,'u');anave(74.2,86.5,24.5,33.5,yb,5.8,10.,'u')
            Q_=orient(Polygon([aw(*w) for w in((64.9,24),(74.7,24),(74.7,34),(64.9,34))]));co=list(Q_.exterior.coords);[nlat(s,t,yb+5,yb+9.5,'BLC') for s,t in zip(co,co[1:])];ntecho(Q_,yb+9.5,(150,146,140));x,z=aw(69.8,29);g=sec;sec=SCV0;rev(x,z,[(4.8,yb+9.5),(4.6,yb+9.9),(3.6,yb+10.7),(1.7,yb+11.3),(.5,yb+11.5),(.5,yb+11.9),(.05,yb+12.1)],(156,160,164),16 if not lod else 8);sec=g
        elif k=='TORRE':torre(yb)
        elif k=='E6':
            nmuro(C,'E6F',yb,x1=C.L);a,b,c,d=[0,0,0,0];M_=Cara(V[0],V[4]);nmuro(M_,'E6M',yb,x1=M_.L,vis=[(0,M_.L,0,4.3)],xo=0);nlat(V[4],V[3],yb-.5,yb+4.2,'AZO');nlat(V[3],V[2],yb-.5,yb+4.2,'AZO');g=sec;sec=SCV0;ntecho(APOL[k],T,(160,120,104));sec=g
            a_,b_=.2,2.35;K=Cara(C.p(b_,0,.05)[::2],C.p(a_,0,.05)[::2]);ne([K.p(0,yb+.18),K.p(K.L,yb+.18),K.p(K.L,yb+2.95),K.p(0,yb+2.95)],[nuv('E6H',*w) for w in((0,0),(2.2,0),(2.2,2.8),(0,2.8))])
        elif k=='E8':nmuro(C,'E8',yb,x1=C.L);O=Cara(V[2],V[1]);nmuro(O,'E8B',yb,0,O.L);S_2=Cara(V[3],V[2]);nmuro(S_2,'E8B',yb,O.L,O.L+S_2.L);nlat(V[4],V[3],yb-.5,yb+H-.3);ntecho(APOL[k],T,(160,120,110))
        else:
            nmuro(C,k,yb,x1=C.L);[nlat(V[(j+1)%n],V[j],yb-.6,yb+H-.3,'BLC' if k=='E4' and j==1 else 'LAT') for j in range(1,n)];ntecho(APOL[k],T,(176,170,160));naire(C,k,yb)
            if k=='E3':
                a,b,c,d=ND[k]['bal'];nreja(C,a+.05,b-.05,yb+d,yb+d+.75,.92,(96,92,88),.6,.2,.03)
            if k=='E4':
                X_=aw(49.5,-12);rev(X_[0],X_[1],[(.16,T),(.16,T+1.5),(.34,T+1.5),(.34,T+1.75)],(190,186,178),6)
                if not lod:[npla(C,x,yb+6.25-.1*(i%3),.12,.3,200) for i,x in enumerate(np.arange(.8,17.4,.75))]
    lod=0
for _k in AGID:H_[AGID[_k]]=(lambda k:en_ace(lambda p,i,e:casa_ace(k)))(_k)
AARB=[(83.1,5.5,10.5,4.2,21,0),(49.6,5.5,11.,4.4,22,0),(36.1,5.5,11.5,4.4,23,0),(25.4,5.5,10.5,3.9,24,0),(13.4,5.5,10.,3.9,25,0),(11.6,-4.7,13.5,5.2,26,0),(25.9,-4.7,9.5,3.,27,0),(33.8,-4.7,10.5,4.,28,0),(56.,-4.7,10.5,4.2,29,0),(91.,-4.7,10.5,4.2,30,0),(107.4,-5.4,12.,4.4,31,0),(70.5,-25.5,6.5,2.6,32,0),(64.5,-29.5,7.,2.8,33,0)]
def calle_ace():
    global sec,lod;NAL=.17;TM_=[];BX=ACE_Z.buffer(32)
    for n_,p_,I_,_ in SU['mallas']: # la malla del suelo tiene triángulos grandes: donde queda por encima de la grilla, manda ella
        if n_ in('aceras','manzanas','manzanas2','explanada','pasto','cordones'):
            t_=p_[I_];c_=t_.mean(1);b=BX.bounds;TM_+=list(t_[(c_[:,0]>b[0])&(c_[:,0]<b[2])&(c_[:,2]>b[1])&(c_[:,2]<b[3])])
    tm=STRtree([Polygon(k[:,[0,2]]) for k in TM_])
    def sa(x,z):
        y=suelo(x,z)+NAL
        for j in tm.query(Point(x,z),predicate='dwithin',distance=.01):
            (x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=TM_[j];d=(x1-x0)*(z2-z0)-(x2-x0)*(z1-z0)
            if abs(d)>1e-4:a=((x-x0)*(z2-z0)-(x2-x0)*(z-z0))/d;b=((x1-x0)*(z-z0)-(x-x0)*(z1-z0))/d;y=max(y,y0+a*(y1-y0)+b*(y2-y0)+.05)
        return y-NAL
    lo=lambda x,z:((x-AA[0])*AU[0]+(z-AA[1])*AU[1],(x-AA[0])*AV[0]+(z-AA[1])*AV[1]);casas=unary_union(list(APOL.values())+list(NPOL.values()));fuera_nic=Polygon([tuple(map(float,NA+NU*a+NV*b)) for a,b in((5.5,-10.6),(98.6,-10.6),(98.6,10.6),(5.5,10.6))])
    ED_=unary_union([P[i_] for i_ in I]).buffer(.02);pl=Polygon([aw(*w) for w in((57.2,-9.2),(90.5,-9.2),(85.9,-10.9),(76.6,-19.1),(73,-22.4),(58,-36),(42,-33),(54.5,-15.2),(57.2,-15.2))]).buffer(0).difference(ED_)
    lib=SU['ace'].intersection(Polygon([aw(*w) for w in((-3,-9.6),(111,-9.6),(111,7.3),(-3,7.3))])).union(Polygon([aw(*w) for w in((16.4,-9.4),(90,-9.4),(90,-6),(16.4,-6))])).union(Polygon([aw(*w) for w in((11.5,7.2),(93,7.2),(93,5.5),(11.5,5.5))])).difference(casas).difference(fuera_nic).union(pl)
    for lod in(0,1):
        sec=SECN;p_=2. if lod else 1.
        for i in np.arange(-4,112,p_):
            for j in np.arange(-38,8,p_):
                if -3.6<j+p_/2<4.4:continue
                c=Polygon([aw(i,j),aw(i+p_,j),aw(i+p_,j+p_),aw(i,j+p_)]).intersection(lib)
                for g in [k for k in (c.geoms if hasattr(c,'geoms') else [c]) if k.geom_type=='Polygon' and k.area>.02]:
                    for t in cdt(g).geoms:
                        V=orient(t).exterior.coords[:3][::-1];P_=[(v[0],sa(*v)+NAL,v[1]) for v in V];W4=[nuv('VER',lo(*v)[0]-i+(i+4)%4,lo(*v)[1]-j+(j+40)%4) for v in V];ne([*P_,P_[2]],[*W4,W4[2]])
        for u,v,*_,jv in AARB:
            w=.7;V=[aw(u-w,v+w),aw(u+w,v+w),aw(u+w,v-w),aw(u-w,v-w)];ne([(x,sa(x,z)+NAL+.015,z) for x,z in V],[nuv('TIE',*k) for k in((0,0),(1.5,0),(1.5,1.5),(0,1.5))])
        # césped contra el mural, bancos, bolardos, farol y juegos
        ces=Polygon([aw(*w) for w in((85.7,-11),(84.2,-9.5),(78.2,-9.5),(70.6,-18.6),(73.2,-22.2))]).buffer(.6).buffer(-.6).difference(casas);ce='0v%d_%d'%(int(aw(75,-15)[0]//130),int(aw(75,-15)[1]//170));sec=ce
        for g in (ces.geoms if hasattr(ces,'geoms') else [ces]):
            for t in cdt(g).geoms:
                V=orient(t).exterior.coords[:3][::-1];P_=[(v[0],sa(*v)+NAL+.07,v[1]) for v in V];q(*P_,P_[2],2,(52,98,36))
        for x0,x1,y0 in((-1,0,0),):pass
        for s in range(5):t=.1+s*.2;u,v=77.4-7.2*t,-10.2-8.6*t;x,z=aw(u-.9,v);y=sa(x,z)+NAL;cubo(x,z,np.arctan2(AU[1]*-7.2+AV[1]*-8.6,AU[0]*-7.2+AV[0]*-8.6),1.7,.55,y,y+.5,2,(128,128,130))
        for u in(59.5,63.3,67.1,70.9,74.7):x,z=aw(u,-8.9);y=sa(x,z)+NAL;rev(x,z,[(.17,y),(.17,y+.42),(.1,y+.56),(.01,y+.6)],(92,92,94),8 if not lod else 5)
        for u,v,r,c in((62.3,-19.2,1.8,(176,52,44)),(57.6,-24.4,2.2,(70,74,84)),(61,-23,.9,(214,160,60))):
            x,z=aw(u,v);techo(Point(x,z).buffer(r,quad_segs=4 if not lod else 2),sa(x,z)+NAL+.04,c)
        x,z=aw(57.6,-24.4);y=suelo(x,z)+NAL
        for a,b in((-.8,-.8),(.8,-.8),(.8,.8),(-.8,.8)):cubo(x+a,z+b,0,.12,.12,y,y+2.7,2,(40,110,104))
        cubo(x,z,0,1.7,1.7,y+1.15,y+1.25,2,(222,110,40));cubo(x,z-.8,0,1.6,.06,y+1.25,y+1.9,2,(222,110,40));cubo(x-.8,z,1.57,1.6,.06,y+1.25,y+1.9,2,(222,110,40));rev(x,z,[(1.35,y+2.6),(.05,y+3.5)],(236,176,44),4)
        for s,c in((1,(196,40,44)),(-1,(44,120,90))):q((x+s*.85,y+1.25,z-.3),(x+s*.85,y+1.25,z+.3),(x+s*3.,y+.15,z+.3),(x+s*3.,y+.15,z-.3),2,c)
        for u,v in((73.5,-13.8),(63.5,-26.5)):
            x,z=aw(u,v);y=sa(x,z)+NAL;rev(x,z,[(.14,y),(.07,y+.6),(.05,y+3.3)],(36,42,42),6);rev(x,z,[(.1,y+3.3),(.2,y+3.75)],(255,236,200),6,29);rev(x,z,[(.24,y+3.75),(.03,y+4.05)],(36,42,42),6)
    lod=0
    for u,v,h,r,s,jv in AARB:platano(u,v,h,r,s,bool(jv))
    PO=[(18,5.1,-1),(44,5.1,-1),(72.5,5.1,-1),(101,5.1,-1)];U4=[nuv('BLA',.2,.2)]*4
    for lod in(0,1):
        for u,v,s in PO:
            x,z=aw(u,v);y=suelo(x,z);sec='1v%d_%d'%(int(x//130),int(z//170));rev(x,z,[(.15,y-.1),(.11,y+5),(.085,y+8.6)],(140,128,112),7 if not lod else 4);e=AV*s;q((x,y+8.1,z),(x+e[0]*2,y+8.5,z+e[1]*2),(x+e[0]*2,y+8.58,z+e[1]*2),(x,y+8.2,z),2,(90,92,92));cubo(x+e[0]*2.1,z+e[1]*2.1,np.arctan2(e[1],e[0]),.75,.3,y+8.44,y+8.58,29,(255,240,214))
            if not lod:LUZ.append((x,z))
        sec=SECN
        for A_,B_ in zip(PO,PO[1:]):
            for dy in(7.9,7.5,7.1):
                (x0,z0),(x1,z1)=aw(*A_[:2]),aw(*B_[:2]);a,b=np.array((x0,suelo(x0,z0)+dy,z0)),np.array((x1,suelo(x1,z1)+dy,z1));n=10 if not lod else 4;L_=[a+(b-a)*t-[0,2.2*t*(1-t),0] for t in np.linspace(0,1,n+1)];[ne([p0,p1,p1+[0,.03,0],p0+[0,.03,0]],U4,(26,26,28)) for p0,p1 in zip(L_,L_[1:])]
        if not lod: # hojas sueltas
            rn=np.random.default_rng(91)
            for k in range(700):
                u=rn.uniform(6,106)
                if rn.random()<.6:v=(-3.3+abs(rn.normal(0,.22))) if rn.random()<.5 else 4.3-abs(rn.normal(0,.22))
                else:t=AARB[rn.integers(11)];u,v=t[0]+rn.normal(0,1.6),t[1]+rn.normal(0,.8)
                x,z=aw(u,v);y=suelo(x,z)+(.03 if -3.55<v<4.4 else NAL+.02);a=rn.uniform(0,6.3);w=rn.uniform(.05,.1);c=osc((188,122,48) if rn.random()<.6 else (150,92,44),rn.uniform(.7,1.15));k0,s0=np.cos(a)*w,np.sin(a)*w;ne([(x+k0,y,z+s0),(x+s0*.7,y+.015,z-k0*.7),(x-k0,y,z-s0),(x-s0*.7,y+.02,z+k0*.7)],U4,c)
    lod=0
    for k,p in APOL.items():EXTRA_H.append((AYS[k]-1,AYS[k]+ACE[k][1],[(float(a),float(b)) for a,b in p.exterior.coords[:-1]]))
    for u,v,r,h in [(a[0],a[1],.42,4) for a in AARB]+[(73.5,-13.8,.2,4),(63.5,-26.5,.2,4),(57.6,-24.4,1.1,3.4)]:x,z=aw(u,v);y=suelo(x,z);EXTRA_H.append((y-1,y+h,[(float(a),float(b)) for a,b in Point(x,z).buffer(r,quad_segs=2).exterior.coords[:-1]]))
calle_ace=en_ace(calle_ace)
