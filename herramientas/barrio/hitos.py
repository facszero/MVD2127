# Emblemáticos de Ciudad Vieja: volúmenes con las alturas del MDS oficial (IDE, 10 cm) y rasgos tomados de fotos
# de la Guía arquitectónica y urbanística de Montevideo. Se ejecuta dentro de gen.py (usa q, Cara, rev, techo...).
from shapely.geometry import box as _box
from shapely.affinity import rotate as _rot
VID=(255,)*3
def pared(C,x0,x1,ya,yb,t,c,n=0):
    if yb-ya<.03 or x1-x0<.03:return
    if t in(1,3,4,63):
        m=max(1,round((x1-x0)/3.4));k=max(1,round((yb-ya)/3.4))
        for i in range(m):
            for j in range(k):C.r4(x0+(x1-x0)*i/m,x0+(x1-x0)*(i+1)/m,ya+(yb-ya)*j/k,ya+(yb-ya)*(j+1)/k,t,c,n)
    else:C.r4(x0,x1,ya,yb,t,c,n)
def arco(C,x,ya,yi,r,t,col,n=.05,forma='a',aro=None,ra=.2,N=None):
    N=N or (8 if lod==0 else 4);f=(lambda d:np.sqrt(max(0,r*r-d*d))) if forma=='a' else (lambda d:np.sqrt(max(0,4*r*r-(r+abs(d))**2)))
    H=yi+f(0)-ya;C.r4(x-r,x+r,ya,yi,t,col,n,v=(0,(yi-ya)/H))
    X=[-r*np.cos(np.pi*k/N) for k in range(N+1)]
    for a,b in zip(X,X[1:]):
        k,rr=t%8,t//8;q(C.p(x+a,yi,n),C.p(x+b,yi,n),C.p(x+b,yi+f(b),n),C.p(x+a,yi+f(a),n),t,col,u=((a+r)/(2*r),(b+r)/(2*r)),v=((yi-ya)/H,((yi-ya)+max(f(a),f(b)))/H))
    if aro and lod==0:
        s=(r+ra)/r
        for a,b in zip(X,X[1:]):q(C.p(x+a,yi+f(a),n+.07),C.p(x+b,yi+f(b),n+.07),C.p(x+b*s,yi+f(b)*s,n+.07),C.p(x+a*s,yi+f(a)*s,n+.07),2,aro)
        for s_ in(-1,1):x0,x1=sorted((x+s_*r,x+s_*(r+ra)));C.r4(x0,x1,ya,yi,2,aro,n+.07)
def fronton(C,x0,x1,y,h,n1,n0,c,ct=None,tt=41,curvo=False):
    xm=(x0+x1)/2;N=(10 if lod==0 else 4) if curvo else 2;P_=[(x0+(x1-x0)*k/N,y+h*(np.sin(np.pi*k/N) if curvo else 1-abs(2*k/N-1))) for k in range(N+1)]
    for (a,ya),(b,yb) in zip(P_,P_[1:]):
        q(C.p(a,y,n1),C.p(b,y,n1),C.p(b,yb,n1),C.p(a,ya,n1),2,c);q(C.p(a,ya,n1),C.p(b,yb,n1),C.p(b,yb,n0),C.p(a,ya,n0),tt,ct or osc(c,1.05));q(C.p(b,y,n0),C.p(a,y,n0),C.p(a,ya,n0),C.p(b,yb,n0),2,osc(c,.85))
    if lod==0:
        for (a,ya),(b,yb) in zip(P_,P_[1:]):q(C.p(a,ya-.35,n1+.14),C.p(b,yb-.35,n1+.14),C.p(b,yb+.08,n1+.14),C.p(a,ya+.08,n1+.14),2,osc(c,1.12))
    q(C.p(x0,y,n0),C.p(x1,y,n0),C.p(x1,y,n1),C.p(x0,y,n1),2,osc(c,.75))
def fm(C,y0,yr,y1,S,med=False):
    L=C.L;c=S['c'];cl=S.get('cl',osc(c,1.12));det=lod==0;Pi=S['pisos'];tot=sum(a[0] for a in Pi);H=y1-yr;ym=yr;Y=[yr]
    for a in Pi:ym+=H*a[0]/tot;Y.append(ym)
    n=max(1,round(L/S.get('mod',3.4))) if L>1.3 else 0;b=L/n if n else L
    if med:
        pared(C,0,L,y0,y1,S.get('tm',2),osc(c,.85));return Y,n,b
    for k,a in enumerate(Pi):
        _,kd,w,(f0,f1)=a[:4];o_=a[4] if len(a)>4 else {};ya,yb=Y[k],Y[k+1];h=yb-ya;pared(C,0,L,y0 if k==0 else ya,yb,o_.get('t',2),o_.get('c',c))
        if not kd or not n:continue
        w=min(w,b*.84);tv=o_.get('v',20);A=ya+h*f0;B=ya+h*f1;par=o_.get('par',1)
        for i in range(n):
            if S.get('salta') and S['salta'](C,b*(i+.5),k):continue
            for j in range(par):
                x=b*(i+.5)+(j-(par-1)/2)*w*1.25;t_=tv+(int(rn.random()<.35) if tv in(8,10,12,14,16,18,20,22,50,52) else 0);col=o_.get('cv',VID)
                if kd in'ao':
                    r=w/2;yi=B-(r if kd=='a' else r*1.73)
                    if yi<A:yi=A+.1
                    arco(C,x,A,yi,r,t_,col,forma=kd,aro=cl)
                else:
                    C.r4(x-w/2,x+w/2,A,B,t_,col,.05)
                    if det and o_.get('marco',1):C.caja(x-w/2-.15,x+w/2+.15,B,B+.2,.15,cl,lados=0);C.r4(x-w/2-.15,x-w/2,A,B,2,cl,.08);C.r4(x+w/2,x+w/2+.15,A,B,2,cl,.08)
                    if det and o_.get('fr'):q(C.p(x-w/2-.3,B+.2,.17),C.p(x+w/2+.3,B+.2,.17),C.p(x+.02,B+.65,.17),C.p(x-.02,B+.65,.17),2,cl)
                if det and o_.get('bal'):
                    v=S.get('tb',48);C.caja(x-w/2-.3,x+w/2+.3,ya-.12,ya+.06,.7,cl);C.r4(x-w/2-.28,x+w/2+.28,ya+.06,ya+1.0,v,VID if v==7 else (235,)*3,.66)
                elif det and o_.get('alf',1) and kd=='r' and h*f0>.5:C.caja(x-w/2-.2,x+w/2+.2,A-.16,A,.16,cl,lados=0)
                if det and o_.get('toldo') is not None and k==0:q(C.p(x-w/2-.2,B-.5,1.5),C.p(x+w/2+.2,B-.5,1.5),C.p(x+w/2+.2,B+.25,.08),C.p(x-w/2-.2,B+.25,.08),2,o_['toldo'])
        if det and o_.get('corr'):C.caja(.1,L-.1,ya-.14,ya+.06,1.0,cl);C.r4(.1,L-.1,ya+.06,ya+1.05,o_['corr'],VID,.97) if L<4 else [C.r4(.1+(L-.2)*i/m,.1+(L-.2)*(i+1)/m,ya+.06,ya+1.05,o_['corr'],VID,.97) for m in[max(1,round(L/2.4))] for i in range(m)]
        if S.get('faja',1) and k<len(Pi)-1 and det:C.caja(0,L,yb-.3,yb-.04,S.get('fp',.2),cl,lados=0)
    if 'pil' in S and n:
        k0,k1,wp,np_,tp_=S['pil'];e_=S.get('sube',0)
        for i in range(n+1):
            x=min(max(b*i,wp/2),L-wp/2);cc=S.get('cp',cl)
            if det:C.caja(x-wp/2,x+wp/2,Y[k0],Y[k1]-.3+e_,np_,cc,tp_,abajo=0)
            else:C.r4(x-wp/2,x+wp/2,Y[k0],Y[k1]-.3+e_,tp_,cc,np_)
    if 'colum' in S and n and L>S.get('cmin',8):
        k0,k1,r=S['colum']
        for i in range(n):
            for s_ in S.get('pares',(0,)):columna(C,b*i+s_ if i or not s_<0 else abs(s_),Y[k0]+r,Y[k1]-r*1.6,r,S.get('cp',cl),S.get('cn',.12),5 if det else 3)
    if S.get('corn'):
        pr=S['corn'];C.caja(-pr*.15,L+pr*.15,y1-.55,y1-.08,pr,cl)
        if det:C.caja(0,L,y1-.85,y1-.55,pr*.5,cl,lados=0)
    rem=S.get('rem')
    if rem=='bal':
        for m in[max(1,round(L/2.2))]:
            for i in range(m):C.r4(L*i/m,L*(i+1)/m,y1,y1+1.05,7,VID,-.05)
        if det and L>3:
            for x in(.25,L-.25):C.caja(x-.25,x+.25,y1,y1+1.3,.1,cl,n0=-.4)
    elif rem=='alm':
        m=max(1,round(L/1.5));C.r4(0,L,y1,y1+.45,2,c)
        for i in range(m):C.caja(L*(i+.2)/m,L*(i+.8)/m,y1+.45,y1+1.15,.05,c,n0=-.3,abajo=0)
    elif rem:pretil(C,y1,c,float(rem),False,'B')
    return Y,n,b
def lados(p,i,y1):
    co=list(p.exterior.coords)
    for a,b in zip(co,co[1:]):
        if np.hypot(a[0]-b[0],a[1]-b[1])<.2:continue
        C=Cara(a,b);m=C.p(C.L/2,0,.45);pm=Point(m[0],m[2]);v=max([W[I[j]][1] for j in tr.query(pm,predicate='within') if cuer[I[j]][0]!=cuer[i][0]],default=-99);yield C,v
