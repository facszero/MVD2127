# Volumen y luces de las torres residenciales. Cada una es un cuerpo de losas y terrazas con jardines, vidrio cálido y filos encendidos.
rt=np.random.default_rng(2127777);BLA=hx('e9e7e0');VD=(150,176,186)
def giro(p,a,x,z):return orient(_ro(p,a,origin=(x,z)))
def losas(f,y0,n,h,col,vid,luz,jard=.0,sal=1.5,semilla=0):
    """f(k) da la planta del piso k: vidrio retirado, losa volada, baranda y, en algunos pisos, jardín"""
    r=np.random.default_rng(semilla)
    paso=1 if lod==0 else 2
    for k in range(0,n,paso):
        P_=f(k);y=y0+h*k;hh=h*min(paso,n-k);V=P_.buffer(-sal,join_style=2)
        if V.is_empty:continue
        for C in cara_s(orient(V)):
            m=max(1,round(C.L/(3.1 if lod==0 else 7)))
            for i in range(m):
                a,b=C.L*i/m,C.L*(i+1)/m;u=r.random();C.r4(a,b,y,y+hh,58 if u<.62 else 18,osc(vid,1.1+.25*r.random()),0,v=(.35,1))
                if u>.7 and lod==0:C.r4(a+.1,b-.1,y+.5,y+h-.45,29,(176,140,88),.05)
                elif u>.55 and lod:e=h*r.integers(paso);C.r4(a+.4,a+(b-a)*.55,y+min(e,hh-h)+.5,y+min(e,hh-h)+h-.45,29,(176,140,88),.06)
        S_=orient(P_)
        for C in cara_s(S_):
            C.r4(0,C.L,y-.18,y+(.22 if lod==0 else .95),2,col)
            if lod==0:C.r4(0,C.L,y+.22,y+1.05,58,(196,220,226),-.08)
            if jard and lod==0 and C.L>5 and r.random()<jard:
                w=C.L*r.uniform(.3,.7);a=r.uniform(.4,C.L-w-.4);C.caja(a,a+w,y+.22,y+.8,-.1,hx('8f8a80'),n0=-.9,lados=0,abajo=0)
                for g_ in np.arange(a+.6,a+w-.3,1.3):q(C.p(g_-.9,y+.45,-.5),C.p(g_+.9,y+.45,-.5),C.p(g_+.9,y+2.2,-.5),C.p(g_-.9,y+2.2,-.5),56,(215,250,205))
        if lod==0 or k%8==0:techo(S_,y+.22,osc(col,.9))
        if lod==0:techo(S_,y-.18,osc(col,.68))
