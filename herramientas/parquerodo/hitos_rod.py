# Emblemáticos de Parque Rodó y la punta. Plantas y alturas medidas con los modelos y la ortofoto de la IDE; detalles interpretados.
GRA=hx('d8b0a0');BRO=hx('5c5a46');HOR=hx('d6d2c8');BLA=hx('f4f2ec');TEJ=hx('c8683f');S_=MDS();T_=MDT()
LET.update({k:v.replace(' ','') for k,v in {'L':'10000 10000 10000 10000 10000 10000 11111','B':'11110 10001 10001 11110 10001 10001 11110','F':'11111 10000 10000 11110 10000 10000 10000','Q':'01110 10001 10001 10001 10101 10010 01101','K':'10001 10010 10100 11000 10100 10010 10001','Z':'11111 00001 00010 00100 01000 10000 11111','J':'00111 00010 00010 00010 00010 10010 01100','2':'01110 10001 00001 00110 01000 10000 11111','Ó':'00110 01110 11011 10001 10001 11011 01110','1':'00100 01100 00100 00100 00100 00100 01110','7':'11111 00001 00010 00100 01000 01000 01000'}.items()})
OS_=[(f['properties'].get('name') or '',f['properties'],p) for f in capa('edificios_osm') for p in polis(f['geometry'])]
def osm(n,k=0):return [p for a,_,p in OS_ if n in a][k]
def sect(x,z,k='0'):
    global sec;sec='%sv%d_%d'%(k,int(x//130),int(z//170))
def hM(x,z,r=1.,pc=70): # techo medido
    a=np.arange(-r,r+.01,.4);X,Z_=np.meshgrid(x+a,z+a);v=S_(X,Z_);return float(np.nanpercentile(v,pc)) if np.isfinite(v).any() else suelo(x,z)+4
def muro_h(y0,y1,p):
    for g in (p.geoms if hasattr(p,'geoms') else [p]):
        if g.geom_type=='Polygon' and g.area>.2:EXTRA_H.append((float(y0),float(y1),[(float(a),float(b)) for a,b in orient(g).exterior.coords[:-1]]))
def prisma(pts,y0,y1,c,t=2,tapa=True,f=1.):
    p=orient(Polygon(pts));k=p.centroid;A=list(p.exterior.coords)[:-1];B_=[(k.x+(x-k.x)*f,k.y+(z-k.y)*f) for x,z in A];n=len(A)
    for i in range(n):a,b,d,e=A[i],A[(i+1)%n],B_[(i+1)%n],B_[i];q((b[0],y0,b[1]),(a[0],y0,a[1]),(e[0],y1,e[1]),(d[0],y1,d[1]),t,osc(c,.86+.2*abs(np.sin(i*1.9))))
    if tapa and f>.05:techo(orient(Polygon(B_)),y1,c)
def figura(x,z,y,h,c=BRO,a=0):
    rev(x,z,[(h*.16,y),(h*.13,y+h*.3),(h*.15,y+h*.55),(h*.17,y+h*.74),(h*.07,y+h*.82),(h*.075,y+h*.9),(h*.02,y+h)],c,7);k,s=np.cos(a),np.sin(a);cubo(x+k*h*.1,z+s*h*.1,a,h*.34,h*.07,y+h*.6,y+h*.68,2,c)
def viga(a,b,w,c,t=2,h=None): # barra entre dos puntos cualquiera
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d)
    if L<.02:return
    d/=L;u=np.cross(d,[0,1,0]) if abs(d[1])<.95 else np.cross(d,[1,0,0]);u/=np.linalg.norm(u);v=np.cross(u,d);u=u*w/2;v=v*(h or w)/2
    for m,n in((u,v),(v,-u),(-u,-v),(-v,u)):q(*(tuple(k) for k in(a+m-n,b+m-n,b+m+n,a+m+n)),t,osc(c,.85+.3*abs(m[1])/(w/2+1e-6) if w else 1))
def luz3(a,b,w,c,L=None): # tubo encendido: dos cintas cruzadas
    a,b=np.array(a,float),np.array(b,float);d=b-a;l=np.linalg.norm(d)
    if l<.02:return
    d/=l;u=np.cross(d,[0,1,0]) if abs(d[1])<.95 else np.cross(d,[1,0,0]);u/=np.linalg.norm(u);v=np.cross(u,d)
    for m in(u*w/2,v*w/2):
        Q=(tuple(a-m),tuple(b-m),tuple(b+m),tuple(a+m))
        if L is None:fq(*Q,None,c)
        else:L.append((Q,c))
def nave(p,y0,ya,yc,S,ct=TEJ,tt=5,al=.45): # galpón o casa a dos aguas sobre el rectángulo de la planta
    R=orient(p.minimum_rotated_rectangle);c=list(R.exterior.coords);k=0 if np.hypot(c[0][0]-c[1][0],c[0][1]-c[1][1])<np.hypot(c[1][0]-c[2][0],c[1][1]-c[2][1]) else 1
    C=Cara(c[k],c[k+1]);G_=np.hypot(c[k+1][0]-c[(k+2)%4][0],c[k+1][1]-c[(k+2)%4][1])
    if Polygon([C.p(0,0,1)[::2],C.p(C.L,0,1)[::2],C.p(C.L/2,0,2)[::2]]).intersects(R):C=Cara(c[k+1],c[k])
    for a,b in zip(c,c[1:]):fm(Cara(a,b),y0,y0,ya,S)
    dosaguas(C,-al,C.L+al,al,-G_-al,ya,yc,ct,tt);return C,G_
def cuatro(p,y0,y1,c,t=5): # techo de cuatro aguas que termina en punta o en cumbrera corta
    R=orient(p);k=R.centroid
    for a,b in zip(R.exterior.coords,R.exterior.coords[1:]):q((b[0],y0,b[1]),(a[0],y0,a[1]),(k.x,y1,k.y),(k.x,y1,k.y),t,osc(c,.8+.25*abs(np.sin(a[0]+b[1]))))
def almena(p,y,c,t=3,h=.75,w=.7): # murete con almenas siguiendo la planta
    for a,b in zip(p.exterior.coords,p.exterior.coords[1:]):
        L=np.hypot(a[0]-b[0],a[1]-b[1])
        if L<.5:continue
        C=Cara(a,b);C.caja(0,L,y,y+.4,.12,c,t,n0=-.3);n=max(1,round(L/(2*w)))
        for k in range(n):
            x=L*(k+.5)/n
            if lod==0 or n<4:C.caja(x-w/2,x+w/2,y+.4,y+.4+h,.12,c,t,n0=-.3,abajo=0)
def manto(p,paso,c,t=2,sube=0.,bajo=1,lo=-99,hi=999): # superficie lisa copiada del modelo de alturas
    x0,z0,x1,z1=p.bounds;nx,nz=max(2,int((x1-x0)/paso)),max(2,int((z1-z0)/paso));xs=np.linspace(x0,x1,nx+1);zs=np.linspace(z0,z1,nz+1);X,Z_=np.meshgrid(xs,zs);H=np.maximum(np.nanmax([S_(X+a,Z_+b) for a in(-.5,0,.5) for b in(-.5,0,.5)],0),lo).clip(None,hi)+sube;M=np.array([[p.buffer(-.1).contains(Point(a,b)) for a in xs] for b in zs]);md=np.median(H[M]) if M.any() else 0
    from shapely.ops import nearest_points
    P_={}
    def v(i,j):
        if (i,j) not in P_:
            a,b=xs[j],zs[i];h=H[i,j]
            if not M[i,j]:
                u=nearest_points(p,Point(a,b))[0];a,b=u.x,u.y;g=p.centroid;k=.6/max(.6,np.hypot(g.x-a,g.y-b));h=max(float(np.nanmax(S_(a+(g.x-a)*k,b+(g.y-b)*k))),lo)+sube;h=min(h,hi)
            P_[i,j]=(float(a),float(h),float(b))
        return P_[i,j]
    for i in range(nz):
        for j in range(nx):
            if not(M[i,j] or M[i+1,j] or M[i,j+1] or M[i+1,j+1]):continue
            a,b,d,e=v(i,j),v(i,j+1),v(i+1,j+1),v(i+1,j);sl=(a[1]+e[1]-b[1]-d[1])/(2*paso);cc=osc(c,min(1.1,max(.72,.96+.22*sl)));q(e,d,b,a,t,cc)
            if bajo:q(a,b,d,e,t,osc(cc,.62))
def gradas(p,c1,c2,dd=.85,la=7.,foco=None,tope=99.): # tribuna escalonada con las alturas medidas; foco = lado de la cancha
    R=p.minimum_rotated_rectangle;c=np.array(R.exterior.coords);d=np.hypot(*np.diff(c,axis=0).T);k=int(d[:2].argmax());u=(c[k+1]-c[k])/d[k];n=np.array([-u[1],u[0]]);o=c[k];D=(c[(k+2)%4]-c[(k+1)%4])@n
    if D<0:n=-n;D=-D
    if (np.array(foco)-o)@n>D/2:o=o+n*D;n=-n
    if lod:dd,la=dd*4,la*3
    nr,ns=int(np.ceil(D/dd)),max(1,round(d[k]/la));ls=d[k]/ns;alt=np.full((nr+2,ns),np.nan);PZ={}
    for s in range(ns):
        for r in range(nr):
            a=o+u*s*ls+n*r*dd;t=Polygon([a,a+u*ls,a+u*ls+n*dd,a+n*dd]).intersection(p);t=max(t.geoms,key=lambda g:g.area) if hasattr(t,'geoms') and len(t.geoms) else t
            if t.geom_type!='Polygon' or t.area<.5:continue
            w=np.linspace(.12,.88,7);m=a+u*ls*w[:,None]+n*dd*.5;h=S_(m[:,0],m[:,1]);h=h[np.isfinite(h)]
            if not len(h):continue
            g_=suelo(*m[3]);alt[r+1,s]=min(tope,max(g_+.25,float(np.median(h))));PZ[r,s]=(orient(t),g_)
        v=alt[1:-1,s]
        for r in range(1,nr): # sin pozos: cada fila no baja de la anterior más de un escalón
            if np.isfinite(v[r]) and np.isfinite(v[r-1]):v[r]=min(max(v[r],v[r-1]-.1),v[r-1]+(1.1 if not lod else 9))
    for (r,s),(t,g_) in PZ.items():
        y=alt[r+1,s];m=t.centroid;sect(m.x,m.y);cc=c1 if r%2 else c2;cc=osc(cc,1.08 if r%2 else .86) if not lod else osc(c1,.9);techo(t,y,cc)
        for a,b in zip(t.exterior.coords,t.exterior.coords[1:]):
            L=np.hypot(b[0]-a[0],b[1]-a[1])
            if L<.08:continue
            C=Cara(a,b);e=np.array(C.n);fr,la_=e@n,e@u
            if fr<-.7:y0=alt[r,s] if r>0 and np.isfinite(alt[r,s]) else g_-.5
            elif fr>.7:y0=alt[r+2,s] if np.isfinite(alt[r+2,s]) else g_-.5
            else:
                s2=s+(1 if la_>0 else -1);y0=alt[r+1,s2] if 0<=s2<ns and np.isfinite(alt[r+1,s2]) else g_-.5
            if y0<y-.03:C.r4(0,L,y0,y,2 if fr<-.7 else 41,osc(cc,.72) if fr<-.7 else osc(HOR,.85))
def enS(n):return [(g,cu,su,sm) for g,p_,su,sm,cu,det in AL if det and any(o_.contains(cu[0][0].representative_point()) for a,_,o_ in OS_ if n in a)]
FORZ={}
for g,p_,su,sm,cu,det in AL:
    c_=cu[0][0].representative_point()
    for a,b,o_ in OS_:
        if ('Ingeniería' in a or 'Massera' in a or b.get('building')=='university') and o_.contains(c_):FORZ[int(g)]=('aula',(214,208,194) if c_.y>-700 else (232,226,212))
        elif 'Visca' in a and o_.contains(c_):FORZ[int(g)]=('clinica',(238,228,208))
def parque():
    global lod,PALO
    for lod in(0,1):
        # Castillito: nave de tejas, torre redonda blanca, torreón de cuatro aguas, paño almenado y garita sobre el lago
        pie=hx('c9b596');yg=suelo(-14,-1106);sect(-14,-1106);S=dict(c=pie,cl=hx('dccbae'),tm=3,mod=3.1,pisos=[(1,'a',1.15,(.26,.72),{'t':3,'v':8})],corn=.18,faja=0)
        H1=orient(Polygon([(-23.4,-1106.),(-6.6,-1107.5),(-5.9,-1097.),(-22.9,-1095.2)]));ya=yg+5.2;yc=max(ya+2.6,hM(-15,-1101,1.5,92));nave(H1,yg-.8,ya,yc,S,TEJ,5);muro_h(yg-1,yc,H1)
        r_=reg(-4.6,-1098.1,2.35,12 if lod==0 else 7);yt=max(yg+9.5,hM(-4.6,-1098.1,.8,80));prisma(list(r_.exterior.coords)[:-1],yg-.8,yt-1.1,hx('eee6d6'),3,True);almena(orient(reg(-4.6,-1098.1,2.65,10 if lod==0 else 6)),yt-1.1,hx('eee6d6'));muro_h(yg-1,yt,r_)
        if lod==0:
            for k in range(3):
                for a in(.6,2.7,4.4):x,z=-4.6+2.38*np.cos(a),-1098.1+2.38*np.sin(a);C=Cara((x-np.sin(a)*.4,z+np.cos(a)*.4),(x+np.sin(a)*.4,z-np.cos(a)*.4));C=C if C.n[0]*np.cos(a)+C.n[1]*np.sin(a)>0 else Cara(C.p(C.L,0,0)[::2],C.p(0,0,0)[::2]);C.r4(.1,.7,yg+1.6+k*2.6,yg+3.+k*2.6,8,(255,)*3,.12)
        T2=orient(Polygon([(-16.7,-1124.6),(-9.5,-1126.7),(-7.8,-1121.),(-15.1,-1120.3)]));yt=max(yg+8.,hM(-12.3,-1123.2,1.,90));bloque(T2,yg-.8,yt-2.2,dict(S,mod=2.6,pisos=[(1,'a',1.,(.3,.66),{'t':3,'v':8}),(1,'a',1.3,(.2,.72),{'t':3,'v':8})]));cuatro(T2.buffer(.45,join_style=2),yt-2.2,yt+.3,TEJ);muro_h(yg-1,yt,T2)
        M1=orient(Polygon([(-27.4,-1116.5),(-15.1,-1120.5),(-14.,-1116.),(-24.8,-1112.6)]));bloque(M1,yg-.8,yg+4.6,S);almena(M1,yg+4.6,pie);muro_h(yg-1,yg+5,M1)
        M2=orient(Polygon([(-9.2,-1114.),(-7.6,-1114.3),(-5.9,-1107.2),(-7.5,-1106.8)]));bloque(M2,yg-.8,yg+4.2,S);almena(M2,yg+4.2,pie);muro_h(yg-1,yg+5,M2)
        x,z=-33.6,-1108.6;yl=suelo(x,z);yb=max(yl+5.4,hM(x,z,.6,80));g_=reg(x,z,2.15,10 if lod==0 else 6);prisma(list(g_.exterior.coords)[:-1],yl-1.5,yb-1.6,pie,3,True);almena(orient(reg(x,z,2.4,8 if lod==0 else 6)),yb-1.7,pie);rev(x,z,[(1.2,yb-1.5),(1.2,yb-.4),(.9,yb+.4),(.05,yb+.9)],TEJ,10 if lod==0 else 6);muro_h(yl-2,yb,g_)
        viga((-31.6,yg+1.9,-1109.),(-27.8,yg+1.9,-1109.6),1.5,pie,3,.5)
        # Pabellón de la Música
        p=osm('Pabellón de la');c=p.centroid;yg=suelo(c.x,c.y);sect(c.x,c.y);prisma(list(p.exterior.coords)[:-1],yg-.3,yg+1.,hx('d8cdb8'),3)
        for a,b in list(p.exterior.coords)[::2 if lod else 1][:-1]:rev(a+(c.x-a)*.08,b+(c.y-b)*.08,[(.16,yg+1),(.13,yg+4.6)],BLA,6)
        cuatro(p.buffer(.5,join_style=2),yg+4.6,yg+6.9,hx('8c6a50'),46);muro_h(yg-1,yg+6,p)
        # Casino y museo
        for R_ in([(-270.5,-1086.),(-246.8,-1112.2),(-238.,-1104.4),(-261.5,-1078.4)],[(-252.,-1076.3),(-231.,-1099.),(-223.,-1091.),(-243.2,-1066.6)],[(-270.3,-1068.8),(-263.,-1077.),(-241.5,-1063.),(-250.5,-1051.5)]):
            p=orient(Polygon(R_).buffer(0));c=p.centroid;sect(c.x,c.y);yg=min(suelo(*k) for k in R_);yc=hM(c.x,c.y,1.5,95);ya=max(yg+4.2,yc-3.);nave(p,yg-.5,ya,max(yc,ya+2),dict(c=hx('efe2c8'),cl=hx('fbf3e2'),mod=3.3,pisos=[(1,'a',1.5,(.14,.78),{'v':14})],corn=.25),TEJ,5);muro_h(yg-1,yc,p)
    lod=0
    hotel();museo();monumentos()
def hotel(): # Parque Hotel, hoy Edificio Mercosur: cuerpos medidos con fachada francesa, torrecitas de tejas rojas y blancas y cúpula de la sala de baile
    global lod
    c=hx('f0e8d4');cl=hx('fcf7ea');PI_=lambda h:[(5.2,'a',2.1,(.1,.86),{'v':14})]+[(4.1,'r',1.5,(.14,.78),{'v':20,'bal':1 if h>9 else 0}) for _ in range(max(0,round((h-5.2)/4.1)))]+[(.5,None,0,(0,1))]
    L=[k for n in('Edificio MERCOSUR','Parlamento del') for k in enS(n)];print('hotel, cuerpos',sum(len(k[1]) for k in L),[round(max(a[1] for a in k[1])-k[2],1) for k in L][:8])
    for g,cu,su,sm in L:
        ya0=sm-.5
        for j,(p,y1) in enumerate(cu):
            if p.area<10:continue
            b0=ya0 if j==0 else max([a[1] for a in cu[:j] if a[0].buffer(.3).contains(p.representative_point()) and a[1]<y1-.4],default=su)
            if y1-b0<.8:continue
            m=p.centroid;sect(m.x,m.y);h=y1-su
            for lod in(0,1):
                S=dict(c=c,cl=cl,mod=3.9,pisos=PI_(h) if j==0 else [(4.,'r',1.5,(.16,.78),{'v':20})]*max(1,round((y1-b0)/4.2)),corn=.5 if j==0 and h>7 else .3,rem='bal' if p.area>120 else '.6',tb=7);bloque(p.simplify(.4),b0,y1,S,rc=(168,170,172))
            muro_h(b0,y1,p)
    rj=hx('c4664a');ro=hx('e8d8c8')
    for lod in(0,1):
        for x,z in((-476.8,-942.2),(-479.8,-922.8),(-420.9,-933.6),(-423.2,-914.8),(-461.2,-902.2),(-445.7,-899.8)):
            y=hM(x,z,.5,80);sect(x,z);a=.14;k,s=np.cos(a),np.sin(a);R_=orient(Polygon([(x+k*i*3-s*j*3,z+s*i*3+k*j*3) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]));yb=y-3.4;bloque(R_,yb-3.6,yb,dict(c=c,cl=cl,mod=3,pisos=[(1,'a',1.3,(.14,.86),{'v':14})],corn=.35));n=6 if lod==0 else 2
            for A_,B_ in zip(R_.buffer(.35,join_style=2).exterior.coords,R_.buffer(.35,join_style=2).exterior.coords[1:]):
                for f in range(n):
                    f0,f1=f/n,(f+1)/n;w=lambda P_,t:(P_[0]+(x-P_[0])*t,yb+(y+1.-yb)*t**.8,P_[1]+(z-P_[1])*t);q(w(B_,f0),w(A_,f0),w(A_,f1*.96),w(B_,f1*.96),59,osc(rj if f%2==0 else ro,1.))
            rev(x,z,[(.16,y+.8),(.05,y+2.2)],cl,5)
        for x,z,a_,b_ in((-470,-930.5,9,6.4),(-449.5,-927.8,11,7),(-430.,-924.5,8.6,6.4)):y=hM(x,z,2,60);sect(x,z);cubo(x,z,.14,a_,b_,y-1.8,y-.6,2,cl);R_=_rot(_box(x-a_/2,z-b_/2,x+a_/2,z+b_/2),np.degrees(.14));cuatro(orient(R_),y-.6,y+1.6,(196,222,230),58)
        x,z=-405.3,-949.2;y=hM(x,z,2.,85);sect(x,z);N=20 if lod==0 else 10
        for (r0,h0),(r1,h1) in zip(((1.,-3.4),(1.,-1.9),(.86,-.9),(.55,-.2)),((1.,-1.9),(.86,-.9),(.55,-.2),(.04,.4))):
            for k in range(N):
                f=lambda t,r:(x+7.4*r*np.cos(t),z+9.6*r*np.sin(t));t0,t1=2*np.pi*k/N,2*np.pi*(k+1)/N;a,b,d,e=f(t1,r0),f(t0,r0),f(t0,r1),f(t1,r1);q((a[0],y+h0,a[1]),(b[0],y+h0,b[1]),(d[0],y+h1,d[1]),(e[0],y+h1,e[1]),2 if h0<-3 else 58,cl if h0<-3 else (206,226,232))
    lod=0
def museo():
    global lod
    L=enS('Museo Nacional') or [(g,cu,su,sm) for g,p_,su,sm,cu,det in AL if det and osm_m('Museo Nac').contains(cu[0][0].representative_point())]
    B_=orient(Polygon([(130.,-954.5),(141.5,-956.5),(144.5,-964.5),(183.,-967.),(185.8,-928.5),(172.,-923.),(132.,-926.5)]));yg=min(suelo(*k) for k in B_.exterior.coords);y1=hM(178,-945,3,50);gr=hx('e9e7e0');w=hx('f6f5f0')
    for lod in(0,1):
        sect(158,-945);bloque(B_,yg-.6,y1,dict(c=gr,cl=w,mod=7.4,faja=0,pisos=[(1,'r',5.6,(.06,.34),{'v':18,'marco':0}),(1,None,0,(0,1))],corn=.3,rem='.5'),rc=(208,210,210))
        C2=orient(Polygon([(145.5,-962.),(167.5,-963.5),(169.5,-924.),(146.5,-922.5)]));yt=max(y1+2.2,hM(157,-952,2,80)-1.2);bloque(C2,y1-.5,yt,liso(w,5),rc=(214,214,210))
        for k in range(5):
            x0,z0=148.5,-958.+k*6.2;C=Cara((x0,z0+4.6),(x0+14.,z0+4.3));C=C if C.n[1]>0 else Cara((x0+14,z0+4.3),(x0,z0+4.6));q(C.p(0,yt,.2),C.p(C.L,yt,.2),C.p(C.L,yt+1.9,.2),C.p(0,yt+1.9,.2),58,(190,216,226));q(C.p(0,yt+1.9,.2),C.p(C.L,yt+1.9,.2),C.p(C.L,yt+.2,-4.),C.p(0,yt+.2,-4.),46,hx('a7a08c'))
        F=Cara((132.,-926.5),(172.,-923.));F=F if F.n[1]>0 else Cara((172.,-923.),(132.,-926.5))
        if lod==0:t='MUSEO NACIONAL DE ARTES VISUALES';texto(F,F.L/2-len(t)*6*.16/2,y1-1.7,t,.16,(70,72,76),.34)
        F.caja(F.L*.62,F.L*.62+9,yg+3.2,yg+3.5,3.6,w,41)
    lod=0;muro_h(yg-1,yt,B_)
osm_m=lambda n:next((p for a,_,p in OS_ if n in a),Polygon())
def monumentos():
    global lod
    for lod in(0,1):
        # José Enrique Rodó: bloque de granito con alas en ángulo y grupo de bronce
        x,z=-117,-886;y=suelo(x,z);sect(x,z);pie=hx('cdb9a6')
        for a,l in((.6,8.5),(-.95,8.5)):cubo(x+np.cos(a)*l*.25,z+np.sin(a)*l*.25,a,l,1.7,y-.3,y+3.6,1,pie)
        cubo(x-.6,z,.15,3.6,3.2,y-.3,y+7.8,1,pie);figura(x-.6,z,y+7.8,2.6,BRO,.15)
        for k,(u,v) in enumerate(((3.4,2.),(2.,-2.9),(4.6,2.7))):figura(x+u,z+v,y+3.6,2.1,BRO,k)
        # Fuente de los Atletas
        x,z=-206,-1155.5;y=suelo(x,z);sect(x,z);rev(x,z,[(4.3,y-.2),(4.3,y+.7),(3.8,y+.7)],hx('d8d2c6'),14 if lod==0 else 8,1);rev(x,z,[(1.1,y),(.7,y+1.6),(1.,y+1.9)],hx('d8d2c6'),8,1)
        for k in range(3):a=k*2.094;figura(x+.45*np.cos(a),z+.45*np.sin(a),y+1.9,2.3,BRO,a+1)
        # Confucio, Yemanjá, Florencio Sánchez, Artigas, Leonardo
        for X,Z_,b,h in((-299,-827,1.5,2.3),(-629,-930,2.2,2.6),(272,-949,2.2,2.4),(22,-415,1.5,1.6),(-264,-822,1.3,.9)):y=suelo(X,Z_);sect(X,Z_);cubo(X,Z_,.3,1.5,1.5,y-.2,y+b,1,hx('cfc8ba'));figura(X,Z_,y+b,h,hx('dfe6ea') if X==-629 else BRO)
        # Memorial al Holocausto: muro bajo de granito rosado sobre la rambla
        for k in range(5):
            X,Z_=-388+k*11.5,293+k*6.2;y=suelo(X,Z_);sect(X,Z_);cubo(X,Z_,.49,10.2,.7,y-.3,y+2.4-(k==2)*.9,1,GRA)
    lod=0
    for X,Z_,r,h in((-116,-886,4.6,8),(-206,-1155.5,4.3,3),(-299,-827,.9,4),(-629,-930,.9,5),(272,-949,.9,5),(22,-415,.9,3),(-264,-822,.8,2)):y=suelo(X,Z_);muro_h(y-1,y+h,Point(X,Z_).buffer(r,quad_segs=3))
    for k in range(5):X,Z_=-388+k*11.5,293+k*6.2;y=suelo(X,Z_);muro_h(y-1,y+2.4,_rot(_box(X-5.1,Z_-.5,X+5.1,Z_+.5),np.degrees(.49)))
def faro_(): # Faro de Punta Carretas, 1876: torre cilíndrica blanca con balcón y linterna roja, y la casa de los fareros
    global lod
    R=Polygon([(504.5,1427.5),(502.8,1434.2),(520.9,1438.9),(523.8,1427.8),(518.9,1426.5),(517.8,1430.9)]);x,z=FAR;yg=suelo(x,z);yt=max(yg+17,hM(x,z,1.,97));print('faro alto medido',round(yt-yg,1))
    for lod in(0,1):
        N=20 if lod==0 else 10;sect(x,z);hf=yt-yg-4.6;rev(x,z,[(3.5,yg-.6),(3.45,yg+1.2),(3.1,yg+1.3),(2.62,yg+hf-.9),(2.95,yg+hf-.5),(3.45,yg+hf),(3.45,yg+hf+.25)],hx('f7f5ef'),N);techo(reg(x,z,3.45,N),yg+hf+.25,hx('d8d6d0'))
        rev(x,z,[(3.38,yg+hf+.25),(3.38,yg+hf+1.2)],(235,)*3,N if lod==0 else 8,48) if lod==0 else None
        rev(x,z,[(1.7,yg+hf+.25),(1.7,yg+hf+1.1)],hx('b8342c'),12,2);rev(x,z,[(1.62,yg+hf+1.1),(1.62,yg+hf+3.1)],(206,230,236),10,58);rev(x,z,[(1.95,yg+hf+3.1),(1.5,yg+hf+3.9),(.5,yg+hf+4.5),(.3,yg+hf+4.7),(.3,yg+hf+5.1),(.05,yg+hf+6.6)],hx('b8342c'),12 if lod==0 else 8)
        for k in range(6): # gajos blancos de la cúpula
            a0,a1=np.pi*k/3,np.pi*k/3+np.pi/6;f=lambda t,r_,h:(x+r_*np.cos(t),yg+hf+h,z+r_*np.sin(t));q(f(a1,2.,3.12),f(a0,2.,3.12),f(a0,1.55,3.94),f(a1,1.55,3.94),2,(246,244,238));q(f(a1,1.55,3.94),f(a0,1.55,3.94),f(a0,.54,4.54),f(a1,.54,4.54),2,(246,244,238))
        if lod==0:
            for k in range(5):
                a=.5+k*1.1;r=3.1-.48*(2.2+k*(hf-4)/5)/hf;y=yg+2.4+k*(hf-4.4)/5;X,Z_=x+r*np.cos(a),z+r*np.sin(a);C=Cara((X-np.sin(a)*.45,Z_+np.cos(a)*.45),(X+np.sin(a)*.45,Z_-np.cos(a)*.45));C=C if C.n[0]*np.cos(a)+C.n[1]*np.sin(a)>0 else Cara((X+np.sin(a)*.45,Z_-np.cos(a)*.45),(X-np.sin(a)*.45,Z_+np.cos(a)*.45));C.r4(.15,.75,y,y+1.3,20,(255,)*3,.1)
    lod=0;muro_h(yg-1,yt,Point(x,z).buffer(3.4,quad_segs=4))
    if R.area:
        p=orient(R.difference(Point(x,z).buffer(2.4)).buffer(-.05).buffer(.05));p=p if p.geom_type=='Polygon' else max(p.geoms,key=lambda k:k.area);c=p.representative_point();yc=min(yg+4.6,max(yg+3.6,hM(c.x,c.y,1,50)));p=orient(Polygon(p.exterior))
        for lod in(0,1):bloque(p,min(suelo(*k) for k in p.exterior.coords)-.5,yc,dict(c=hx('f4f1ea'),cl=hx('ffffff'),mod=3.1,pisos=[(1,'r',1.,(.26,.74),{'v':20})],corn=.22,rem='.6'),rc=(186,178,168))
        lod=0;muro_h(yg-1,yc,p)
    for k in range(10): # haz de luz del faro, girando
        pass
    V=giro((x,yt-2.3,z),'f',.42)
    for s in(0,np.pi):
        for e in(-1,1):V.append((((1.2*np.cos(s),0.,1.2*np.sin(s)),(62*np.cos(s+.035*e),-.4,62*np.sin(s+.035*e)),(62*np.cos(s+.035*e),1.6,62*np.sin(s+.035*e)),(1.2*np.cos(s),.5,1.2*np.sin(s))),(96,84,52)))
VIV=[]
def giro(piv,tipo,vel,rum=0.):
    """pieza en movimiento: tipo y = gira sobre el eje vertical, n = rueda de canto, p = péndulo. Se dibuja alrededor de (0,0,0)"""
    VIV.append(dict(piv=[float(k) for k in piv],tipo=tipo,vel=float(vel),rum=float(rum),neon=[]));return VIV[-1]['neon']
def en_giro():
    global sec,lod;sec='V%d'%(len(VIV)-1);lod=0
def teatro(): # Teatro de Verano Ramón Collazo: gradas de colores en la cantera y cáscara blanca del escenario
    global lod
    p=osm_m('Teatro de Verano');A=np.array([(-371.1,-272.5),(-369.5,-263.6),(-365.8,-255.2),(-361.,-246.9),(-350.5,-236.5),(-341.2,-230.8)]);M_=np.c_[2*A,np.ones(len(A))];cx,cz,k_=np.linalg.lstsq(M_,(A**2).sum(1),rcond=None)[0];R0=np.sqrt(k_+cx*cx+cz*cz);print('teatro centro',round(cx),round(cz),'radio',round(R0))
    SH=orient(Polygon([(-332.,-285.5),(-318.8,-291.5),(-306.2,-275.6),(-318.2,-265.6),(-325.5,-269.),(-330.5,-275.)]));AZ,RO,VE,AM=(62,104,176),(176,58,52),(58,128,78),(226,168,48)
    for lod in(0,1):
        dr,da=(.95,3.2) if lod==0 else (3.6,9.);ra=np.arange(8,R0+1,dr);an=np.radians(np.arange(0,360,da));B=p.buffer(-.3).difference(SH.buffer(.6))
        H=np.full((len(ra),len(an)),np.nan)
        for i,r in enumerate(ra):
            for j,a in enumerate(an):
                X=cx+(r+dr/2)*np.cos(a+np.radians(da)/2);Z_=cz+(r+dr/2)*np.sin(a+np.radians(da)/2)
                if B.contains(Point(X,Z_)):H[i,j]=max(float(np.nanmedian(S_(X+np.array([-.4,0,.4]),Z_+np.array([0,.3,-.3])))),suelo(X,Z_)+.15)
        for i in range(len(ra)): # lo que sobresale de su fila es una torre de luz o una baranda
            v=H[i][np.isfinite(H[i])]
            if len(v):H[i]=np.minimum(H[i],np.median(v)+1.6)
        for i in range(len(ra)):
            for j in range(len(an)):
                y=H[i,j]
                if not np.isfinite(y):continue
                r0,r1,a0,a1=ra[i],ra[i]+dr,an[j],an[j]+np.radians(da);f=lambda r,a:(cx+r*np.cos(a),cz+r*np.sin(a));a_,b_,d_,e_=f(r0,a0),f(r0,a1),f(r1,a1),f(r1,a0);m=((a_[0]+d_[0])/2,(a_[1]+d_[1])/2);sect(*m)
                cc=AZ if m[1]<-274 else VE if m[0]>-337-(m[1]+255)*.55 else RO
                if abs(m[1]+273)<.9 or abs((r0-R0*.66))<1.:cc=AM
                cc=osc(cc,1.1 if i%2 else .8);q((e_[0],y,e_[1]),(d_[0],y,d_[1]),(b_[0],y,b_[1]),(a_[0],y,a_[1]),2,cc)
                for (di,dj),(u,v) in zip(((-1,0),(1,0),(0,-1),(0,1)),((a_,b_),(d_,e_),(e_,a_),(b_,d_))):
                    k,l=i+di,(j+dj)%len(an);yb=H[k,l] if 0<=k<len(ra) and np.isfinite(H[k,l]) else min(suelo(*u),suelo(*v))-.4
                    if yb<y-.05:q((v[0],yb,v[1]),(u[0],yb,u[1]),(u[0],y,u[1]),(v[0],y,v[1]),2,osc(cc,.7) if di==-1 else osc(HOR,.8));q((u[0],yb,u[1]),(v[0],yb,v[1]),(v[0],y,v[1]),(u[0],y,u[1]),2,osc(HOR,.7))
        sect(-320,-278);ye=suelo(-314,-276);manto(SH.buffer(-.9),1.6 if lod==0 else 4.,hx('fbfbf8'),2,0,1,ye+5.5,ye+11.5);pi=orient(SH.buffer(-1.2));prisma(list(pi.simplify(.3).exterior.coords)[:-1],ye-.6,ye+1.3,hx('3a3e46'))
        D=Cara((-318.8,-290.6),(-307.2,-276.));D=D if D.n[0]>0 else Cara((-307.2,-276.),(-318.8,-290.6));D.r4(0,D.L,ye-.3,ye+6.,46,hx('e6e6e2'));D2=Cara((-307.2,-276.),(-318.8,-290.6));D2=D2 if D2.n[0]<0 else D;D2.r4(0,D2.L,ye+1.3,ye+6.2,2,(96,40,120),.1)
    lod=0;muro_h(ye-2,ye+9,SH);muro_h(suelo(-360,-250)-3,hM(-362,-254,1,50)+1,p.difference(SH.buffer(.5)).buffer(-.2))
    for a in np.linspace(.3,2.6,7):pass
    for a,b in zip(SH.exterior.coords,SH.exterior.coords[1:]):
        ha,hb=[max(ye+5.5,float(np.nanmax(S_(k[0]+(-319-k[0])*.05+np.array([-.4,0,.4]),k[1]+(-278-k[1])*.05)))) for k in(a,b)];ha,hb=min(ha,ye+11.5),min(hb,ye+11.5)
        luz3((a[0],ha+.15,a[1]),(b[0],hb+.15,b[1]),.26,(255,206,120))
def franzini():
    global lod
    PC=(-40,-658);vi,bl=(132,112,176),(198,192,206)
    for f in capa('tribunas'):
        for p in polis(f['geometry']):
            p=p.buffer(-.1);p=p if p.geom_type=='Polygon' else max(p.geoms,key=lambda k:k.area)
            for lod in(0,1):gradas(p,vi,bl,foco=PC,tope=suelo(*p.centroid.coords[0])+13)
            lod=0;c=p.centroid;muro_h(suelo(c.x,c.y)-3,hM(c.x,c.y,3,60),orient(p.simplify(.4)))
    for lod in(0,1):
        for x,z in((-96,-616),(-92,-703),(12,-704),(-10,-597.5)): # torres de luz
            y=suelo(x,z);sect(x,z);rev(x,z,[(.45,y-.5),(.22,y+24)],hx('b9bfc4'),6);a=np.arctan2(PC[1]-z,PC[0]-x);cubo(x,z,a+np.pi/2,4.6,.5,y+22.6,y+25.6,2,hx('59636c'))
    lod=0
    for x,z in((-96,-616),(-92,-703),(12,-704),(-10,-597.5)):
        y=suelo(x,z);a=np.arctan2(PC[1]-z,PC[0]-x);k,s=np.cos(a),np.sin(a)
        for i in range(4):
            for j in range(2):o=-1.7+i*1.13;X,Z_=x+k*.3-s*o,z+s*.3+k*o;yy=y+23+j*1.3;fq((X+s*.4,yy,Z_-k*.4),(X-s*.4,yy,Z_+k*.4),(X-s*.4,yy+.85,Z_+k*.4),(X+s*.4,yy+.85,Z_-k*.4),None,(255,244,214))
        muro_h(y-1,y+25,Point(x,z).buffer(.5,quad_segs=2))
PTE_=None
def puente_(): # puente de Avenida Sarmiento sobre Bulevar Artigas
    global lod,PTE_
    a,b=np.array([296.,-838.2]),np.array([366.,-843.1]);L=np.hypot(*(b-a));u=(b-a)/L;n=np.array([-u[1],u[0]]);h0,h1=suelo(*(a-u*4)),suelo(*(b+u*4));w=8.7;hh=lambda s:h0+(h1-h0)*s/L+.12;HO=hx('d9d3c6')
    for lod in(0,1):
        m=12 if lod==0 else 4
        for k in range(m):
            s0,s1=L*k/m,L*(k+1)/m;P_=lambda s,o,d=0:(lambda p:(p[0],hh(s)+d,p[1]))(a+u*s+n*o);sect(*(a+u*s0))
            q(P_(s0,w),P_(s1,w),P_(s1,-w),P_(s0,-w),42 if 0 else 41,(118,116,114));q(P_(s0,-w,-.75),P_(s1,-w,-.75),P_(s1,w,-.75),P_(s0,w,-.75),41,osc(HO,.6))
            for o in(-1,1):
                A_,B_=a+u*s0+n*w*o,a+u*s1+n*w*o;C=Cara(B_,A_) if 0 else Cara(A_,B_);C=C if (C.n[0]*n[0]+C.n[1]*n[1])*o>0 else Cara(B_,A_);y=hh((s0+s1)/2);C.r4(0,C.L,y-.8,y+.25,41,HO,.06);C.r4(0,C.L,y+.25,y+1.05,7,(250,244,232),.0);C.caja(0,C.L,y+1.02,y+1.16,.14,HO,2,n0=-.14,lados=0)
                for d in(5.,6.9):pass
        for s in(9.,L/2,L-9):
            for o in(-5.4,0,5.4):x,z=a+u*s+n*o;sect(x,z);y=suelo(x,z);cubo(x,z,np.arctan2(u[1],u[0]),.9,2.6,y-1,hh(s)-.7,41,HO)
    lod=0
    for s in(9.,L/2,L-9):
        for o in(-5.4,0,5.4):x,z=a+u*s+n*o;muro_h(suelo(x,z)-1,hh(s)-1.,Point(x,z).buffer(1.3,quad_segs=2))
    pts=[a-u*7,a,b,b+u*7];PTE_=dict(p=[[round(float(p[0]),2),round(float(p[1]),2),round(float(hh(np.clip(s,0,L)) if 0<=s<=L else suelo(*p)),2)] for p,s in zip(pts,(-7,0,L,L+7))],w=w-.3)
def skate(): # pista de skate de la punta: rampas, cajones y barandas de hormigón
    global lod
    HO=hx('cfcac0')
    def rampa(x,z,a,l,w,h,curva=1):
        y=suelo(x,z);sect(x,z);k,s=np.cos(a),np.sin(a);P_=lambda u,v,e:(x+k*u-s*v,y+e,z+s*u+k*v);n=6 if curva and lod==0 else 2 if curva else 1;pe=lambda t:h*(1-np.cos(t*np.pi/2)) if curva else h*t
        for i in range(n):t0,t1=i/n,(i+1)/n;q(P_(l*t0,w/2,pe(t0)),P_(l*t1,w/2,pe(t1)),P_(l*t1,-w/2,pe(t1)),P_(l*t0,-w/2,pe(t0)),41,osc(HO,1.-.25*t0));[q(P_(l*t0,v,-.3),P_(l*t1,v,-.3),P_(l*t1,v,pe(t1)),P_(l*t0,v,pe(t0)),41,osc(HO,.8)) for v in(-w/2,w/2)]
        q(P_(l,w/2,h),P_(l+1.6,w/2,h),P_(l+1.6,-w/2,h),P_(l,-w/2,h),41,HO);q(P_(l+1.6,-w/2,-.3),P_(l+1.6,w/2,-.3),P_(l+1.6,w/2,h),P_(l+1.6,-w/2,h),41,osc(HO,.75))
        for v in(-w/2,w/2):q(P_(l,v,-.3),P_(l+1.6,v,-.3),P_(l+1.6,v,h),P_(l,v,h),41,osc(HO,.8))
        if lod==0:muro_h(y-1,y+h,Polygon([P_(u,v,0)[::2] for u,v in((l*.45,-w/2),(l+1.6,-w/2),(l+1.6,w/2),(l*.45,w/2))]))
    for lod in(0,1):
        rampa(606,880,-.95,3.,14,2.4);rampa(560,955,1.45,3.,18,2.2);rampa(623,930,.05,3.,12,2.6);rampa(556,918,3.05,3.,12,2.2);rampa(590,905,.6,3.4,5,1.,0);rampa(584,901,3.74,3.4,5,1.,0);rampa(600,948,1.2,2.8,7,1.6)
        for x,z,a,l,w_,h in((578,930,.4,7,1.2,.5),(596,925,1.3,6,1.6,.6),(575,945,-.3,8,1.,.45)):y=suelo(x,z);sect(x,z);cubo(x,z,a,l,w_,y-.3,y+h,41,HO)
        for x,z,a,l in((588,940,.9,5),(608,912,2.,5)):y=suelo(x,z);sect(x,z);k,s=np.cos(a)*l/2,np.sin(a)*l/2;viga((x-k,y+.55,z-s),(x+k,y+.55,z+s),.09,hx('e8b23a'));[viga((x+k*e,y,z+s*e),(x+k*e,y+.55,z+s*e),.09,hx('e8b23a')) for e in(-.9,.9)]
    lod=0
    for x,z,a,l,w_,h in((578,930,.4,7,1.2,.5),(596,925,1.3,6,1.6,.6),(575,945,-.3,8,1.,.45)):y=suelo(x,z);muro_h(y-1,y+h+.6,_rot(_box(x-l/2,z-w_/2,x+l/2,z+w_/2),np.degrees(a)))
def golf_():
    global lod
    for k,p in enumerate(p for f in capa('greens') for p in polis(f['geometry']) if p.area>90):
        x,z=p.centroid.coords[0];y=suelo(x,z)+.1;sect(x,z)
        for lod in(0,1):
            rev(x,z,[(.05,y),(.04,y+2.5)],(240,240,236),4);C=Cara((x,z),(x+.85,z+.2));C.r4(0,C.L,y+1.9,y+2.45,2,(214,60,48) if k%2 else (238,196,60));C=Cara((x+.85,z+.2),(x,z));C.r4(0,C.L,y+1.9,y+2.45,2,(214,60,48) if k%2 else (238,196,60))
    lod=0
def costa(): # rocas sueltas en la orilla, murete de la rambla y bordes de los lagos
    global lod
    rg=np.random.default_rng(77);nr=0;RO_=SU['roca'].union(SU['grava'])
    for p in (RO_.geoms if hasattr(RO_,'geoms') else [RO_]):
        if p.geom_type!='Polygon' or p.area<30:continue
        x0,z0,x1,z1=p.bounds
        for _ in range(int(p.area/34)):
            x,z=rg.uniform(x0,x1),rg.uniform(z0,z1);pt=Point(x,z)
            if not p.contains(pt) or not FON.buffer(20).contains(pt) or circ.distance(pt)<11 and alto_pista(pt)<suelo(x,z)+9:continue
            r=rg.uniform(.5,1.9)*(1. if SU['roca'].contains(pt) else .6);y=max(suelo(x,z),-21.1);sect(x,z,'1');c=osc(hx('a8988a') if rg.random()<.5 else hx('8f8076'),rg.uniform(.75,1.1));n=5;a0=rg.uniform(0,6)
            A=[(x+r*rg.uniform(.75,1.15)*np.cos(a0+2*np.pi*k/n),z+r*rg.uniform(.75,1.15)*np.sin(a0+2*np.pi*k/n)) for k in range(n)];h=r*rg.uniform(.45,.85)
            for lod in((0,1) if r>1. else (0,)):prisma(A,y-.5,y+h,c,3,True,.62)
            nr+=1
    lod=0;print('rocas',nr)
    # murete: donde la vereda o el paseo terminan contra la roca, la arena o el agua
    dur=make_valid_(SU['ace'].union(SU['cal']).union(SU['pas'])).buffer(.4).buffer(-.4);bl=unary_union([SU['roca'],SU['grava'],SU['playa']]);afu=unary_union([bl,PER.buffer(60).difference(SU['tierra'])]).buffer(.5)
    nm=0;l=dur.boundary.intersection(afu);l=linemerge(l) if l.geom_type!='LineString' else l;rb=unary_union([v for n_,v in VIAS if 'RAMBLA' in n_ or 'VINOCUR' in n_]).buffer(75)
    for g in (l.geoms if hasattr(l,'geoms') else [l]):
        if g.geom_type!='LineString' or g.length<14:continue
        g=g.simplify(.5);n=int(g.length//6)
        for k in range(n):
            a,b=g.interpolate(k*6.).coords[0],g.interpolate(k*6.+(6. if k%14!=7 else 2.)).coords[0];m=Point((a[0]+b[0])/2,(a[1]+b[1])/2)
            if PIER.distance(m)<6.5 or not rb.contains(m) or not PER.buffer(4).contains(m) or SU['cal'].distance(m)<.8:continue
            sect(m.x,m.y,'1');an=np.arctan2(b[1]-a[1],b[0]-a[0]);y=max(suelo(*a),suelo(*b))
            for lod in(0,1):cubo(m.x,m.y,an,np.hypot(b[0]-a[0],b[1]-a[1]),.45,y-1.4,y+.75,1,hx('d2aa9a'))
            nm+=1;CERCOS.append((y-1.5,y+.75,[(float(u_),float(v_)) for u_,v_ in LineString([a,b]).buffer(.3,cap_style='flat').exterior.coords[:-1]]))
    lod=0;print('murete',nm)
    for p,n_ in SU['AG']: # brocal de fuentes y piletas; borde de piedra en los lagos
        if not PER.contains(p.representative_point()):continue
        g=p.exterior;st=2.2 if p.area<300 else 3.2;h=.45 if p.area<300 else .22
        for s in np.arange(0,g.length,st):
            a,b=g.interpolate(s).coords[0],g.interpolate(min(g.length,s+st)).coords[0];sect(*a,'1');C=Cara(a,b);an=np.arctan2(b[1]-a[1],b[0]-a[0]);L=np.hypot(b[0]-a[0],b[1]-a[1])
            if L>.2:
                for lod in(0,1):cubo((a[0]+b[0])/2,(a[1]+b[1])/2,an,L+.1,.5,n_-.8,n_+.12+h,3,hx('c6bba6'))
        lod=0;muro_h(n_-2,n_+.9,orient(p.simplify(.6)) if p.area>300 else orient(p.buffer(.3)))
from shapely import make_valid as make_valid_
PALO=[Point(*loc([(x,y)])[0]) for x,y,t in json.load(open(B+'nodos.json')) if t.get('natural')=='tree' and t.get('leaf_type')=='palm']
# el faro está en la punta de la planta que mira al sur
FAR=(512.5,1433.6)