def ref(p):
    return float(np.median([suelo(*Point(k).coords[0]) for k in p.exterior.coords]))
def cuerpo(p,i,y1,S,yr=None,rc=(150,142,134),tapa=True,hu=()):
    yr=ref(p) if yr is None else yr;y0=min(suelo(*k) for k in p.exterior.coords)-.5;Z=[]
    for C,v in lados(p,i,y1):
        if v>y1-.2:continue
        if v>-90:fm(C,max(y0,v),yr,y1,S,med=True)
        else:fm(C,y0,yr,y1,S);Z.append(C)
    pp=p
    for h in hu:
        pp=pp.difference(h[0]);y_=h[1];ho=orient(h[0],-1)
        for a,b in zip(ho.exterior.coords,ho.exterior.coords[1:]):
            C=Cara(a,b);m=max(1,round(C.L/9))
            for k in range(m):C.r4(C.L*k/m,C.L*(k+1)/m,y_,y1,24,osc(S['c'],.95))
        techo(h[0],y_,(120,112,104))
    if tapa:techo(pp if pp.geom_type=='Polygon' else pp.convex_hull,y1,rc)
    Z.sort(key=lambda C:-C.L);return Z,yr
def bloque(p,y0,y1,S,rc=(150,142,134),med=False):
    if p.is_empty:return
    if p.geom_type!='Polygon':p=max(p.geoms,key=lambda k:k.area)
    p=orient(p.simplify(.15))
    for a,b in zip(p.exterior.coords,p.exterior.coords[1:]):
        if np.hypot(a[0]-b[0],a[1]-b[1])>.15:fm(Cara(a,b),y0,y0,y1,S,med)
    techo(p,y1,rc)
def rect(C,x0,x1,n0,n1):return Polygon([C.p(x,0,n)[::2] for x,n in((x0,n0),(x1,n0),(x1,n1),(x0,n1))])
def reg(x,z,r,N=8,a=.3927):return Polygon([(x+r*np.cos(a+2*np.pi*k/N),z+r*np.sin(a+2*np.pi*k/N)) for k in range(N)])
def hacia(Z,dx,dz):return max(Z,key=lambda C:C.L*(max(0,(C.n[0]*dx+C.n[1]*dz)/np.hypot(dx,dz))-.55))
def liso(c,t=2,**k):return dict(c=c,pisos=[(1,None,0,(0,1),{'t':t})],**k)
def dosaguas(C,x0,x1,n0,n1,ya,yc,col,t=41,cur=False): # techo con cumbrera perpendicular a la cara C
    N=6 if cur else 2;xs=[x0+(x1-x0)*k/N for k in range(N+1)];ys_=[ya+(yc-ya)*(np.sin(np.pi*k/N) if cur else 1-abs(2*k/N-1)) for k in range(N+1)];m=max(1,round(abs(n1-n0)/12))
    for a,b,u,v in zip(xs,xs[1:],ys_,ys_[1:]):
        for j in range(m):
            A,B=n0+(n1-n0)*j/m,n0+(n1-n0)*(j+1)/m;q(C.p(a,u,A),C.p(b,v,A),C.p(b,v,B),C.p(a,u,B),t,osc(col,1.08 if a<(x0+x1)/2-.01 else .86))
        q(C.p(a,ya,n0),C.p(b,ya,n0),C.p(b,v,n0),C.p(a,u,n0),2,osc(col,.8));q(C.p(b,ya,n1),C.p(a,ya,n1),C.p(a,u,n1),C.p(b,v,n1),2,osc(col,.8))
def talud(p,y0,y1,d,c,t=59,buh=0,cb=None):
    p=orient(p.simplify(.4));V=[np.array(k) for k in p.exterior.coords[:-1]];n=len(V);O=[]
    for k in range(n):
        a=V[k]-V[k-1];b=V[(k+1)%n]-V[k];a=a/np.hypot(*a);b=b/np.hypot(*b);na,nb=np.array([-a[1],a[0]]),np.array([-b[1],b[0]]);m=na+nb;O.append(V[k]+m*d/max(.35,(1+na@nb)))
    if Polygon(O).area>p.area:O=[2*v-o_ for v,o_ in zip(V,O)]
    for k in range(n):
        A,B,Ao,Bo=V[k],V[(k+1)%n],O[k],O[(k+1)%n];L=np.hypot(*(B-A));m=max(1,round(L/3.6))
        for j in range(m):
            f=lambda P0,P1,s:P0+(P1-P0)*s;a0,a1,o0,o1=f(B,A,j/m),f(B,A,(j+1)/m),f(Bo,Ao,j/m),f(Bo,Ao,(j+1)/m);q((a0[0],y0,a0[1]),(a1[0],y0,a1[1]),(o1[0],y1,o1[1]),(o0[0],y1,o0[1]),t,c)
        if buh and L>3:
            C=Cara(tuple(A),tuple(B));m=max(1,round(L/buh))
            for j in range(m):
                x=L*(j+.5)/m;hb=(y1-y0)*.72;C.caja(x-.75,x+.75,y0+.2,y0+hb,-.15,cb,n0=-d);C.r4(x-.5,x+.5,y0+.45,y0+hb-.25,20,VID,-.1)
    techo(orient(Polygon(O)),y1,(120,116,112))
def torrecilla(x,z,y,r,niv,c,ct,N=8,t=20,al=None): # niveles [(altura, factor de radio)] con huecos
    for h,f in niv:
        P_=reg(x,z,r*f,N);S=dict(c=c,mod=2.2,pisos=[(1,'a',r*f*.42,(.16,.82),{'v':t})],corn=.28);bloque(P_,y,y+h,S);y+=h
    return y
H_={}
def hito(g):
    def d_(f):H_[g]=f;return f
    return d_
# ---------- los grandes
@hito(185781251)
def brou(p,i,e):
    c=hx('c9c4b6');cl=hx('dcd8ca');S=dict(c=c,cl=cl,mod=4.7,tm=1,pisos=[(5.2,'r',1.7,(.36,.74),{'t':1,'c':osc(c,.9),'marco':0}),(12.6,'r',2.5,(.06,.9),{'t':1,'c':osc(c,.82),'v':12}),(3.6,'r',1.5,(.3,.75),{'v':20})],colum=(1,2,.85),cn=.55,cmin=22,cp=cl,corn=1.25,rem='1.2',fp=.7)
    Z,yr=cuerpo(p.simplify(.35),i,13.6,S,yr=-9.6,rc=(170,164,152))
    S2=dict(c=c,cl=cl,mod=5,pisos=[(1,'r',1.7,(.3,.75),{'t':1,'v':20})],corn=.5,rem='.9');S3=dict(S2,pisos=[(1,'r',1.6,(.2,.42),{'t':1,'v':20}),(1,'r',1.6,(.3,.7),{'t':1,'v':20})])
    q1=orient(p.buffer(-4.6).buffer(0));C=hacia(Z,.35,1);L=C.L;bloque(q1,13.6,21.4,S2)
    prof=max(np.hypot(*(np.array(a)-C.o)) for a in p.exterior.coords);bl=q1.buffer(-1.2).intersection(rect(C,-30,L+30,-19,-120));bloque(bl,21.4,29.4,S2)
    xa=L/2;ho=[C.p(xa,0,0)] # nave de cobre a dos aguas
    w=14.5;n0,n1=-15.5,-73;S4=dict(c=c,mod=6,pisos=[(1,'r',2.6,(.2,.8),{'t':1})]);bloque(rect(C,xa-w,xa+w,n0,n1),21.4,31,S4)
    m=2 if lod else 5
    dosaguas(C,xa-w-.4,xa+w+.4,n0+.3,n1-.3,31,37.2,hx('8ccbae'),5)
@hito(185609368)
def aduana(p,i,e):
    c=hx('c8c4b8');S=dict(c=c,cl=hx('d9d6cb'),mod=4.1,faja=0,pisos=[(5.5,'r',1.9,(.12,.8),{'marco':0,'t':1,'c':osc(c,.9)}),(14,'r',1.5,(.05,.95),{'v':16,'marco':0}),(8,'r',1.5,(.06,.72),{'v':20,'marco':0})],pil=(0,3,1.25,.75,2),sube=1.3,corn=.3,rem='.8')
    pt=lambda *k:orient(Polygon(k));hu=[(pt((-1251,-222),(-1232,-229),(-1211.5,-173),(-1231,-166)),-5),(pt((-1217,-238),(-1199,-244),(-1179,-187),(-1197,-180.5)),-5)]
    Z,yr=cuerpo(p,i,11.2,S,rc=(150,146,138),hu=hu)
    for dx,dz in((.37,1),(-.37,-1)): # coronamiento ondulado al medio de las fachadas largas
        C=hacia(Z,dx,dz);m=C.L/2+(0 if dz>0 else 0);
        for w,h in((11,2.6),(8.2,4.6)):C.caja(m-w,m+w,11.2,11.2+h,.55+w*.0,c,n0=-9)
        fronton(C,m-5.6,m+5.6,15.8,3.6,.6,-8,c,curvo=True)
        for k in range(-4,5):C.caja(m+k*2-.35,m+k*2+.35,yr+5,15.6-abs(k)*.3,1.05,osc(c,1.1),abajo=0)
        for s_ in(-1,1): # frontones curvos menores hacia las esquinas
            xx=m+s_*C.L*.33;C.caja(xx-5,xx+5,11.2,12.6,.5,c,n0=-3);fronton(C,xx-4.2,xx+4.2,12.6,2.6,.55,-3,c,curvo=True)
    x,z=-1248,-190.5;T=lambda w,v=16:dict(c=c,cl=hx('dedbd0'),mod=2.4,faja=0,pisos=[(1,'r',w,(.06,.88),{'v':v,'marco':0})],pil=(0,1,.7,.5,2),sube=.9,corn=.3)
    bloque(_rot(_box(x-8,z-8,x+8,z+8),-21),11.2,16.5,T(1.2));bloque(reg(x,z,7.4),16.5,31,T(1.25));bloque(reg(x,z,6.5),31,38.5,T(1.2));bloque(reg(x,z,5.4),38.5,43.5,T(1.1,20))
    N=12 if lod==0 else 6;rev(x,z,[(4.6,43.5),(4.7,45.2),(4.4,47.6),(3.7,49.9),(2.4,51.8),(.9,52.9),(.05,53.4)],(215,232,240),N,58)
    for y in(45.2,47.6,49.9):r=np.interp(y,[45.2,47.6,49.9],[4.75,4.45,3.75]);rev(x,z,[(r+.08,y-.12),(r+.08,y+.12)],hx('d9d6cb'),N)
    rev(x,z,[(.12,53.2),(.05,58)],hx('8f8f8a'),4)