TOR_MU=[]
for nt,T_ in enumerate(TORRES):
    x,z,an,h,est=T_['x'],T_['z'],T_['an'],T_['h'],T_['est'];ys=min(suelo(*k) for k in T_['base'].exterior.coords);yt=max(suelo(*k) for k in T_['base'].exterior.coords);sector(x,z);c=NE[[0,1,3,4,2][nt%5]];c2=NE[(nt+2)%5];pod=T_['base'];y0=yt+9.4;H_=3.45;n=int(round((h-9.4)/H_));Yf=y0+n*H_
    pl=lambda a,b,r=0:orient(box(x-a/2+r,z-b/2+r,x+a/2-r,z+b/2-r).buffer(r,quad_segs=3) if r else box(x-a/2,z-b/2,x+a/2,z+b/2))
    if est=='aletas':f=lambda k:giro(pl(24-(k>n*.72)*4-(k>n*.88)*4,19-(k>n*.72)*3,4.5),an,x,z)
    elif est=='espiral':f=lambda k:giro(pl(22-6*k/n,22-6*k/n,3),an+k*2.1,x,z)
    elif est=='jardines':f=lambda k:orient(_tr(giro(pl(21,17,2),an,x,z),*(np.array([np.cos(np.radians(an)),np.sin(np.radians(an))])*(2.6*(1 if (k//6)%2 else -1)))))
    elif est=='terrazas':f=lambda k:giro(orient(box(x-12+max(0,(k-n*.45)*.42),z-9,x+12,z+9)),an,x,z)
    else:f=None
    for lod in(0,1):
        # basamento comercial y vecinal con techo verde
        for C in cara_s(pod):
            m=max(1,round(C.L/4.2))
            for i in range(m):C.r4(C.L*i/m+.15,C.L*(i+1)/m-.15,yt+.3,yt+4.1,21 if (i+nt)%3 else 20,VID,.02)
            C.r4(0,C.L,ys-.5,yt+.3,41,hx('8d8a84'));C.r4(0,C.L,yt+4.1,yt+5.0,2,BLA,.04);C.r4(0,C.L,yt+5.0,yt+8.3,58,(170,196,204),0,v=(.35,1));C.caja(0,C.L,yt+8.3,yt+9.4,.7,BLA,lados=0)
        techo(pod,yt+9.4,(96,124,78))
        rg_=np.random.default_rng(nt);
        for _ in range(9 if lod==0 else 4):
            a,b=rg_.uniform(-17,17),rg_.uniform(-13,13)
            if abs(a)<13.5 and abs(b)<11.5:continue
            w=np.radians(an);px,pz=x+a*np.cos(w)-b*np.sin(w),z+a*np.sin(w)+b*np.cos(w)
            for d in(0,1.57):q((px-1.7*np.cos(d),yt+9.6,pz-1.7*np.sin(d)),(px+1.7*np.cos(d),yt+9.6,pz+1.7*np.sin(d)),(px+1.7*np.cos(d),yt+13.4,pz+1.7*np.sin(d)),(px-1.7*np.cos(d),yt+13.4,pz-1.7*np.sin(d)),56,(210,245,205))
        if f:losas(f,y0,n,H_,BLA,VD,c,.55 if est=='jardines' else .22,1.6,nt)
        else: # dos cuerpos esbeltos unidos por puentes
            w=np.radians(an);d=np.array([np.cos(w),np.sin(w)])*9.6
            for s_,nn in((-1,n),(1,int(n*.84))):
                g_=lambda k,s_=s_:orient(_tr(giro(pl(13.5,16,2.5),an,x,z),*(d*s_)));losas(g_,y0,nn,H_,BLA,VD,c,.25,1.4,nt*7+s_)
            for t in(.34,.6,.8):yy=y0+int(n*t)*H_;Bp=giro(pl(9,6),an,x,z);bloque(Bp,yy,yy+6.6,liso((176,206,214),58),rc=(96,124,78))
        if est=='aletas': # costillas verticales
            Q_=f(0)
            for C in [k for k in cara_s(Q_) if k.L>6]:
                for t in(.2,.8):C.caja(C.L*t-.35,C.L*t+.35,y0,Yf-H_*2,.9,osc(BLA,1.05),lados=1,abajo=0)
        tope=f(n-1) if f else None
        cx_,cz_=(tope.centroid.x,tope.centroid.y) if tope is not None else (x-np.cos(np.radians(an))*9.6,z-np.sin(np.radians(an))*9.6)
        rev(cx_,cz_,[(4.2,Yf),(4.0,Yf+4.5),(.05,Yf+4.6)],osc(BLA,.92),12 if lod==0 else 6);rev(cx_,cz_,[(.5,Yf+4.5),(.3,Yf+11),(.06,Yf+20)],hx('8b959c'),6)
    lod=0
    # filos de luz: aristas, coronamiento y basamento
    aro(cx_,cz_,Yf+4.2,4.3,c,.35,14);aro(cx_,cz_,Yf+12,1.3,c2,.16,10,.16);fcaja((cx_-.15,cz_),(cx_+.15,cz_),.3,Yf+20,Yf+20.4,(255,70,80))
    for C in cara_s(pod):en(C,.1,C.L-.1,yt+8.1,yt+8.28,.72,None,c2)
    K=[(f,n)] if f else [(lambda k:orient(_tr(giro(pl(13.5,16,2.5),an,x,z),*(-d))),n),(lambda k:orient(_tr(giro(pl(13.5,16,2.5),an,x,z),*d)),int(n*.84))]
    for g_,nn in K:
        for k in range(0,nn+1,max(6,nn//6)):
            for C in cara_s(g_(min(k,nn-1))):en(C,0,C.L,y0+H_*k-.12,y0+H_*k+.1,.05,None,c)
        if est!='espiral': # filo vertical en las esquinas mayores
            Zc=sorted(cara_s(g_(0)),key=lambda k:-k.L)[:2]
            for C in Zc:en(C,C.L*.5-.1,C.L*.5+.1,y0,y0+H_*(nn*.7),.95 if est=='aletas' else .06,None,osc(c,.9))
        else:
            for k in range(nn-1):
                a=g_(k).exterior.coords[0];b=g_(k+1).exterior.coords[0]
                fq((a[0],y0+H_*k,a[1]),(a[0]+.2,y0+H_*k,a[1]+.2),(b[0]+.2,y0+H_*(k+1),b[1]+.2),(b[0],y0+H_*(k+1),b[1]),None,c)
    if nt%2==0: # pantalla vertical residencial, una por torre como mucho
        C=max(cara_s((f or K[0][0])(2)),key=lambda k:k.L);w=min(9.5,C.L*.6);yy=y0+H_*int(n*.42);en(C,C.L/2-w/2,C.L/2+w/2,yy,yy+w*.75,.35 if est!='aletas' else 1.0,afiche([3,8,2,4,9][nt//2%5]),(255,)*3)
    HOL.append((cx_,cz_,Yf+34,nt%4)) if nt%2 else HOL.append((x+np.cos(np.radians(an))*26,z+np.sin(np.radians(an))*26,yt+46,(nt//2)%4))
    TOR_MU.append((ys-.5,yt+9.4,list(pod.exterior.coords[:-1])));cuenta['torres residenciales']+=1
