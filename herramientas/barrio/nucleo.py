# Piezas comunes a todos los barrios: caras, fachadas por tipo, techos, columnas y sólidos de revolución.
# Se ejecuta dentro del generador de cada barrio, que define antes `suelo(x,z)`, `circ` y las bibliotecas.
G=collections.defaultdict(lambda:[[],[],[]]);sec='';lod=0;FRE=[];LUZ=[];CART=[];CORN=[];stats=collections.Counter()
def q(a,b,c,e,t,col,u=(0,1),v=(0,1)): # abajo-izq, abajo-der, arriba-der, arriba-izq
    X=G[sec,lod];X[0].append((a,b,c,e));k,r=t%8,t//8;m=.03
    U0,U1=(k+m+u[0]*(1-2*m))/8,(k+m+u[1]*(1-2*m))/8;V0,V1=(r+1-m-v[0]*(1-2*m))/8,(r+1-m-v[1]*(1-2*m))/8
    X[1].append(((U0,V0),(U1,V0),(U1,V1),(U0,V1)));X[2].append(col if isinstance(col[0],tuple) else (col,)*4)
class Cara: # plano de una pared: s hacia la derecha vista desde afuera, y arriba, n hacia afuera
    def __init__(s,a,b):
        s.L=np.hypot(b[0]-a[0],b[1]-a[1]);s.o=b;s.r=((a[0]-b[0])/s.L,(a[1]-b[1])/s.L);s.n=(-s.r[1],s.r[0])
    def p(s,x,y,n=0):return (s.o[0]+s.r[0]*x+s.n[0]*n,y,s.o[1]+s.r[1]*x+s.n[1]*n)
    def r4(s,x0,x1,y0,y1,t,col,n=0,**k):
        if x1-x0>.02 and y1-y0>.02:q(s.p(x0,y0,n),s.p(x1,y0,n),s.p(x1,y1,n),s.p(x0,y1,n),t,col,**k)
    def caja(s,x0,x1,y0,y1,n1,col,t=2,n0=0,lados=1,abajo=1):
        s.r4(x0,x1,y0,y1,t,col,n1);q(s.p(x0,y1,n1),s.p(x1,y1,n1),s.p(x1,y1,n0),s.p(x0,y1,n0),t,col)
        if abajo:q(s.p(x0,y0,n0),s.p(x1,y0,n0),s.p(x1,y0,n1),s.p(x0,y0,n1),t,osc(col,.7))
        if lados:
            q(s.p(x0,y0,n0),s.p(x0,y0,n1),s.p(x0,y1,n1),s.p(x0,y1,n0),t,osc(col,.85));q(s.p(x1,y0,n1),s.p(x1,y0,n0),s.p(x1,y1,n0),s.p(x1,y1,n1),t,osc(col,.85))