@hito(185680921)
def mercado(p,i,e):
    c=hx('f0ece2');cl=hx('fbf8f0');yr=-17.2;S=dict(c=c,cl=cl,mod=6.6,pisos=[(5.4,'a',3.7,(.0,.93),{'v':50}),(1.8,None,0,(0,1))],pil=(0,2,.7,.25,2),corn=.4,rem='.7',faja=0)
    ce=lambda C:C.L/2;S['salta']=lambda C,x,k:C.L>25 and abs(x-ce(C))<8.2
    Z,yr=cuerpo(p,i,-10,S,yr=yr,rc=(186,182,172))
    for C in Z:
        if C.L<25:continue
        m=ce(C);r=5.2;C.caja(m-8,m+8,yr-1,-9.2,.7,c);C.caja(m-7,m+7,-9.2,-7.2,.7,c,n0=-1.2)
        fronton(C,m-8,m+8,-9.2,4.6,.75,-6,c,(150,150,146))
        arco(C,m,yr-.2,-12.4,r,20,(200,215,215),.78,aro=cl,ra=.55,N=14 if lod==0 else 6)
        if lod==0: # reja de hierro negro del gran arco
            for k in range(1,8):a=np.pi*k/8;q(*[C.p(m+x,y,.86) for x,y in((np.cos(a)*1.6-.05*np.sin(a),-12.4+np.sin(a)*1.6),(np.cos(a)*1.6+.05*np.sin(a),-12.4+np.sin(a)*1.6),(np.cos(a)*r+.05*np.sin(a),-12.4+np.sin(a)*r),(np.cos(a)*r-.05*np.sin(a),-12.4+np.sin(a)*r))],2,(36,40,40))
            for y in(-12.4,-15):C.caja(m-r,m+r,y-.09,y+.09,.9,(36,40,40),n0=.8)
            for x in(-3.4,-1.3,1.3,3.4):C.caja(m+x-.07,m+x+.07,yr-.2,-12.4,.88,(36,40,40),n0=.8)
            C.r4(m-3.6,m+3.6,-9.0,-8.1,2,(40,44,44),.9)
    C=hacia(Z,-.35,-1);L=C.L;n0,n1=-7,-73 # techos de hierro: dientes a lo largo y linterna central
    for k in range(5):
        a=L*(.14+.146*k);b=a+L*.14;dosaguas(C,a,b,n0,n1,-9.6,-6.9,hx('a3a49f'),5)
    P0=rect(C,L*.5-11.5,L*.5+8.5,-25,-55);bloque(P0,-9.5,-4.2,dict(c=hx('8b9294'),mod=3,pisos=[(1,'r',2.6,(.25,.9),{'v':58,'marco':0})]),rc=(120,126,128))
    talud(P0,-4.2,-.4,6.3,hx('97a0a3'),5);P1=P0.buffer(-6.8,join_style=2);bloque(P1,-.6,1.0,dict(c=hx('8b9294'),mod=2,pisos=[(1,'r',1.7,(.1,.9),{'v':58,'marco':0})]));talud(P1,1.0,2.4,2.2,hx('7f888b'),5)
    x,z=-1151.5,-86;y=suelo(x,z);hi=hx('3f6f68');pi=hx('b98f84') # fuente de hierro
    rev(x,z,[(3.1,y-.2),(3.1,y+.28),(2.4,y+.28),(2.4,y+.62),(1.7,y+.62),(1.7,y+1.0),(.05,y+1.02)],pi,14 if lod==0 else 8)
    rev(x,z,[(.3,y+1),(.22,y+2),(.95,y+2.5),(.9,y+2.62),(.1,y+2.6)],hi,8)
    for k in range(4):
        a=np.pi/4+k*np.pi/2;rev(x+1.2*np.cos(a),z+1.2*np.sin(a),[(.13,y+1),(.09,y+3.6),(.16,y+3.8)],hi,5)
        if lod==0:C=Cara((x+1.2*np.cos(a),z+1.2*np.sin(a)),(x+1.2*np.cos(a+np.pi/2),z+1.2*np.sin(a+np.pi/2)));C.r4(0,C.L,y+3.7,y+4.3,2,hi)
    rev(x,z,[(1.45,y+4.25),(1.2,y+4.75),(.45,y+5.3),(.12,y+5.9),(.03,y+6.6)],hi,8)
@hito(185781322)
def sanfrancisco(p,i,e):
    c=hx('d3c7ad');cl=hx('e2d8c0');yr=ref(p);S=dict(c=c,cl=cl,mod=5.4,pisos=[(7,'a',2.1,(.2,.86),{'t':1}),(7,'a',1.7,(.12,.8),{})],pil=(0,2,.6,.3,2),corn=.5,rem='.8');Z,yr=cuerpo(p,i,8.6,S)
    C=hacia(Z,-.35,-1);x,z=-953.5,-33;sx=(x-C.o[0])*C.r[0]+(z-C.o[1])*C.r[1] # la torre está al frente, sobre Cerrito
    n2=dict(c=c,mod=6,pisos=[(1,'a',1.8,(.15,.85),{'v':20})],corn=.4);bloque(rect(C,sx-6,sx+6,-.4,-66*.72),8.6,15,n2);dosaguas(C,sx-6.2,sx+6.2,-.4,-48,15,17.6,hx('8f8872'),46)
    b=rect(C,sx-18,sx+16,-36,-47);bloque(b,8.6,15,n2);D=Cara(C.p(sx+16,0,-47)[::2],C.p(sx+16,0,-36)[::2]);
    if D.n[0]*C.r[0]+D.n[1]*C.r[1]<0:D=Cara(C.p(sx+16,0,-36)[::2],C.p(sx+16,0,-47)[::2])
    dosaguas(D,-.2,D.L+.2,.1,-34,15,17.4,hx('8f8872'),46)
    a=C.p(sx,0,-50);rev(a[0],a[2],[(6.4,8.6),(6.4,14.6),(6.9,14.8),(2.2,18.4),(.05,19)],hx('b9ae94'),8)
    fronton(C,sx-6.4,sx+6.4,15.2,3.2,.2,-4,c);arco(C,sx,yr,yr+4.6,1.9,46,hx('6b4630'),.14,aro=cl,ra=.5)
    for s_ in(-1,1):C.caja(sx+s_*5.6-.5,sx+s_*5.6+.5,yr,15.2,.5,cl);C.caja(sx+s_*5.6-.4,sx+s_*5.6+.4,15.2,17.4,.45,cl,n0=-.4)
    y=17.0;bloque(_rot(_box(x-4.3,z-4.3,x+4.3,z+4.3),-21),8.6,20.2,dict(c=c,cl=cl,mod=8,pisos=[(1,'a',1.8,(.62,.92),{})],corn=.45,rem='.8'))
    y=torrecilla(x,z,20.2,4.1,[(5.2,1),(4.6,.86),(4.0,.72)],c,None);rev(x,z,[(2.75,y),(2.75,y+.5),(2.1,y+.6),(.5,y+9.4),(.62,y+9.7),(.2,y+10.2),(.05,y+11.6)],c,8,1)
    if lod==0:
        for k in range(8):
            t_=k*np.pi/4;rr=1.72
            for yy,s_ in((y+2.2,.28),(y+4.6,.22),(y+6.6,.17)):rr=2.1-1.6*(yy-y-.6)/8.8;A,B=[(x+rr*1.03*np.cos(t_+u),z+rr*1.03*np.sin(t_+u)) for u in(.12,-.12)];q((B[0],yy-.4,B[1]),(A[0],yy-.4,A[1]),(A[0],yy+.4,A[1]),(B[0],yy+.4,B[1]),2,(48,46,44));q((A[0],yy-.4,A[1]),(B[0],yy-.4,B[1]),(B[0],yy+.4,B[1]),(A[0],yy+.4,A[1]),2,(48,46,44))
