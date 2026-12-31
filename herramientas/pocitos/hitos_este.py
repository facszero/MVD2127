# Emblemáticos del Buceo: Montevideo Shopping, World Trade Center, Panamericano, torres, Forum y Puertito.
# Plantas y alturas medidas; rasgos vistos en fotografías publicadas en Wikimedia Commons (no se usa ninguna imagen).
OR={r[0]:r for r in AL};VZ=(168,196,214);VO=(96,128,156);AC=hx('9aa3a8')
LET.update({k:v.replace(' ','') for k,v in {'S':'01111 11000 11000 01110 00011 00011 11110','H':'10001 10001 10001 11111 10001 10001 10001','P':'11110 10011 10001 11110 10000 10000 10000','G':'01110 11001 10000 10111 10001 11001 01110','U':'10001 10001 10001 10001 10001 11011 01110','R':'11110 10011 10001 11110 10100 10010 10001','A':'00100 01110 11011 10001 11111 10001 10001','C':'01110 11001 10000 10000 10000 11001 01110',' ':'00000 00000 00000 00000 00000 00000 00000'}.items()})
def texto(C,x,y,t,u,col,n):
    for k,ch in enumerate(t):
        for f in range(7):
            j=0
            while j<5:
                if LET[ch][f*5+j]=='1':
                    a=j
                    while j<5 and LET[ch][f*5+j]=='1':j+=1
                    C.r4(x+(k*6+a)*u,x+(k*6+j)*u+.01,y+(6-f)*u,y+(7-f)*u+.01,29,col,n)
                else:j+=1
def anillos(p):
    p=orient(p);return [p.exterior.coords]+[h.coords for h in p.interiors] # el hueco va al revés: la cara mira al patio