def osc(c,k):return tuple(min(255,int(a*k)) for a in c)
def hx(s):return tuple(bytes.fromhex(s))
PAL=[hx(s) for s in 'e9dfc8 dccba6 cfb98f e3d3b8 d8c3b4 c9a792 e8e4da cfd0c6 b9c0b4 d6b98a c98f6d b4a79a dfd9c9 c7b7a0 a9b3b5 e6d6a8 d2a58c bcae8f'.split()]
PIE=[hx(s) for s in 'c9c2b2 b8b2a6 d3cbb8 a8a299'.split()];MAD=[hx(s) for s in '6b4630 4c5a45 7a5136 3f4c57 5b3a30 88806f'.split()];TOL=[hx(s) for s in 'c8d6b0 ffffff b8cce0 ffd9b0 d0d0d0'.split()]
# nombre: planta baja, piso, modulo, ventana(ancho, alto), tejas de ventana, muro, adornos
TIPO={'patricia':(4.6,4.3,3.0,1.15,2.75,(20,8),2,'reja cornisa marco pretil'),'estandar':(4.7,4.3,3.1,1.25,2.9,(8,12),2,'balcon cornisa marco pretil'),'eclectico':(5,4.4,2.9,1.2,2.8,(12,8),2,'balcon cornisa fronton balaustrada pilastra'),
'nouveau':(4.8,4.1,3.3,1.7,2.8,(22,10),2,'balcon cornisa marco pretil'),'deco':(4.3,3.4,2.7,1.5,2.0,(20,14),2,'pilastra faja pretil'),'racional':(4.0,3.0,3.4,2.5,1.5,(14,16),2,'faja pretil'),'oficina60':(4.3,3.3,2.6,2.35,2.3,(18,20),2,'parteluz pretil'),
'banco':(5.6,4.3,3.4,1.6,3.0,(12,20),1,'pilastra cornisa marco balaustrada'),'hormigon':(4.2,3.2,3.0,2.3,1.7,(14,18),41,'losa pretil'),'deposito':(5.0,4.2,4.4,2.4,2.8,(50,22),4,'cornisa pretil'),'vivienda60':(3.6,2.9,3.3,2.0,1.7,(16,52),2,'balconcorrido pretil'),
'tapiada':(4.6,4.2,3.1,1.2,2.6,(4,4),2,'cornisa marco pretil'),'colonial':(4.4,3.9,3.6,1.1,2.1,(20,52),2,'reja cornisa'),'ladrillo':(4.0,3.1,3.2,1.9,1.7,(52,14),4,'faja pretil')}
def fachada(C,y0,y1,ys,tp,c,rn,z,calle,base):
    hg,fh,bw,ww,wh,tv,tm,ad=TIPO[tp];H=y1-ys;L=C.L;pis=max(1,round((H-hg)/fh)+1) if H>hg*.7 else 1
    if pis==1:hg=H
    else:
        k=H/(hg+fh*(pis-1));hg*=k;fh*=k
    cl=tuple(min(255,int(a*1.13)) for a in c);n=max(1,round(L/bw));b=L/n;fino=z!='C';A=z=='A'
    if tm in(1,4,41,3): # aparejo: una teja por modulo y piso
        ym=y0
        for p in range(pis):
            yt=ys+hg+fh*p if p<pis-1 else y1
            if yt<=ym+.05:continue
            nf=max(1,round((yt-ym)/3));
            for f in range(nf):
                for i in range(max(1,round(L/3.2))):m=max(1,round(L/3.2));C.r4(L*i/m,L*(i+1)/m,ym+(yt-ym)*f/nf,ym+(yt-ym)*(f+1)/nf,tm,c)
            ym=yt
    else:C.r4(0,L,y0,min(y1,y0+2.2),2,(osc(c,.72),osc(c,.72),c,c));C.r4(0,L,y0+2.2,y1,2,c)
    ww=min(ww,b*.82);com=base and calle and hg>3 and rn.random()<(.62 if any(k in calle for k in COM) else .22)
    if base: # planta baja
        if fino:C.caja(0,L,y0,ys+.55,.06,osc(c,.68),lados=0,abajo=0)
        tc=TOL[rn.integers(len(TOL))];dor=rn.integers(n);m=MAD[rn.integers(len(MAD))];cerr=rn.random()
        for i in range(n):
            x=b*(i+.5);yp=suelo(*[C.p(x,0,.8)[j] for j in(0,2)])
            top=min(ys+hg-.75,yp+3.4);
            if top-yp<1.8:continue
            if i==dor and not tp=='deposito':
                hd=min(top,yp+3.0);C.r4(x-.7,x+.7,yp,hd,46,m,.05,u=(0,.5));C.caja(x-.85,x+.85,hd,hd+.18,.12,cl,lados=0)
                if fino:C.r4(x-.7,x+.7,hd-.5,hd-.05,21 if rn.random()<.5 else 20,(255,)*3,.07,v=(.5,.95))
            elif com:
                w=b*.44
                if rn.random()<.24 or tp=='tapiada':C.r4(x-w,x+w,yp+.05,top,46,(190,190,185),.05)
                else:
                    l=rn.random()<.6;C.r4(x-w,x+w,yp+.45,top,21 if l else 20,(255,)*3,.05);C.r4(x-w,x+w,yp+.05,yp+.45,2,osc(m,.8),.06)
                if fino and rn.random()<.45:q(C.p(x-w,top-.35,1.15),C.p(x+w,top-.35,1.15),C.p(x+w,top+.25,.06),C.p(x-w,top+.25,.06),28,tc);C.r4(x-w,x+w,top-.6,top-.35,28,tc,1.15)
            elif tp=='deposito':
                if i%2==0:C.r4(x-ww/2,x+ww/2,yp,min(top+.6,ys+hg-.3),46,osc(m,1.2),.05)
                else:C.r4(x-ww/2,x+ww/2,yp+1,min(top+.6,ys+hg-.3),tv[0]+int(rn.random()<.3),(255,)*3,.05)
            else:
                w=min(ww,1.3)/2;yb=yp+1.0;yt=min(top,yb+2.2);C.r4(x-w,x+w,yb,yt,4 if tp=='tapiada' else (20+int(rn.random()<.35)),(200,190,180) if tp=='tapiada' else (255,)*3,.05)
                if fino:C.caja(x-w-.12,x+w+.12,yb-.16,yb,.14,cl,lados=0)
                if A and 'reja' in ad:C.r4(x-w,x+w,yb,yt,48,(255,)*3,.13)
        if fino and pis>1 and tm==2 or 'cornisa' in ad and fino and pis>1:C.caja(0,L,ys+hg-.28,ys+hg-.06,.2,cl)
    for p in range(1 if base else 0,pis): # pisos altos
        yf=ys+hg+fh*(p-1);
        if yf+1<y0 or yf+fh*.8>y1+.1:continue
        corr='balconcorrido' in ad and n>1
        for i in range(n):
            x=b*(i+.5);alto='balcon' in ad.split();yb=yf+(.12 if alto else max(.12,(fh-wh)*.55));yt=min(yb+wh,yf+fh-.4);w=ww/2;l=rn.random()<.42
            if yb<y0 or yt<yb+.8:continue
            t=tv[int(rn.random()<.3)];C.r4(x-w,x+w,yb,yt,t if tp=='tapiada' else t+int(l),(205,190,180) if tp=='tapiada' else (255,)*3,.05);stats['ventanas']+=1
            if not fino:continue
            if 'marco' in ad or 'fronton' in ad:
                C.caja(x-w-.16,x+w+.16,yt,yt+.2,.13,cl,lados=int(A))
                if A or 'fronton' in ad:C.r4(x-w-.15,x-w,yb,yt,2,cl,.07);C.r4(x+w,x+w+.15,yb,yt,2,cl,.07)
                if 'fronton' in ad and (p==1 or A):q(C.p(x-w-.3,yt+.2,.16),C.p(x+w+.3,yt+.2,.16),C.p(x+.02,yt+.62,.16),C.p(x-.02,yt+.62,.16),2,cl)
            elif not corr and 'parteluz' not in ad:C.caja(x-w-.08,x+w+.08,yb-.13,yb,.12,cl,lados=0,abajo=0)
            if alto and (p<=2 or A):
                C.caja(x-w-.3,x+w+.3,yf-.1,yf+.08,.62,cl,lados=1);y=yf+.08
                C.r4(x-w-.28,x+w+.28,y,y+.95,7 if tp=='eclectico' and p==1 else 48,(255,)*3 if tp=='eclectico' else (235,)*3,.58)
                for sx in(-1,1):
                    xx=x+sx*(w+.28);q(C.p(xx,y,0),C.p(xx,y,.58),C.p(xx,y+.95,.58),C.p(xx,y+.95,0),48,(235,)*3,u=(0,.4))
            if A and rn.random()<.07 and tp in('vivienda60','deco','oficina60','ladrillo','racional'):C.caja(x+w-.7,x+w+.1,yb-.75,yb-.2,.4,(200,200,196),26)
        if 'cajon' in ad and fino and p>=1 and VUELO(C): # balcones de departamento: losa volada, frente macizo o de vidrio
            gr=3 if n>=5 else 2;vid='cajonV' in ad;cf=(205,228,232) if vid else osc(c,1.02)
            for i in range(n):
                if n>2 and (i+DES)%gr==gr-1:continue
                x=b*(i+.5);w=b*.49;C.caja(x-w,x+w,yf-.14,yf+.06,1.3,cl);C.r4(x-w,x+w,yf+.06,yf+1.02,58 if vid else 2,cf,1.27);q(C.p(x-w,yf+1.02,1.27),C.p(x+w,yf+1.02,1.27),C.p(x+w,yf+1.02,1.17),C.p(x-w,yf+1.02,1.17),2,cl)
                for xx in(x-w,x+w):q(C.p(xx,yf+.06,0),C.p(xx,yf+.06,1.27),C.p(xx,yf+1.02,1.27),C.p(xx,yf+1.02,0),58 if vid else 2,osc(cf,.85))
        if corr and fino:C.caja(.3,L-.3,yf-.12,yf+.06,1.0,cl);C.r4(.3,L-.3,yf+.06,yf+1.0,2 if n%2 else 48,osc(c,.9) if n%2 else (235,)*3,.97)
        if fino and 'faja' in ad.split():C.caja(0,L,yf-.16,yf+.04,.1,cl,lados=0)
        if fino and 'losa' in ad:C.caja(0,L,yf-.25,yf+.1,.35,cl,41)
    if fino and pis>1:
        if 'pilastra' in ad and L>4:
            for i in range(0,n+1,1 if tp in('banco','deco') else max(1,n//2)):x=min(max(b*i,.22),L-.22);C.caja(x-.22,x+.22,max(y0,ys+hg if tp!='deco' else ys),y1-.3,.17,cl,1 if tp=='banco' else 2,abajo=0)
        if 'parteluz' in ad:
            for i in range(n+1):x=min(max(b*i,.08),L-.08);C.caja(x-.07,x+.07,max(y0,ys+hg),y1,.32,osc(cl,.9),abajo=0)
    if 'cornisa' in ad and fino:C.caja(-.05,L+.05,y1-.42,y1-.1,.34,cl);C.caja(0,L,y1-.6,y1-.42,.17,cl,lados=0)
VUELO=lambda C:True;DES=0 # el barrio puede vedar los voladizos junto a la pista
def pretil(C,y1,c,h,bal,z):
    if bal:C.r4(0,L:=C.L,y1,y1+.95,7,(255,)*3,.0,u=(0,1)) if C.L<3 else [C.r4(C.L*i/m,C.L*(i+1)/m,y1,y1+.95,7,(255,)*3) for m in[max(1,round(C.L/2.2))] for i in range(m)];return
    C.r4(0,C.L,y1,y1+h,2,osc(c,.95));q(C.p(C.L,y1,-.2),C.p(0,y1,-.2),C.p(0,y1+h,-.2),C.p(C.L,y1+h,-.2),2,osc(c,.75));q(C.p(0,y1+h,0),C.p(C.L,y1+h,0),C.p(C.L,y1+h,-.2),C.p(0,y1+h,-.2),2,osc(c,1.1))
def cubo(x,z,a,l,w,y0,y1,t,c,tt=2,ct=None):
    k,s=np.cos(a),np.sin(a);Q=[(x+k*i*l-s*j*w,z+s*i*l+k*j*w) for i,j in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
    for i in range(4):A_,B_=Q[i],Q[(i+1)%4];C=Cara(A_,B_);C.r4(0,C.L,y0,y1,t,c)
    q(*[(Q[i][0],y1,Q[i][1]) for i in(3,2,1,0)],tt,ct or osc(c,.9))

def columna(C,x,y0,y1,r,c,n0=.05,N=6):
    a=[np.pi*k/N for k in range(N+1)];Q=[(x-r*np.cos(t),n0+r*np.sin(t)) for t in a]
    for (u,v),(w,k) in zip(Q,Q[1:]):q(C.p(u,y0,v),C.p(w,y0,k),C.p(w,y1,k),C.p(u,y1,v),2,osc(c,.92 if u<x else 1.05))
    C.caja(x-r*1.35,x+r*1.35,y1,y1+r*1.1,n0+r*1.35,c);C.caja(x-r*1.25,x+r*1.25,y0-r*.7,y0,n0+r*1.25,c)
def rev(x,z,prof,c,N=12,t=2): # sólido de revolución: [(radio, y), ...]
    for (r0,a0),(r1,a1) in zip(prof,prof[1:]):
        for k in range(N):
            f,g_=2*np.pi*k/N,2*np.pi*(k+1)/N;q((x+r0*np.cos(g_),a0,z+r0*np.sin(g_)),(x+r0*np.cos(f),a0,z+r0*np.sin(f)),(x+r1*np.cos(f),a1,z+r1*np.sin(f)),(x+r1*np.cos(g_),a1,z+r1*np.sin(g_)),t,osc(c,.86+.2*abs(np.cos((f+g_)/2))))
LEJ={'oficina60':(25,4,4),'hormigon':(55,6,7),'racional':(25,4,4),'vivienda60':(54,6,4),'deco':(49,4,8),'banco':(42,2,3),'deposito':(24,3,2),'ladrillo':(42,2,3)}
def lejana(C,y0,y1,ys,tp,c):
    t,nc,nr=LEJ.get(tp,(24,3,2));hg,fh,bw=TIPO[tp][:3];b0=max(y0,ys+min(hg*.35,(y1-ys)*.2));C.r4(0,C.L,y0,b0,2,osc(c,.6))
    m=max(1,round(C.L/(nc*bw)));k=max(1,round((y1-b0)/(nr*fh)));cc=osc(c,1.0) if TIPO[tp][6]!=4 else (190,120,90)
    for i in range(m):
        for j in range(k):C.r4(C.L*i/m,C.L*(i+1)/m,b0+(y1-b0)*j/k,b0+(y1-b0)*(j+1)/k,t,cc)
def techo(p,y1,rc):
    X=G[sec,lod]
    for s in cdt(p).geoms:
        a,b,f=orient(s).exterior.coords[:3];uv=[((1+.1+.8*((k[0]*.31)%1))/8,(5+.1+.8*((k[1]*.31)%1))/8) for k in(a,b,f)];pt=[(k[0],y1,k[1]) for k in(f,b,a)];X[0].append((*pt,pt[2]));X[1].append((*uv,uv[2]));X[2].append((rc,)*4)
def tramos(co,i,y1,bajo):
    # parte cada pared según la altura del vecino a lo largo de ella: si el vecino está retirado, el frente de la medianera queda a la vista
    for a,b in zip(co,co[1:]):
        L=np.hypot(a[0]-b[0],a[1]-b[1])
        if L<.25:continue
        C=Cara(a,b);n=max(1,int(np.ceil(L/.6)));V=[]
        for k in range(n):
            m=C.p(L*(k+.5)/n,0,.45);v=max([W[I[j]][1] for j in tr.query(Point(m[0],m[2]),predicate='within') if I[j]!=i],default=-99)
            V.append(99. if v>=y1-.15 else v if v>bajo+.3 else -99.)
        k0=0;R=[]
        for k in range(1,n+1):
            if k==n or abs(V[k]-V[k0])>.3:R.append([k0,k,V[k0]]);k0=k
        # un tramo suelto de una sola muestra se suma al vecino más bajo, así no quedan rendijas
        k=0
        while len(R)>1 and k<len(R):
            if R[k][1]-R[k][0]==1 and L/n<.7:
                o=[j for j in(k-1,k+1) if 0<=j<len(R)];j=min(o,key=lambda j:R[j][2]);R[j][2]=min(R[j][2],R[k][2]);R[j][0]=min(R[j][0],R[k][0]);R[j][1]=max(R[j][1],R[k][1]);R.pop(k);k=0
            else:k+=1
        for k0,k1,v in R:
            f=lambda t:(a[0]+(b[0]-a[0])*t/n,a[1]+(b[1]-a[1])*t/n);TR[0]+=len(R)>1;yield f(k0),f(k1),v
TR=[0]