@hito(185801003)
def templo(p,i,e):
    c=hx('ece4d0');te_=hx('a8604a');A=[(-460,302),(-458.4,343.6),(-444.4,343.1),(-446,301.5)];cp=orient(Polygon(A));an=p.difference(cp.buffer(.3,join_style=2));yr=min(suelo(*k) for k in A)+.1
    bloque(an if an.geom_type=='Polygon' else max(an.geoms,key=lambda k:k.area),yr-.6,-2.3,dict(c=hx('e4dcc8'),mod=4,pisos=[(1,'r',1.4,(.3,.62),{}),(1,'r',1.4,(.2,.62),{})],corn=.25))
    C=next(k for k,_ in lados(cp,i,0) if k.n[1]>.9);L=C.L;yc=4.4;fd=5.2;pf=yr+1.9;S=dict(c=c,cl=hx('f6f0e0'),mod=5.1,tm=2,pisos=[(3.0,None,0,(0,1),{'c':osc(c,.86)}),(9.4,'a',1.7,(.12,.78),{'v':20})],pil=(1,2,.8,.28,2),corn=.55)
    bloque(rect(C,0,L,-fd,-41.5),yr-.6,yc,S);F=Cara(C.p(L,0,-fd)[::2],C.p(0,0,-fd)[::2])
    if F.n[1]<0:F=Cara(C.p(0,0,-fd)[::2],C.p(L,0,-fd)[::2])
    F.r4(L/2-1.3,L/2+1.3,pf,pf+5.2,46,hx('6b4630'),.32);F.caja(L/2-1.7,L/2+1.7,pf+5.2,pf+5.7,.5,te_)
    C.caja(0,L,yr-.6,pf,0,te_,n0=-fd)
    for k in range(6 if lod==0 else 3):K=6 if lod==0 else 3;C.caja(L*.02,L*.98,yr-.6,pf-(pf-yr)*(k+1)/(K+1),.42*(k+1)*6/K,osc(te_,.95+.03*k),n0=.42*k*6/K)
    for k in range(4):xx=L*(.085+.83*k/3);a=C.p(xx,0,-.95);rev(a[0],a[2],[(.95,pf),(.95,pf+.35),(.74,pf+.5),(.6,yc-2.4),(.62,yc-2.3),(.98,yc-1.7),(.98,yc-1.45)],te_,10 if lod==0 else 6)
    C.caja(0,L,yc-1.45,yc,.05,osc(te_,1.05),n0=-fd);C.caja(-.4,L+.4,yc-.3,yc+.05,.55,osc(te_,1.12),n0=-fd)
    fronton(C,-.4,L+.4,yc+.05,2.6,.45,-fd,te_,hx('9c5a48'));dosaguas(C,.5,L-.5,-fd,-41.3,yc,6.7,hx('a5654c'),46);B=Cara(C.o if 0 else C.p(0,0,-41.5)[::2],C.p(L,0,-41.5)[::2])
    if B.n[1]>0:B=Cara(C.p(L,0,-41.5)[::2],C.p(0,0,-41.5)[::2])
    fronton(B,0,L,yc,2.7,.3,-1.2,c)
@hito(185611453)
def taranco(p,i,e):
    c=hx('cdc6b4');cl=hx('ded8c8');yr=ref(p);R_=p.intersection(_box(-871,20,-840,38.6));M=orient(p.difference(R_.buffer(.05)).buffer(0));M=M if M.geom_type=='Polygon' else max(M.geoms,key=lambda k:k.area)
    S=dict(c=c,cl=cl,tb=7,mod=3.7,pisos=[(6.3,'r',1.5,(.12,.76),{'t':1,'v':12}),(5.6,'r',1.45,(.05,.7),{'v':12,'fr':1,'bal':1}),(.9,None,0,(0,1))],pil=(1,2,.42,.2,2),corn=.7,rem='bal')
    Z,_=cuerpo(orient(M.simplify(.2)),i,8.6,S,yr=yr,rc=(150,160,172));Sr=dict(c=c,cl=cl,mod=3.5,pisos=[(1,'a',2.3,(.02,.8),{'t':1,'v':20})],pil=(0,1,.6,.3,1),corn=.75,rem='bal');rr=orient(R_.simplify(.05))
    # rotonda de arcos en 25 de Mayo y 1.º de Mayo
    cc=Point(-863.3,37);cu_=orient(Polygon([(-871,38.6)]+[k for k in [(-871+.0,33.4)]]+[(-863.3+8.2*np.cos(t),37+8.2*np.sin(t)) for t in np.linspace(-2.2,.12,6)]).buffer(0));cu_=orient(cu_.intersection(p.buffer(.4)).simplify(.1));bloque(cu_,yr-.8,3.7,Sr,rc=(196,186,164))
    bloque(_box(-869.6,39.4,-862.6,46.2),8.6,10.2,liso(c,corn=.3))
    for x,z in[(-869+dx*5.8,40+dz*5.6) for dx,dz in((0,0),(1,0),(0,1),(1,1),(.35,0),(.65,0),(.35,1),(.65,1),(0,.5),(1,.5))]:rev(x,z,[(.34,10.2),(.28,10.5),(.25,13.0),(.38,13.2)],cl,6)
    cubo(-866.1,42.8,0,3.2,3.0,10.2,13.2,20,VID);cubo(-866.1,42.8,0,7,6.8,13.2,13.8,2,cl);talud(_box(-869.4,39.6,-862.8,46),13.8,15.1,2.6,hx('8d96a0'),46)
@hito(185774421)
def correo(p,i,e):
    c=hx('e6decb');cl=hx('f2ecdc');S=dict(c=c,cl=cl,mod=3.9,pisos=[(5.6,'r',2.6,(.04,.76),{'t':1,'c':osc(c,.8),'v':20}),(4.4,'r',2.3,(.16,.8),{'v':14}),(4.4,'r',2.3,(.16,.8),{'v':14}),(4.2,'r',2.3,(.16,.74),{'v':14})],pil=(1,4,.7,.22,2),corn=.55,rem='.8')
    Z,yr=cuerpo(p,i,16.2,S);x,z=-611.0,222.4;a=-21 # corrida 3,6 m hacia adentro: la pista pasa a su altura
    B=lambda r:_rot(_box(x-r,z-r,x+r,z+r),a)
    bloque(B(4.9),16.2,22.5,liso(c,corn=.35,rem='.6'));bloque(B(3.9),22.5,42.5,dict(c=c,cl=cl,mod=9,faja=0,pisos=[(13,'r',1.5,(.1,.92),{'v':0,'cv':osc(c,.86),'marco':1,'alf':0}),(7,None,0,(0,1))],corn=.4))
    for C in[Cara(u,v) for u,v in zip(orient(B(3.9)).exterior.coords,orient(B(3.9)).exterior.coords[1:])]: # reloj
        N=12 if lod==0 else 8
        for r,cc,n in((1.45,cl,.1),(1.2,(250,246,230),.14)):
            for k in range(N):f=2*np.pi*k/N;g_=2*np.pi*(k+1)/N;o_=C.p(C.L/2,39.6,n);q(o_,C.p(C.L/2+r*np.cos(f),39.6+r*np.sin(f),n),C.p(C.L/2+r*np.cos(g_),39.6+r*np.sin(g_),n),o_,29 if r<1.3 else 2,cc)
        C.r4(C.L/2-.06,C.L/2+.06,39.6,40.6,2,(40,40,40),.18);C.r4(C.L/2,C.L/2+.7,39.54,39.68,2,(40,40,40),.18)
    bloque(B(3.4),42.5,47.6,dict(c=c,cl=cl,mod=9,pisos=[(1,'a',3.1,(.06,.8),{'v':2,'cv':(60,64,70)})],corn=.55));zz=[(4.9,47.6),(3.6,48.8),(2.6,50.6),(1.7,53)]
    for (r0,ya),(r1,yb) in zip(zz,zz[1:]):
        P0,P1=[orient(B(r/1.18)).exterior.coords for r in(r0,r1)]
        for k in range(4):A,B_,D,E_=P0[k+1],P0[k],P1[k],P1[k+1];q((A[0],ya,A[1]),(B_[0],ya,B_[1]),(D[0],yb,D[1]),(E_[0],yb,E_[1]),46,hx('a9b6bd'))
    bloque(B(1.2),53,55.6,dict(c=c,mod=9,pisos=[(1,'a',1.0,(.1,.85),{'v':2,'cv':(60,64,70)})],corn=.2));rev(x,z,[(1.2,55.6),(.1,57)],hx('a9b6bd'),6)
    rev(-605,209,[(7,16.2),(6.8,17.6),(4.2,20),(1.5,21),(.05,21.2)],(225,238,240),8,58)
@hito(185598322)
def ferrando(p,i,e):
    c=hx('f2efe6');S=dict(c=c,cl=hx('fcfaf4'),mod=4.2,pisos=[(5,'r',3.5,(.03,.9),{'v':20,'marco':0}),(4,'r',3.5,(.03,.93),{'v':20,'marco':0}),(4,'r',3.5,(.03,.93),{'v':20,'marco':0}),(4.6,'r',.95,(.2,.72),{'v':14,'par':3}),(5.6,'a',2.6,(.08,.82),{'v':20}),(1.2,None,0,(0,1))],pil=(0,3,.45,.25,2),corn=.7,rem='bal')
    Z,yr=cuerpo(p,i,26,S);C=hacia(Z,0,1);bloque(rect(C,1,C.L-1,-12,-24),26,29,liso(c));x,z=-256.7,.8
    y=torrecilla(x,z,26,1.9,[(3.4,1)],c,None);rev(x,z,[(2.1,y),(1.75,y+.7),(1.1,y+1.9),(.4,y+2.6),(.3,y+3.1),(.05,y+4.6)],hx('e9e6dd'),10)