def muro_vidrio(p,y0,y1,h=3.6,mod=2.6,col=VZ,banda=None,alto=.9,vuelo=.06,t=58,tope=1):
    """muro cortina: un paño de vidrio por módulo y piso, con antepecho o losa opcional"""
    f=max(1,round((y1-y0)/h));f=f if lod==0 or banda and alto/h>.3 and len(p.exterior.coords)<16 else max(1,f//4)
    for R_ in anillos(p):
        for a,b in zip(R_,R_[1:]):
            if np.hypot(a[0]-b[0],a[1]-b[1])<.12:continue
            C=Cara(a,b);n=max(1,round(C.L/mod));n=n if lod==0 else max(1,n//3)
            for k in range(f):
                ya,yb=y0+(y1-y0)*k/f,y0+(y1-y0)*(k+1)/f
                for i in range(n):C.r4(C.L*i/n,C.L*(i+1)/n,ya,yb,t,osc(col,1.12+.2*((i*7+k*13)%5)/4),v=(.42,1) if t==58 else (0,1))
                if t==58 and yb-ya<9:
                    for i in range(n): # oficinas con luz: franjas de ventanas encendidas al azar
                        if (i*31+k*17+int(C.L*7)+(i//3)*13+int(abs(C.o[0])))%9==0:C.r4(C.L*i/n+.08,C.L*(i+1)/n-.08,ya+(yb-ya)*.42,ya+(yb-ya)*.86,29,(172,142,92),.07)
                if t==58 and yb-ya>=9: # de lejos: las mismas luces, en menos planos
                    for i in range(n):
                        for r_ in range(4):
                            if (i*31+k*17+r_*7+int(C.L*7)+int(abs(C.o[0])))%6==0:u_=C.L/n/3;xa=C.L*i/n+u_*((i+r_+k)%3);C.r4(xa+.08,xa+u_-.08,ya+(yb-ya)*(r_+.42)/4,ya+(yb-ya)*(r_+.86)/4,29,(172,142,92),.09)
                if banda:
                    if vuelo>.2 and lod==0:pass
                    elif lod==0:C.caja(0,C.L,ya,ya+alto,vuelo,banda,lados=0,abajo=int(vuelo>.3))
                    else:C.r4(0,C.L,ya,ya+(yb-ya)*alto/h,2,banda,.05)
    if banda and vuelo>.2 and lod==0: # losa volada continua, con las esquinas cerradas
        Q=p.buffer(vuelo,join_style=2,mitre_limit=2).simplify(.05)
        for k in range(f):
            ya=y0+(y1-y0)*k/f
            for R_ in anillos(Q):
                for a,b in zip(R_,R_[1:]):
                    if np.hypot(a[0]-b[0],a[1]-b[1])>.05:C=Cara(a,b);C.r4(0,C.L,ya,ya+alto,2,banda)
            techo(Q,ya+alto,osc(banda,1.02))
            if k:techo(Q,ya,osc(banda,.72))
    if tope:techo(p,y1,hx('9c9a94'))
def cara_s(p):return [Cara(a,b) for a,b in zip(orient(p).exterior.coords,orient(p).exterior.coords[1:]) if np.hypot(a[0]-b[0],a[1]-b[1])>.3]
def cuad(p,m=0):return orient(p.minimum_rotated_rectangle.buffer(-m,join_style=2) if m else p.minimum_rotated_rectangle)
def grandes(g,a=400):return sorted([(c[1],c[0]) for c in OR[g][4][1:] if c[0].area>a],key=lambda k:-k[1].area)
@hito(185777486)
def wtc12(p,i,e): # torres gemelas: abajo damero blanco con franjas de vidrio, arriba caja de vidrio oscuro, eje blanco y mástil
    yr=e['su'];BL_=hx('e6e7e4');baja=orient(OR[185777486][1].simplify(.4));muro_vidrio(baja,yr-.5,yr+4.6,4.6,3,VO,BL_,.8)
    for y1,r in grandes(185777486):
        T=cuad(r);yt=yr+66;ym=yr+4.6+(yt-yr-4.6)*.6;muro_vidrio(T,yr,ym,3.7,3.4,VO,BL_,1.9,.12,tope=0);muro_vidrio(T.buffer(-.35,join_style=2),ym,yt,3.7,2.4,(70,100,132))
        for C in cara_s(T):
            C.caja(C.L/2-1.5,C.L/2+1.5,yr,yt+1.6,.5,BL_,abajo=0)
            for x in(0,C.L):C.caja(max(0,x-1.3),min(C.L,x+1.3),yr,ym+.6,.22,BL_,abajo=0)
        x,z=T.centroid.x,T.centroid.y;bloque(cuad(T,7),yt,yt+6.4,liso(BL_));rev(x,z,[(.9,yt+6.4),(.7,yt+9),(.35,yt+15),(.08,yt+22)],hx('eceae6'),8)
@hito(185777500)
def wtc3(p,i,e): # vidrio azul oscuro rayado de blanco sobre basamento con esquinas curvas
    yr=e['su'];b=orient(OR[185777500][1].simplify(.12));muro_vidrio(b,yr-.5,yr+13.8,3.6,2.4,VZ,hx('eceeec'),1.0,.25);T=cuad(max((r for _,r in grandes(185777500)),key=lambda k:k.area))
    muro_vidrio(T,yr+13.8,yr+61,3.7,2.6,(62,92,124),hx('dfe4e6'),.24,.07);cor=cuad(T,8.5);bloque(cor,yr+61,yr+68.5,liso(hx('8d979d'),41))
@hito(185777505)
def wtc4(p,i,e): # prisma espejado
    yr=e['su'];T=orient(p.simplify(.4));muro_vidrio(T,yr-.5,yr+6,6.5,3,(120,150,166),tope=0);muro_vidrio(T,yr+6,yr+127,3.15,2.05,(176,208,236),hx('b9c9d6'),.16,.05)
    for C in cara_s(T):C.caja(0,C.L,yr+121,yr+127,.05,(92,112,140),58,lados=0,abajo=0)
    bloque(cuad(T,9),yr+127,yr+130,liso(AC,41));C=max(cara_s(T),key=lambda k:-k.n[0]-k.n[1]*.3);a=C.L/2;q(C.p(a-6,yr+5,0),C.p(a+6,yr+5,0),C.p(a+6,yr+5.5,7),C.p(a-6,yr+5.5,7),58,(180,225,205))
def torre_v(g,h,col,banda,alto,mod=2.4,ph=3.5,rem=4,vu=.08):
    @hito(g)
    def f(p,i,e):
        yr=e['su'];T=orient(p.simplify(.18));muro_vidrio(T,yr-.5,yr+h,ph,mod,col,banda,alto,vu);r=T.buffer(-6,join_style=2)
        if r.area>20:bloque(r if r.geom_type=='Polygon' else r.convex_hull,yr+h,yr+h+rem,liso(AC,41))
torre_v(185777542,83,(150,178,196),hx('d9dcda'),1.0,2.6,3.6,7)
torre_v(185777571,74.3,(140,172,188),hx('e6e8e4'),.8,2.2,3.7,5.5,.3)
torre_v(185777502,106.4,(120,156,186),hx('aebcc6'),.3,2.4,3.6,3)
torre_v(185777501,23,(128,158,170),hx('e2e2de'),1.1,2.6,3.9,3)
torre_v(185777503,20.5,(120,148,160),hx('d8d6d0'),1.3,2.8,4.1,4)
torre_v(185574334,13.5,(150,180,196),hx('eceeec'),1.1,2.6,3.6,0)
torre_v(185777467,12.2,(140,168,184),hx('e8e9e6'),1.2,2.6,4.0,2.4)
def torre_dep(g,h,c,n,rem=6,mod=3.6):
    @hito(g)
    def f(p,i,e): # torre de apartamentos: losas y balcones corridos claros
        yr=e['su'];T=orient(p.simplify(.2));cc=hx(c);S=dict(c=cc,cl=osc(cc,1.08),mod=mod,faja=1,fp=.25,pisos=[(4.2,'r',2.8,(.05,.85),{'v':18,'marco':0,'c':osc(cc,.8)})]+[((h-4.2)/n,'r',2.3,(.08,.82),{'v':16,'marco':0,'alf':0,'corr':2 if k%1==0 else 58}) for k in range(n)],rem='1.0');cuerpo(T,i,yr+h,S,yr=yr)
        for _,r in grandes(g,60)[-1:]:bloque(cuad(r),yr+h,yr+h+rem,liso(osc(cc,.95)));bloque(cuad(r,2.2),yr+h+rem,yr+h+rem+2.4,liso(osc(cc,.9)))
for a in((185777539,69.4,'eae6da',21,8.4),(185777544,58.2,'eae6da',18,8.4),(185777546,51.8,'e6dfd0',16,8),(185778145,53.1,'dcd6c2',17,7),(185564716,53.0,'dcd6c2',17,7),(185564720,52.9,'dcd6c2',17,7)):torre_dep(*a)
@hito(185778148)
def panamericano(p,i,e): # losa de 17 pisos sobre columnas en V
    yr=e['su'];T=cuad(p.buffer(-2.6,join_style=2).buffer(2.6,join_style=2));y0=yr+7.2;y1=yr+52.6;Z=sorted(cara_s(T),key=lambda k:-k.L);n=16;H=(y1-y0)/n;gr=hx('e4e6e2')
    for C in Z[:2]:
        m=max(1,round(C.L/3.3));b=C.L/m
        for f in range(n):
            y=y0+H*f
            if lod==0:
                for k in range(m):C.r4(b*k+.12,b*(k+1)-.12,y+.75,y+H-.12,18+int((k*5+f*3)%4==0)*2,(210,222,230),0);C.r4(b*k+.12,b*(k+1)-.12,y+.12,y+.75,58,(150,180,196),.02)
                C.caja(0,C.L,y-.12,y+.12,.4,gr,lados=0)
            elif f%4==0:
                for k in range(0,m,4):C.r4(b*k,min(C.L,b*(k+4)),y,y+H*4,25,(210,220,228))
        if lod==0:
            for k in range(m+1):x=min(max(b*k,.12),C.L-.12);C.caja(x-.12,x+.12,y0,y1,.34,gr,lados=1,abajo=0)
    for C in Z[2:]:C.r4(0,C.L,y0,y1,41,hx('d6d4cc'))
    techo(T,y1,hx('b0b0aa'));techo(T,y0+.02,hx('8c8c88'));C=Z[0];A=Z[2].L
    for x in np.arange(5,C.L-4,12.2): # columnas en V en las dos crujías
        for n_ in(-1.2,-A+1.2):
            for s in(-1,1):
                w=.42;q(C.p(x-w,yr-.4,n_+.3),C.p(x+w,yr-.4,n_+.3),C.p(x+s*4.4+w,y0,n_+.3),C.p(x+s*4.4-w,y0,n_+.3),2,gr);q(C.p(x+w,yr-.4,n_-.3),C.p(x-w,yr-.4,n_-.3),C.p(x+s*4.4-w,y0,n_-.3),C.p(x+s*4.4+w,y0,n_-.3),2,osc(gr,.9))
                for d in(-w,w):q(C.p(x+d,yr-.4,n_-.3),C.p(x+d,yr-.4,n_+.3),C.p(x+s*4.4+d,y0,n_+.3),C.p(x+s*4.4+d,y0,n_-.3),2,osc(gr,.82))
    muro_vidrio(cuad(T,3.4),yr-.5,yr+3.6,4,3,(120,150,160),gr,.3);
    for x in np.linspace(14,C.L-14,4):bloque(rect(C,x-4,x+4,-3,-A+3),y1,y1+4.2,liso(hx('d9d8d0')))
@hito(185777928)
def forum(p,i,e): # Forum: fachadas onduladas, losas blancas voladas y vidrio oscuro alrededor de un patio
    yr=e['su'];b=OR[185777928][1].simplify(.3).buffer(0);y=yr;Q=[(22.6,b)]+sorted([(c[1]-OR[185777928][2],c[0].intersection(b)) for c in OR[185777928][4][1:]],key=lambda k:k[0]);y0=yr-.6
    for h,r in Q:
        for s in (r.geoms if hasattr(r,'geoms') else [r]):
            if s.geom_type=='Polygon' and s.area>120:muro_vidrio(s.simplify(.35),y0,yr+h,3.75,2.6,(92,120,134),hx('eff0ec'),.42,1.0)
        y0=yr+h
@hito(185778070)
def yacht(p,i,e): # Yacht Club: barco blanco, cubiertas curvas y puente alto
    yr=e['su'];BL_=hx('f3f2ec');b=orient(OR[185778070][1].simplify(.12))
    for k,(ya,yb,d) in enumerate(((0,3.8,0),(3.8,7.6,.0))):muro_vidrio(b,yr+ya-(.6 if k==0 else 0),yr+yb,3.8,2.6,(150,176,190),BL_,2.1,.9)
    x,z=1886,-883.5;c=Point(x,z);T=orient(c.buffer(8.4,quad_segs=4));N=[(10.8,9.6),(14.2,8.4),(17.6,7.6),(21,6.8),(24.4,6.0),(27.7,4.4)];y=7.6
    for yb,r in N:
        el=orient(Polygon([(x+r*1.25*np.cos(t)*np.cos(-.25)-r*.8*np.sin(t)*np.sin(-.25),z+r*1.25*np.cos(t)*np.sin(-.25)+r*.8*np.sin(t)*np.cos(-.25)) for t in np.linspace(0,2*np.pi,21)[:-1]]));muro_vidrio(el,yr+y,yr+yb,3.4,2.4,(140,166,182),BL_,2.0,.7);y=yb
    rev(x,z,[(.35,yr+y),(.2,yr+y+5),(.06,yr+y+11)],BL_,6);cubo(x,z,.6,5,.16,yr+y+5.4,yr+y+5.6,2,BL_)
@hito(185777469)
def shopping(p,i,e): # ladrillo armado de Dieste: muros que ondulan más cuanto más suben, con ojos de buey
    yr=e['su'];LAD=(255,222,200);B0=orient(Polygon(OR[185777469][1].exterior).simplify(1.2));y1=yr+12.8;na=hx('d8622a')
    def onda(R_,y0,y1,A=.95,lam=5.6,ojos=True):
        for a,b in zip(R_.exterior.coords,R_.exterior.coords[1:]):
            if np.hypot(a[0]-b[0],a[1]-b[1])<.4:continue
            C=Cara(a,b);H=y1-y0
            if C.L<9 or lod:
                for k in range(m:=max(1,round(C.L/(3.4 if lod==0 else 14)))):
                    for f in range(v:=max(1,round(H/(3.4 if lod==0 else 14)))):C.r4(C.L*k/m,C.L*(k+1)/m,y0+H*f/v,y0+H*(f+1)/v,4,LAD)
                continue
            on=round(C.L/lam);l=C.L/on;m=on*6;v=max(2,round(H/3.2));N=lambda x,t:A*t*t*(np.sin(2*np.pi*x/l-np.pi/2)+1)/2
            for k in range(m):
                xa,xb=C.L*k/m,C.L*(k+1)/m
                for f in range(v):ta,tb=f/v,(f+1)/v;q(C.p(xa,y0+H*ta,N(xa,ta)),C.p(xb,y0+H*ta,N(xb,ta)),C.p(xb,y0+H*tb,N(xb,tb)),C.p(xa,y0+H*tb,N(xa,tb)),4,osc(LAD,.9+.13*np.sin(2*np.pi*(k+.5)/6)),u=(k%3/3,k%3/3+.333))
                q(C.p(xa,y1,N(xa,1)),C.p(xb,y1,N(xb,1)),C.p(xb,y1,-.3),C.p(xa,y1,-.3),2,(196,160,140))
            if ojos:
                for k in range(on):
                    x=l*(k+.5);y=y0+H*.62;n_=N(x,.62);M=10
                    for r1,r0,co,d in((.95,.62,(214,150,120),.14),(.62,0,(34,38,44),.1)):
                        for j in range(M):s,t=2*np.pi*j/M,2*np.pi*(j+1)/M;q(C.p(x+r0*np.cos(s),y+r0*np.sin(s),n_+d),C.p(x+r1*np.cos(s),y+r1*np.sin(s),n_+d),C.p(x+r1*np.cos(t),y+r1*np.sin(t),n_+d),C.p(x+r0*np.cos(t),y+r0*np.sin(t),n_+d),2,co)
    onda(B0,yr-.6,y1);techo(B0,y1,hx('b9b4aa'))
    for h,r in sorted([(c[1]-OR[185777469][2],c[0]) for c in OR[185777469][4][1:] if c[0].area>200],key=lambda k:k[0]):
        r=orient(r.simplify(1.0))
        if abs(r.area-723)<30:continue
        bs=yr+(12.8 if h<18 else 12.8 if r.area>800 and r.centroid.y<-1600 else 17);on=r.area>800
        onda(r,bs-(4 if on else 0),yr+h,.6,5.6,False);techo(r,yr+h,hx('c4beb2'))
    H=orient(max((c[0] for c in OR[185777469][4][1:] if abs(c[0].area-723)<30),key=lambda k:k.area).simplify(.8)) # hotel en cuña
    muro_vidrio(H,yr-.5,yr+43,3.5,2.8,(128,154,168),hx('dcd8cf'),1.5,.12);bloque(H.buffer(-5),yr+43,yr+51,liso(hx('cfcac0')))
    # acceso y letras sobre Herrera, tótem naranja
    C=min((k for k in cara_s(B0) if k.L>20 and k.n[0]<-.7),key=lambda k:abs(k.o[1]+1667));L=C.L;C.caja(L/2-13,L/2+13,yr+4.2,yr+9.2,2.6,(222,170,140),4);C.r4(L/2-12,L/2+12,yr,yr+4.2,58,(170,200,210),1.3);t_='MONTEVIDEO SHOPPING';u=22/(len(t_)*6);texto(C,L/2-11,yr+6.0,t_,u,(255,250,240),2.72)
    a=C.p(L/2+22,0,9);k=np.arctan2(C.n[1],C.n[0]);cubo(a[0],a[2],k,.8,3.2,suelo(a[0],a[2])-.3,suelo(a[0],a[2])+11,2,na)
import lugares as _lu
_a=_lu.gid(1303,-1620,8)
if _a and _a[0]!=185777469:
    @hito(_a[0])
    def anexo(p,i,e):yr=e['su'];muro_vidrio(orient(p.simplify(.3)),yr-.4,W[i][1],3.6,2.8,(150,176,190),(214,140,108),1.5,.12)
PUERTO=json.load(open(AQ+'/puerto.json'))
def puertito():
    """muelles de madera, veleros con palo, lanchas y barcas de pesca donde los muestra la ortofoto"""
    global sec,lod
    ag=-COTA+.25;rg=np.random.default_rng(12);MU=[Polygon(m) for m in PUERTO['muelles'] if 1850<np.mean([k[0] for k in m])<2030]+[Polygon([(1861,-1091.4),(1913,-1091.4),(1913,-1089),(1861,-1089)])]
    for lod in(0,1):
        for m in MU:
            m=cuad(m);C=max(cara_s(m),key=lambda k:k.L);w=m.area/C.L/2;c=m.centroid;n=max(1,round(C.L/18));C2=Cara(C.p(0,0,-w+1.1)[::2],C.p(C.L,0,-w+1.1)[::2]) if 0 else C
            for k in range(n):
                a=C.p(C.L*(k+.5)/n,0,-w);sec='1v%d_%d'%(int(a[0]//130),int(a[2]//170));cubo(a[0],a[2],np.arctan2(C.r[1],C.r[0]),C.L/n+.05,2.2,ag+.5,ag+.95,5,(196,170,134),5,(206,182,146))
                if lod==0:
                    for s in(-1,1):cubo(a[0]+C.n[0]*1.2*s,a[2]+C.n[1]*1.2*s,0,.26,.26,ag-1.5,ag+2.2,2,(120,104,86))
        for x,z,a,L,A in PUERTO['barcos']:
            pt=Point(x,z)
            if any(m.contains(pt) for m in MU) or z<-1230 or x<1790:continue
            r=np.random.default_rng(int(abs(x*31+z*17)));sec='1v%d_%d'%(int(x//130),int(z//170));k,s=np.cos(a),np.sin(a)
            if r.random()<.5:k,s=-k,-s
            A=min(A,L*.36);B=lambda u,v,y:(x+k*u*L/2-s*v*A/2,y,z+s*u*L/2+k*v*A/2);cc=[(246,246,242)]*6+[(40,66,110),(190,52,46),(235,226,196)];c_=cc[r.integers(len(cc))];y0,y1=ag-.15,ag+.55+L*.045
            E_=[(-1,.55),(-.3,1),(.35,.86),(.75,.45),(1,.02)] if lod==0 else [(-1,.6),(.3,.95),(1,.02)]
            for (u0,v0),(u1,v1) in zip(E_,E_[1:]):
                for sg in(1,-1):q(B(u0,v0*.7*sg,y0),B(u1*.97,v1*.7*sg,y0),B(u1,v1*sg,y1),B(u0,v0*sg,y1),2,c_)
                q(B(u0,-v0,y1),B(u0,v0,y1),B(u1,v1,y1),B(u1,-v1,y1),2,(232,226,212))
            q(B(-1,-.4,y0),B(-1,.4,y0),B(-1,.55,y1),B(-1,-.55,y1),2,c_);m=B(-.12,0,0);cubo(m[0],m[2],np.arctan2(s,k),L*.36,A*.56,y1,y1+.62,2,(250,250,247));vel=r.random()<.76 or abs(z+1100)<120 and x>1930
            if vel:
                h=L*1.25+1;cubo(*B(.12,0,0)[::2],0,.13,.13,y1,y1+h,2,(226,228,230))
                if lod==0:
                    b0,b1=B(.12,0,0),B(-.78,0,0)
                    for sg in(1,-1):q((b0[0],y1+1.35,b0[2]),(b1[0],y1+1.35,b1[2]),(b1[0],y1+1.75,b1[2]),(b0[0],y1+1.8,b0[2]),2,[(48,84,140),(230,228,220),(150,40,44)][r.integers(3)]) if sg==1 else None
                    for u in(.98,-.98):e_=B(u,0,0);q((e_[0],y1,e_[2]),(e_[0]+.05,y1,e_[2]+.05),(b0[0]+.05,y1+h-.2,b0[2]+.05),(b0[0],y1+h-.2,b0[2]),2,(170,174,178))
            elif lod==0:cubo(m[0],m[2],np.arctan2(s,k),L*.2,A*.5,y1+.62,y1+1.7,58,(150,176,190),2,(244,244,240))
    lod=0