@hito(185774553)
def gandos(p,i,e):
    c=hx('b3aa98');cl=hx('c9c1b0');S=dict(c=c,cl=cl,tb=48,mod=3.5,pisos=[(5.8,'a',2.3,(.03,.82),{'t':1,'c':osc(c,.84),'v':20}),(4.6,'a',1.5,(.06,.8),{'bal':1}),(4.4,'r',1.4,(.06,.8),{'bal':1,'fr':1}),(4.2,'r',1.4,(.06,.8),{'bal':1}),(3.8,'a',1.3,(.12,.86),{})],pil=(1,5,.4,.2,2),corn=.8)
    Z,yr=cuerpo(p,i,22.6,S);talud(p,22.6,26.2,2.3,hx('7f8790'),46,buh=3.5,cb=cl);ca=rect(hacia(Z,1,.1),3,24,-14.5,-4.5);
    bloque(p.buffer(-4.5),26.2,28.4,liso(osc(c,.9)))
    for x,z in((-329.4,-70.6),(-345.6,-66.4),(-325.6,-50.2)):
        bloque(reg(x,z,2.3),22.6,28,dict(c=cl,mod=9,pisos=[(1,'a',1.0,(.12,.6),{})],corn=.25));rev(x,z,[(2.5,28),(1.6,30.6),(.5,32.2),(.6,32.6),(.25,33.4),(.05,36.6)],hx('5f6770'),8)
@hito(185781209)
def junta(p,i,e):
    c=hx('dfe0d9');cl=hx('eeefe9');S=dict(c=c,cl=cl,tb=48,mod=3.3,pisos=[(5.4,'o',2.1,(.02,.9),{'v':20}),(4.0,'o',.95,(.12,.86),{'par':2}),(4.2,'o',.95,(.1,.86),{'par':2,'bal':1}),(2.9,'o',.8,(.12,.84),{'par':2})],pil=(0,4,.36,.32,2),sube=.6,corn=.4,rem='alm')
    Z,yr=cuerpo(p,i,13.2,S);v=np.array([-449.2,-146.2]);cc=np.array(p.centroid.coords[0]);u=(v-cc)/np.hypot(*(v-cc));os_=hx('4b5552');P_=reg(*(v-u*.6),2.6,8);y=yr+(13.2-yr)*(5.4/16.5)
    bloque(P_,y+.6,y+8.6,dict(c=os_,cl=os_,mod=1.7,pisos=[(1,'o',1.3,(.06,.9),{'v':18}),(1,'o',1.3,(.06,.9),{'v':18})],pil=(0,2,.2,.12,2),corn=.25,rem='alm'))
    for k in p.simplify(.4).exterior.coords[:-1]:
        if min(k_.L for k_ in Z)<999 and any(np.hypot(k[0]-C.o[0],k[1]-C.o[1])<.5 or np.hypot(k[0]-C.p(C.L,0)[0],k[1]-C.p(C.L,0)[2])<.5 for C in Z):rev(k[0],k[1],[(.55,yr),(.5,14.4),(.62,14.6),(.42,15),(.05,18.2)],cl,8)
    y=torrecilla(-440.8,-158.5,13.2,4,[(3,1)],c,None);rev(-440.8,-158.5,[(4,y),(3.4,y+1),(.3,y+3.6),(.05,y+6)],(214,226,226),8,58)
@hito(185779379)
def juncal(p,i,e):
    c=hx('ddd3bb');cl=hx('e9e0ca');S=dict(c=osc(c,.94),cl=cl,mod=4.6,pisos=[(4.6,'r',3.8,(.02,.86),{'v':20,'marco':0}),(3.4,'r',3.6,(.18,.8),{'v':14,'marco':0})],corn=0);yr=ref(p);yb=yr+8.6;Z,_=cuerpo(p,i,yb,S,yr=yr)
    for C in Z:C.caja(-1.4,C.L+1.4,yb-.5,yb+.15,1.7,cl)
    S2=dict(c=c,cl=cl,mod=3.7,faja=0,pisos=[(1,'r',1.9,(.28,.74),{'v':16,'marco':0})]*6,corn=.3,rem='.7');u=orient(p.buffer(-1.0,join_style=2));bloque(u,yb,22.5,dict(S2,pisos=S2['pisos'][:6]));bloque(p.buffer(-2.6,join_style=2),22.5,28.2,dict(S2,pisos=S2['pisos'][:2]));bloque(p.buffer(-4.6,join_style=2),28.2,32.6,dict(S2,pisos=S2['pisos'][:1]))
    if lod==0:
        for C in[Cara(a,b) for a,b in zip(u.exterior.coords,u.exterior.coords[1:])]:
            for k in range(6):
                y=yb+(22.5-yb)*k/6
                for x in(2.6,C.L-2.6):C.caja(x-1.7,x+1.7,y,y+1.0,1.0,cl)
@hito(185779380)
def correa(p,i,e):
    c=hx('d8d2c2');cl=hx('e6e1d2');S=dict(c=c,cl=cl,tb=7,mod=3.6,pisos=[(8,'r',1.5,(.2,.66),{'t':1,'v':12}),(7.4,'a',1.6,(.08,.74),{'bal':1,'t':1}),(1.4,None,0,(0,1))],corn=.8,rem='bal')
    Z,yr=cuerpo(p,i,8.6,S);C=hacia(Z,1,-.35);arco(C,C.L/2,yr,yr+4.2,1.5,46,hx('5b3a30'),.1,aro=cl,ra=.4)
    x,z=-147,-168.2;rev(x,z,[(3.9,8.6),(3.9,17.6),(4.4,18),(4.4,18.4)],c,16 if lod==0 else 8,1);y=torrecilla(x,z,18.4,3.5,[(3.6,1)],c,None,12);rev(x,z,[(3.8,y),(3.2,y+1.2),(1.2,y+2.6),(.4,y+3.1),(.4,y+3.7),(.05,y+4.8)],hx('8c9390'),12 if lod==0 else 8)
    talud(rect(C,3,C.L-13,-5,-16),8.7,10.6,4,(190,210,214),58)
@hito(185598397)
def centenario(p,i,e):
    c=hx('8f8d87');cl=hx('a3a19a');yr=ref(p);S=dict(c=c,cl=cl,mod=4.4,faja=0,pisos=[(4.2,'r',3.6,(.03,.8),{'v':20,'marco':0,'c':hx('5d5c59')})]+[(3.05,'r',2.6,(.3,.8),{'v':16,'marco':0,'alf':0})]*6,rem='.6');Z,_=cuerpo(p,i,16.4,S,yr=yr)
    C=hacia(Z,-1,.35);L=C.L
    if lod==0 or 1:
        for k in range(3): # cuerpos facetados que avanzan escalonados
            x=L*(.3+.24*k) if C.p(0,0)[2]>C.p(L,0)[2] else L*(.7-.24*k);y=yr+4.4;h=16.4+(2-k)*1.5;A=[C.p(x-2.3,0,0),C.p(x+.9,0,1.5),C.p(x+2.3,0,0)]
            for a,b in zip(A,A[1:]):q((a[0],y,a[2]),(b[0],y,b[2]),(b[0],h,b[2]),(a[0],h,a[2]),2,osc(c,.92 if a is A[0] else 1.1))
            q(C.p(x-2.3,h,0),C.p(x+.9,h,1.5),C.p(x+2.3,h,0),C.p(x+.9,h,-1.5),2,c)
    T=orient(Polygon([(-540.5,-108.8),(-534.3,-111.2),(-535.6,-119.2),(-542.4,-117)]).buffer(.2,join_style=2));bloque(T,yr+4.2,30.4,dict(c=c,cl=cl,mod=3.4,faja=0,pisos=[(1,'r',2.3,(.3,.82),{'v':16,'marco':0,'alf':0})]*10));bloque(T.buffer(.25,join_style=2),30.4,34.2,liso(hx('5b5955')))
    if lod==0:
        for a,b in zip(T.exterior.coords,T.exterior.coords[1:]):
            K=Cara(a,b)
            for j in range(10):y=yr+4.2+(30.4-yr-4.2)*j/10;K.caja(0,K.L,y-.1,y+.75,.55,osc(c,1.08))
@hito(185774402)
def posadas(p,i,e):
    c=hx('d9bf86');cl=hx('e8d6a6');yr=ref(p);S=dict(c=c,cl=cl,tb=7,mod=3.5,pisos=[(5.4,'a',2.4,(.03,.84),{'t':1,'c':hx('cdbf9f'),'v':20}),(3.7,'r',1.4,(.2,.8),{}),(3.7,'r',1.4,(.12,.76),{'bal':1}),(3.6,'r',1.4,(.2,.8),{}),(3.2,'r',1.3,(.22,.78),{})],corn=1.0,rem='.7');y1=W[i][1];cuerpo(p,i,y1,S,yr=yr)
    v=np.array([-697.6,64.6]);d=np.array([.62,-.78]);t_=np.array([-d[1],d[0]]);A,B=v+t_*3.4-d*.9,v-t_*3.4-d*.9;C=Cara(tuple(A),tuple(B))
    if C.n[0]*d[0]+C.n[1]*d[1]<0:C=Cara(tuple(B),tuple(A))
    C.caja(0,C.L,yr-.5,yr+8.6,1.6,hx('d8cbb0'),1,n0=-2);arco(C,C.L/2,yr,yr+4.8,1.9,20,VID,1.66,aro=hx('efe6d0'),ra=.6);fronton(C,.2,C.L-.2,yr+8.6,1.5,1.65,-1,hx('e4dac2'),curvo=True)
    for s_ in(.7,C.L-.7):columna(C,s_,yr+1,yr+7.4,.28,hx('efe6d0'),1.6,5)
@hito(185774384)
def bolsa(p,i,e):
    c=hx('b6b6b2');cl=hx('c4c4c0');yr=ref(p);S=dict(c=c,cl=cl,mod=3.6,faja=0,pisos=[(5.6,'r',.9,(.3,.8),{'t':1,'c':hx('cbc7bb'),'marco':0})]+[(3.6,'r',1.0,(.28,.74),{'v':20,'marco':0,'alf':0})]*5,corn=.25,rem='.9');y1=W[i][1]
    hu=[(orient(Polygon([(-669,64),(-650,59),(-644,78),(-663,85)])),yr+6)];Z,_=cuerpo(p,i,y1,S,yr=yr,hu=hu if p.buffer(-3).contains(hu[0][0]) else ());C=hacia(Z,-1,.3)
    C.caja(C.L-7,C.L-1,yr-.4,y1+1.2,.6,cl);C.r4(C.L-5.2,C.L-2.8,yr+.3,yr+6.6,46,hx('3b4238'),.66);C.caja(C.L-5.8,C.L-2.2,yr+6.6,yr+7.2,.9,cl)
    for k in range(3):C.caja(C.L-6-.3*k,C.L-2+.3*k,yr-.6,yr+.45-.15*k,.9+.35*k,cl)
@hito(185781274)
def bingles(p,i,e):
    c=hx('dccfae');cl=hx('ebe1c6');y1=11.4;S=dict(c=c,cl=cl,tb=7,mod=4.6,pisos=[(7.4,'a',2.2,(.04,.78),{'t':1,'v':12}),(6.6,'r',1.5,(.06,.68),{'fr':1,'corr':7}),(1.8,None,0,(0,1))],colum=(1,2,.27),pares=(-.42,.42),corn=.95,rem='bal',fp=.5);Z,yr=cuerpo(p.simplify(.3),i,y1,S)
    x,z=-809.6,-4.6;bloque(reg(x,z,2.6,12),y1,14,liso(cl,corn=.4));rev(x,z,[(2.7,14),(2.2,15),(.9,16),(.25,16.6),(.05,19)],hx('9a9c96'),12);C=hacia(Z,-1,.35);talud(rect(C,C.L*.25,C.L*.72,-13,-19),y1,y1+3,2.6,(170,180,182),58)
@hito(185779437)
def bpopular(p,i,e):
    c=hx('e2d3ac');S=dict(c=c,cl=hx('efe4c6'),mod=3.8,pisos=[(5.8,'r',3.0,(.2,.86),{'t':1,'c':hx('a97f6e'),'v':18}),(4.2,'r',2.9,(.1,.88),{'v':18}),(4.6,'r',.9,(.1,.86),{'par':3,'v':12}),(1.2,None,0,(0,1))],pil=(0,3,.62,.38,1),cp=hx('c9a58c'),corn=.8,rem='.9');cuerpo(p,i,W[i][1],S)
@hito(185680926)
def anp(p,i,e):
    c=hx('d8c69a');cl=hx('e6d8b2');S=dict(c=c,cl=cl,mod=3.3,faja=0,pisos=[(4,'r',1.2,(.25,.75),{'marco':0,'c':osc(c,.86)})]+[(3.6,'r',1.1,(.3,.74),{'v':16,'marco':0,'alf':0})]*6+[(3.4,'r',.7,(.35,.6),{'v':20,'marco':0,'alf':0})],corn=.4,rem='.8')
    S['salta']=lambda C,x,k:C.L>30 and abs(x-C.L/2)<C.L*.24;hu=[(orient(Polygon([(-1306,-41),(-1296,-44),(-1287,-20),(-1297,-17)])),0)];Z,yr=cuerpo(p,i,12.2,S,hu=hu)
    for C in Z:
        if C.L<30:continue
        m=C.L/2;w=C.L*.22;C.r4(m-w,m+w,yr+1,8.6,55,(150,150,150),.1);n=9
        for k in range(n+1):x=m-w+2*w*k/n;C.caja(x-.42,x+.42,yr-.4,8.8,1.5,cl,abajo=0)
        C.caja(m-w-.6,m+w+.6,8.6,9.4,1.6,cl)
    bloque(orient(p.buffer(-8).intersection(rect(hacia(Z,-.35,-1),-5,99,-5,-19))),12.2,17,dict(c=c,mod=4,pisos=[(1,'r',2,(.3,.75),{'marco':0})]))
@hito(187418817)
def dieste(p,i,e):
    R_=orient(p.minimum_rotated_rectangle);Z=[Cara(a,b) for a,b in zip(R_.exterior.coords,R_.exterior.coords[1:])];C=max(Z,key=lambda k:k.L*(1 if k.n[1]>0 else .5));A=min(k.L for k in Z);L=C.L;yr=ref(p);c=hx('f1f0ec');M=14
    for K in Z:pared(K,0,K.L,yr-.6,-13.4,4,(225,205,190))
    nx_,nt=(4,10) if lod==0 else (2,5)
    def Y_(s,t):f=1-(2*t-1)**2;return -13.4+7.7*f+1.5*f*np.cos(2*np.pi*s)
    for k in range(M):
        for j in range(nx_):
            s0,s1=j/nx_,(j+1)/nx_
            for t in range(nt):
                a,b=t/nt,(t+1)/nt;x0,x1=L*(k+s0)/M,L*(k+s1)/M;m=np.sin(2*np.pi*(s0+s1)/2);q(C.p(x0,Y_(s0,a),-A*a),C.p(x1,Y_(s1,a),-A*a),C.p(x1,Y_(s1,b),-A*b),C.p(x0,Y_(s0,b),-A*b),2,osc(c,.93+.1*m))
    for K in Z:
        if K.L<L-1: # testeros vidriados
            for t in range(nt):
                a,b=t/nt,(t+1)/nt;K.o;q(K.p(A*a,-13.4),K.p(A*b,-13.4),K.p(A*b,Y_(0,b)),K.p(A*a,Y_(0,a)),58,(210,225,232))
        else:
            for k in range(6):x=K.L*(k+.5)/6;K.r4(x-2.4,x+2.4,yr-.2,-13.8,46,hx('8a8f92'),.05)
@hito(185680901)
def proa(p,i,e):
    c=hx('dcb26a');cl=hx('ecca8c');ro=hx('a8403a');ve=hx('3f7a55');yr=ref(p);S=dict(c=c,cl=cl,mod=3.7,pisos=[(3.6,'r',2.6,(.02,.78),{'v':20,'marco':0,'toldo':ve}),(3.4,'r',3.1,(.12,.86),{'v':58,'cv':(120,120,120),'marco':0})],corn=.35,rem='.7');Z,_=cuerpo(p,i,-9.6,S,yr=yr);h=-9.6-yr
    for C in Z:
        if C.n[1]>-.2 and C.L>4: # galería alta de columnas rojas
            m=max(2,round(C.L/2.6))
            for k in range(m+1):columna(C,min(max(C.L*k/m,.3),C.L-.3),yr+h*.53,-10.4,.17,ro,.35,6)
            C.caja(0,C.L,yr+h*.5,yr+h*.53,.75,cl);C.r4(0,C.L,yr+h*.53,yr+h*.53+.95,48,(180,60,55),.72)
    bloque(_box(-1146.8,-113,-1142.2,-108),-9.6,-5,liso(hx('7b4f3c'),t=4))
@hito(185779439)
def rivera(p,i,e):
    c=hx('f1ede2');S=dict(c=c,cl=hx('fbf8ef'),mod=3.5,pisos=[(5,'r',1.3,(.16,.72),{}),(4.4,'r',1.3,(.05,.7),{'bal':1}),(.9,None,0,(0,1))],pil=(0,3,.36,.16,2),corn=.45,rem='bal');y1=W[i][1];Z,yr=cuerpo(p,i,y1,S);k=[W[j][1] for j in I if cuer[j]==(cuer[i][0],'retiro')];co_=[P[j].centroid for j in I if cuer[j]==(cuer[i][0],'retiro')];x,z=np.mean([a.x for a in co_]),np.mean([a.y for a in co_])
    y=torrecilla(x,z,y1,3.4,[(max(3.4,max(k)-y1-2),1)],c,None,10);rev(x,z,[(3.7,y),(3,y+1.1),(1,y+2.1),(.3,y+2.5),(.05,y+4)],hx('c9c6bd'),12)
@hito(185610957)
def rodriguez(p,i,e):
    c=hx('c9bda6');cl=hx('dcd2be');yr=ref(p);y1=W[i][1];S=dict(c=c,cl=cl,tb=7,mod=4.4,pisos=[(5.4,'a',2.9,(.02,.86),{'t':1,'v':20}),(5.6,'a',1.7,(.08,.86),{'bal':1,'v':22,'cv':(230,225,215)})],corn=.5,rem='.6');Z,_=cuerpo(p,i,y1,S,yr=yr);C=Z[0];m=C.L*.3
    C.caja(m-1.9,m+1.9,yr+5.4,y1+.6,.55,cl);fronton(C,m-1.9,m+1.9,y1+.6,1.7,.55,-.3,cl,curvo=True);arco(C,m,yr+6,y1-2,1.0,20,VID,.6,aro=c,ra=.35)
@hito(185781352)
def mapi(p,i,e):
    c=hx('d3b578');y1=W[i][1];S=dict(c=c,cl=hx('e3cd9a'),tb=48,mod=3.6,pisos=[(6.4,'a',2.0,(.04,.8),{'t':1,'v':20}),(5,'r',1.4,(.06,.76),{'v':18,'bal':1}),(4.4,'r',1.4,(.14,.8),{'v':18})],pil=(1,3,.42,.18,2),corn=.7,rem='bal');Z,yr=cuerpo(p,i,y1,S);C=hacia(Z,-.35,-1);m=C.L/2;C.caja(m-3,m+3,y1,y1+1.9,.3,osc(c,1.1),n0=-.5);fronton(C,m-3,m+3,y1+1.9,1.3,.35,-.5,osc(c,1.1),curvo=True)
@hito(185680940)
def hnacional(p,i,e):
    c=hx('bcae92');S=dict(c=c,cl=hx('cbbfa6'),mod=3.7,pisos=[(5.4,'a',2.0,(.04,.82),{'v':46,'cv':(120,112,100)}),(4.6,'a',1.5,(.06,.8),{'bal':1,'v':12}),(4.4,'r',1.4,(.06,.78),{'bal':1,'v':8}),(4.2,'a',1.4,(.08,.8),{'v':12})],pil=(1,4,.34,.14,2),corn=.7,rem='.7');cuerpo(p,i,W[i][1],S)
@hito(185781302)
def bingrio(p,i,e):
    c=hx('b9b5aa');cl=hx('cbc7bc');S=dict(c=c,cl=cl,mod=4,pisos=[(7,'r',1.8,(.12,.74),{'t':1}),(5.6,'r',1.7,(.1,.76),{}),(1.6,None,0,(0,1))],pil=(0,2,.5,.25,2),corn=.7,rem='.9');y1=W[i][1];Z,yr=cuerpo(p,i,y1,S)
    C=hacia(Z,1,-.35);x=C.L/2;w=6.2;C.caja(x-w,x+w,yr-.6,yr+.7,1.9,cl) # pórtico corintio de Zabala, apenas saliente
    for k in range(4):a=C.p(x-w+.9+(2*w-1.8)*k/3,0,1.1);rev(a[0],a[2],[(.72,yr+.7),(.56,yr+1.1),(.48,yr+10.2),(.8,yr+11)],cl,10 if lod==0 else 6)
    C.caja(x-w,x+w,yr+11,yr+12.5,1.9,cl);fronton(C,x-w-.2,x+w+.2,yr+12.5,3,1.95,-1,cl)
@hito(185781192)
def toribio(p,i,e):
    c=hx('eee7d6');cuerpo(p,i,W[i][1],dict(c=c,mod=3.6,pisos=[(4,'r',1.1,(.2,.76),{}),(3.4,'r',1.1,(.1,.72),{'bal':1})],corn=.3,rem='.5'))
@hito(185598415)
def piria(p,i,e):
    c=hx('cfc3a8');cuerpo(p,i,W[i][1],dict(c=c,cl=hx('ded4bc'),tb=7,mod=3.6,pisos=[(5.6,'a',2.2,(.03,.82),{'t':1,'v':20}),(4.6,'r',1.5,(.06,.76),{'bal':1,'fr':1}),(4.2,'r',1.5,(.06,.8),{'bal':1}),(4,'r',1.4,(.1,.8),{})],pil=(1,4,.45,.22,2),corn=.85,rem='bal'))
def capilla(): # Capilla de la Caridad, sobre Maciel, delante del muro del hospital
    A,B=(-1172.4,164.5),(-1168.5,175.8);C=Cara(A,B)
    if C.n[0]<0:C=Cara(B,A)
    c=hx('dfe8ea');cl=hx('f6f7f4');L=C.L;yr=suelo(*C.p(L/2,0,1)[::2]);yt=4.4;C.caja(0,L,yr-.5,yt,.7,c,n0=-3);C.caja(0,L,yr-.5,yr+2,.85,osc(c,.8));C.caja(-.2,L+.2,yt-.7,yt,1.3,cl)
    for x in(1.0,2.2,L-2.2,L-1.0):columna(C,x,yr+2.4,yt-1.2,.36,cl,.85,6 if lod==0 else 3)
    arco(C,L/2,yr,yr+4,1.3,46,hx('6b4630'),.92,aro=cl,ra=.35);arco(C,L/2,yr+7.4,yr+10.4,.9,20,VID,.76,aro=cl,ra=.3);fronton(C,0,L,yt,1.9,1.25,-2,cl,curvo=True)
    m=L/2;C.caja(m-2,m+2,yt+1.2,yt+5.4,.5,c,n0=-.7)
    for x in(-.9,.9):arco(C,m+x,yt+2.3,yt+3.7,.5,2,(70,80,88),.55,aro=cl)
    fronton(C,m-2.2,m+2.2,yt+5.4,1.2,.6,-.7,cl);C.caja(m-.07,m+.07,yt+6.5,yt+8.5,.06,(60,60,60));C.caja(m-.55,m+.55,yt+7.6,yt+7.74,.06,(60,60,60))
# ---------- segunda tanda: coloniales de la rambla portuaria, Santos, AEBU y Castro
from shapely.ops import unary_union as _uu
def junto(g):
    u=_uu([P[j].buffer(.06,join_style=2) for j in I if cuer[j]==(g,'base')]).buffer(-.05,join_style=2)
    if u.geom_type!='Polygon':u=max(u.geoms,key=lambda k:k.area)
    return orient(Polygon(u.exterior).simplify(.2)),[orient(Polygon(k)) for k in u.interiors if Polygon(k).area>5]
def patios(p,L,y):return [(h.simplify(.2),y) for h in L if p.buffer(-.4).contains(h)]
def piedra(C,x0,x1,y0,y1,c,n=0,t=3):pared(C,x0,x1,y0,y1,t,c,n)
@hito(185596523)
def ximenez(p,i,e):
    p,H=junto(185596523);yr=ref(p);c=hx('f3f0e6');S=dict(c=c,cl=hx('fdfbf4'),tb=48,mod=3.5,pisos=[(4.7,'r',1.25,(.06,.66),{'v':46,'cv':(74,104,86)}),(4.6,'r',1.2,(.04,.66),{'bal':1,'v':12}),(.5,None,0,(0,1))],corn=.35,rem='.55')
    Z,_=cuerpo(p,i,-8.9,S,yr=yr,rc=(176,168,154),hu=patios(p,H,yr+.3));C=hacia(Z,-.35,-1);C.r4(C.L/2-1.2,C.L/2+1.2,yr,yr+3.7,46,hx('4b6b56'),.09);C.caja(C.L/2-1.5,C.L/2+1.5,yr+3.7,yr+4,.3,S['cl'])
    M=_rot(_box(-592.6,-387.6,-587.2,-382.2),-21);bloque(M,-8.9,-4.4,dict(c=c,cl=S['cl'],mod=2.6,pisos=[(1,'r',1.1,(.3,.78),{'v':20})],corn=.3,rem='.5')) # mirador
@hito(185608821)
def lecocq(p,i,e):
    p,H=junto(185608821);yr=ref(p);c=hx('eeebe0');S=dict(c=c,cl=hx('fbf9f1'),tb=48,mod=3.6,pisos=[(4.6,'r',1.25,(.05,.68),{'v':46,'cv':(150,104,70)}),(4.5,'r',1.2,(.04,.68),{'bal':1,'v':12}),(.5,None,0,(0,1))],corn=.35,rem='.5')
    cuerpo(p,i,-8.8,S,yr=yr,rc=(150,92,72),hu=patios(p,H,yr+.3))
@hito(185608841)
def covicivi(p,i,e):
    p,H=junto(185608841);yr=ref(p);c=hx('f0efe8');S=dict(c=c,cl=hx('fcfbf6'),tb=48,mod=3.5,pisos=[(4.6,'r',1.3,(.05,.7),{'v':20}),(3.9,'r',1.2,(.04,.7),{'bal':1,'v':12}),(3.5,'r',1.2,(.04,.72),{'corr':48,'v':12}),(.4,None,0,(0,1))],corn=.3,rem='.5')
    cuerpo(p,i,-6,S,yr=yr,rc=(168,92,70),hu=patios(p,H,yr+.3))
@hito(185680854)
def apostadero(p,i,e):
    yr=ref(p);c=hx('e3ddcc');cl=hx('efeadb');S=dict(c=c,cl=cl,mod=4.6,pisos=[(5.2,None,0,(0,1)),(3.2,'r',1.0,(.2,.66),{'v':20})],corn=.45,rem='.4');Z,_=cuerpo(p,i,-5.8,S,yr=yr);C=hacia(Z,1,-.38);L=C.L
    for x,r in((L*.28,1.5),(L*.56,1.75)):arco(C,x,yr,yr+2.7,r,46,hx('4a4034'),.1,aro=cl,ra=.35)
    arco(C,L*.83,yr+1,yr+2.7,1.1,2,osc(c,.86),.05,aro=cl,ra=.2);C.r4(L*.1,L*.16,yr,yr+2.6,46,hx('5a4a3a'),.07);fronton(C,L*.56-2.6,L*.56+2.6,-5.4,1.5,.2,-.6,cl);C.caja(0,L,yr+4.9,yr+5.2,.18,cl)
@hito(185609158)
def santos(p,i,e):
    p=orient(Polygon([(-1156.7,-284.5),(-1138.0,-238.2),(-1114.4,-247.8),(-1133.0,-294.0)]));yr=ref(p);c=hx('b9b7ae');cl=hx('cbc9c0');S=dict(c=c,cl=cl,mod=4.2,pisos=[(4.9,'a',1.9,(.02,.8),{'t':1,'c':hx('a8a59a'),'v':46,'cv':(92,84,74)}),(4.3,'a',1.15,(.24,.76),{'v':20}),(4.1,'a',1.15,(.22,.76),{'v':20}),(.7,None,0,(0,1))],pil=(1,3,.5,.14,2),corn=.4,rem='.9',fp=.28)
    Z,_=cuerpo(p,i,-4.4,S,yr=yr,rc=(170,170,168));C=hacia(Z,-.38,-1);L=C.L;m=L/3;D=max(k.L for k in Z)
    for k in range(3):dosaguas(C,.5+k*(L-1)/3,.5+(k+1)*(L-1)/3,-.7,-D+.7,-4.3,-2.7 if k==1 else -3.1,hx('c9cbc8'),5)
    bloque(rect(C,L*.42,L*.62,0,4.2),yr-.5,-10.4,dict(c=c,cl=cl,mod=2.6,pisos=[(1,'a',1.4,(.02,.6),{'t':1,'v':46,'cv':(92,84,74)})],corn=.3,rem='.6'))
@hito(185790073)
def bovedas(p,i,e): # resto de la muralla: sillería, tres huecos chicos y cubierta de bóvedas
    yr=ref(p);c=hx('a59b86');y1=-13.1;co=list(p.simplify(.4).exterior.coords);Z=[Cara(a,b) for a,b in zip(co,co[1:]) if np.hypot(a[0]-b[0],a[1]-b[1])>1]
    for K in Z:
        piedra(K,0,K.L,yr-.5,y1,c);K.caja(-.1,K.L+.1,y1-.2,y1+.35,.18,osc(c,.92),3)
    C=hacia(Z,1,.5);L=C.L;D=p.area/L
    for C,x,h,w in[(K,K.L*u,h,w) for K in Z if K.L>8 for u,h,w in((.5,2.6,.75),(.2,1.3,.4),(.8,1.3,.4))]:C.r4(x-w,x+w,yr+(0 if h>2 else 1.4),yr+(0 if h>2 else 1.4)+h,2,(30,28,26),.05);C.caja(x-w-.25,x+w+.25,yr+(0 if h>2 else 1.4)+h,yr+(0 if h>2 else 1.4)+h+.35,.1,osc(c,1.12),3)
    C=hacia(Z,1,.5)
    for k in range(3):dosaguas(C,.3+k*(L-.6)/3,.3+(k+1)*(L-.6)/3,-.3,-D+.3,y1,y1+.95,osc(c,.95),3,cur=True)
    if lod==0:
        g_=np.random.default_rng(5) # yuyos que crecen en la piedra
        for _ in range(9):x=g_.uniform(1,L-1);y=g_.uniform(y1-.8,y1+.3);C.r4(x-.45,x+.45,y,y+.6,56,(210,235,190),.22)
@hito(185766862)
def aebu(p,i,e): # ladrillo visto en bandejas horizontales
    c=hx('d9b9a6');cl=hx('d6cdbd');yr=ref(p);F=lambda n:dict(c=c,cl=cl,tm=4,mod=5.6,faja=1,fp=.75,pisos=[(3.3,'r',5.0,(.36,.84),{'t':4,'c':c,'v':16,'marco':0,'alf':0})]*n,rem='1.0',corn=0)
    q_=orient(p.simplify(.3));A=q_.intersection(_box(-344,200,-250,400));R_=q_.difference(_box(-344,200,-250,400).buffer(.02));B=R_.intersection(_box(-420,279,-344,400));V=R_.difference(B.buffer(.02))
    for a,y,n in((A,5.3,3),(B,5.3,3),(V,-3.8,1)):
        if a.is_empty:continue
        a=a if a.geom_type=='Polygon' else max(a.geoms,key=lambda k:k.area);bloque(a,yr-1.8,y,F(n))
    bloque(_box(-366,284,-347,291),5.3,8.4,F(1));bloque(_rot(_box(-352.6,289.5,-348.4,299),12),5.3,14,liso(c,4,tm=4),med=False)
@hito(185779422)
def castro(p,i,e):
    c=hx('d9d2bf');cl=hx('e8e2d2');S=dict(c=c,cl=cl,tb=7,mod=4.1,pisos=[(5.8,'r',1.7,(.02,.8),{'t':1,'v':46,'cv':(112,84,62)}),(6.0,'a',2.7,(.05,.84),{'v':20,'corr':7}),(1.0,None,0,(0,1))],pil=(1,2,.5,.3,2),corn=.8,rem='bal');cuerpo(p,i,9,S)
CUB=(-449.3,455.2,12.4)
def sueltos(): # hitos que no son edificios
    global sec
    sec='0v-3_2' # Cubo del Sur: explanada de piedra que avanza sobre el río
    x,z,r=CUB;ps=hx('b8a887');yt=-12.95;N=20 if lod==0 else 10;A=[(x+r*np.cos(t),z+r*np.sin(t)) for t in np.linspace(0,np.pi,N+1)];po=orient(Polygon(A+[(x-r,441.5),(x+r,441.5)]))
    for a,b in zip(po.exterior.coords,po.exterior.coords[1:]):
        K=Cara(a,b);pi_=max(1,round(K.L/3.2))
        for k in range(pi_):
            for j in range(3):K.r4(K.L*k/pi_,K.L*(k+1)/pi_,-22+3.02*j,-22+3.02*(j+1),3,osc(ps,.62 if j==0 else .84+.06*j))
        m=((a[0]+b[0])/2,(a[1]+b[1])/2)
        if m[1]>446 or m[1]>441.6:
            alto=1.75 if m[0]>x+2 and m[1]>450 else .85;K.caja(0,K.L,yt,yt+alto,0,osc(ps,1.04),3,n0=-.85);K.r4(0,0,0,0,2,ps);C2=Cara(K.p(0,0,-.85)[::2],K.p(K.L,0,-.85)[::2]);C2.r4(0,C2.L,yt,yt+alto,3,ps)
    techo(po,yt,osc(ps,1.05));rev(x,z,[(6.6,yt),(6.6,yt+.38),(6.0,yt+.38),(6.0,yt+.1),(.05,yt+.12)],hx('9c6f58'),N//2*2,63)
    if lod==0:
        for t in np.linspace(.15,1.35,6):cubo(x+(r-.45)*np.cos(t),z+(r-.45)*np.sin(t),t,1.1,.5,yt+1.75,yt+2.3,3,osc(ps,1.05)) # merlones
    # monumento a Hernandarias, frente a Las Bóvedas
    sec='0v-4_-2';x,z=-594,-424.5;y=suelo(x,z);gr=hx('a7a196');br=hx('4a5850');cubo(x,z,-.35,5.4,3.6,y-.2,y+.3,63,gr,63);cubo(x,z,-.35,2.2,1.8,y+.3,y+2.3,1,gr)
    for a,b,c_,d,e_,f in((-.16,0,.24,.3,2.3,3.3),(.16,.1,.24,.3,2.3,3.3),(0,0,.62,.42,3.2,4.1),(0,0,.95,.6,2.9,3.9),(0,.03,.27,.29,4.12,4.5),(0,.03,.6,.5,4.45,4.53)):cubo(x+a,z+b,-.35,c_,d,y+e_,y+f,2,br)
    # Escollera Sarandí: bloques de granito, faroles y farola roja en la punta
    E0,E1=(-1478,484.5),(-2212,757);l=LineString([E0,E1]);g_=np.random.default_rng(1899);dx,dz=(E1[0]-E0[0])/l.length,(E1[1]-E0[1])/l.length;nn=np.array([-dz,dx])
    if (l.interpolate(100).y+nn[1])<l.interpolate(100).y:nn=-nn # nn apunta al río abierto (sur)
    return l,nn,g_,(dx,dz)
def escollera():
    global sec
    for lod_ in(0,1):
        globals()['lod']=lod_;sec='0v-4_2';l,nn,g_,t_=sueltos();a=np.arctan2(t_[1],t_[0]);n=0
        for s in np.arange(4,l.length+6,3.3 if lod_==0 else 7):
            p_=np.array(l.interpolate(min(s,l.length)).coords[0]);
            if s>l.length:p_=p_+np.array(t_)*(s-l.length)
            dist=0
            while dist<16 and PER.contains(Point(*(p_+nn*(dist+.5)))):dist+=.5
            sec='0v%d_%d'%(int(p_[0]//130),int(p_[1]//200))
            for f in range(2):
                q_=p_+nn*(dist-.4+f*2.3)+np.array(t_)*g_.uniform(-.8,.8);w=g_.uniform(1.9,3.1)*(1 if lod_==0 else 1.9);gz_=int(g_.uniform(96,150));y=suelo(*(p_+nn*max(0,dist-1.5)));cubo(q_[0],q_[1],g_.uniform(0,3),w,w*.8,-23,y+(.55 if f==0 else -1.1)+g_.uniform(-.25,.35),41,(gz_,gz_-4,gz_-12));n+=1
        for s in np.arange(20,l.length-10,42): # faroles del paseo
            p_=np.array(l.interpolate(s).coords[0]);q_=p_+nn*1.2;y=suelo(*q_)
            if not PER.buffer(-1).contains(Point(*q_)):continue
            sec='0v%d_%d'%(int(q_[0]//130),int(q_[1]//200));rev(q_[0],q_[1],[(.16,y),(.09,y+.6),(.06,y+4.6)],hx('2f3a3c'),5);cubo(q_[0],q_[1],a,.42,.42,y+4.6,y+5.2,29,(255,240,205));cubo(q_[0],q_[1],a,.6,.6,y+5.2,y+5.3,2,hx('2f3a3c'))
        p_=np.array(l.interpolate(l.length-7).coords[0])+nn*1.5;x,z=p_;y=suelo(x,z);sec='0v%d_%d'%(int(x//130),int(z//200));N=12 if lod_==0 else 6;ro=hx('b8403a')
        rev(x,z,[(2.2,y-.3),(2.2,y+1.1),(1.5,y+1.1),(1.15,y+1.5)],hx('c9c4b8'),N);rev(x,z,[(.5,y+1.4),(.36,y+9.2)],ro,N);rev(x,z,[(1.25,y+9.2),(1.25,y+9.45),(.3,y+9.45)],hx('dcd8ce'),N);rev(x,z,[(.5,y+9.45),(.5,y+10.7)],(255,214,190),N,29);rev(x,z,[(.7,y+10.7),(.3,y+11.3),(.04,y+12.6)],ro,N)
        if lod_==0:
            for k in range(8):t=k*np.pi/4;cubo(x+1.18*np.cos(t),z+1.18*np.sin(t),0,.06,.06,y+9.45,y+10.35,2,hx('dcd8ce'))
    globals()['lod']=0
