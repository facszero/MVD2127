# Cuatro torres jardín del Prado 2127 (idea de Fernando, diseño propio): Rosedal, Miguelete, Invernadero y Monte.
# `python3 torres_pra.py sitios` elige las manzanas y qué casas dejan lugar; `python3 torres_pra.py` las construye. gen_pra.py y pack_pra.py leen los resultados.
import sys,os,pickle,collections,zlib;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ)
from base import *
from shapely.geometry.polygon import orient
from shapely import constrained_delaunay_triangles as cdt
NUC=os.environ.get('NUCLEO',os.path.join(AQ,'..','barrio'))
SIT=[('rosedal',553,168),('miguelete',197,171),('invernadero',1358,-54),('monte',885,-953)]
SU=pickle.load(open(AQ+'/suelo.pkl','rb'));FL=SU['FL'];gX,gZ,gNX,gNZ=SU['g'];TZ=np.load(AQ+'/traza.npy');circ=LineString([(p[0],p[2]) for p in TZ]+[(TZ[0,0],TZ[0,2])])
def suelo(x,z):
    u=min(max((x-gX)/4,0),gNX-1.001);v=min(max((z-gZ)/4,0),gNZ-1.001);i,j=int(u),int(v);a,b=u-i,v-j
    return float((FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b)
if sys.argv[1:]==['sitios']:
    HZ=pickle.load(open(AQ+'/hitos.pkl','rb'));AL=pickle.load(open(AQ+'/alturas.pkl','rb'));R,x0,z0=HZ['ras'];TOP=HZ['TOP'];mz=[p for f in capa('cb_v_sig_manzanas_materializadas') for p in polis(f['geometry'])];S=[];fu=set()
    for n,x,z in SIT:
        m=orient(Polygon(next(p for p in mz if p.contains(Point(x,z))).exterior).buffer(-.6));r=m.minimum_rotated_rectangle.exterior.coords;e=max(zip(r,r[1:]),key=lambda k:np.hypot(k[0][0]-k[1][0],k[0][1]-k[1][1]));an=float(np.arctan2(e[1][1]-e[0][1],e[1][0]-e[0][0]));a,b,c,d=m.bounds;t=TOP[int((b-z0)/R):int((d-z0)/R),int((a-x0)/R):int((c-x0)/R)]
        from shapely import contains_xy
        X,Z=np.meshgrid(a+R*np.arange(t.shape[1]),b+R*np.arange(t.shape[0]));k=contains_xy(m.buffer(-2),X,Z);g=[q[0] for q in AL if q[1].intersection(m).area>.3*q[1].area];fu|=set(g);S.append(dict(n=n,m=m,an=an,gids=g));print(n,'casas',len(g),'modelo encima m2',round((t[k]>3).sum()*R*R),'pista a',round(circ.distance(m)),'ángulo',round(np.degrees(an)),'suelo',round(suelo(x,z),1),[round(v) for v in m.bounds])
    pickle.dump(dict(S=S,fuera=fu),open(AQ+'/torres_sitios.pkl','wb'));sys.exit()
exec(compile(open(os.path.join(NUC,'nucleo.py')).read(),'nucleo.py','exec'))
FUT=[];MUR=[];AGUA=[];VID=[];LUCES=[]
def fq(a,b,c,e,u,col):FUT.append(((a,b,c,e),u,col))
HOR=(238,234,226);HOS=(170,166,160);VER=(84,150,48);TIE=(116,88,60)
class Torre:
    def __init__(s,S):s.m=S['m'];s.c=np.array(s.m.centroid.coords[0]);s.a=S['an'];s.y=max(suelo(*k) for k in s.m.exterior.coords);s.y=float(np.percentile([suelo(*k) for k in s.m.exterior.coords],80));s.rn=np.random.default_rng(zlib.crc32(S['n'].encode()))
    def w(s,u,v,y):c,n=np.cos(s.a),np.sin(s.a);return (float(s.c[0]+u*c-v*n),float(y),float(s.c[1]+u*n+v*c))
T=None
def pol(R,cu,cv,N,f=0.):
    t=np.linspace(0,2*np.pi,N,endpoint=False)+f;r=np.array([R(k) for k in t]) if callable(R) else np.full(N,float(R));return np.c_[cu+r*np.cos(t),cv+r*np.sin(t)]
_y=lambda y,i:float(y[i]) if hasattr(y,'__len__') else y
def tapa(P,Q,y,t,col,yq=None): # franja horizontal entre dos contornos
    n=len(P)
    for i in range(n):
        j=(i+1)%n;Yq=yq if yq is not None else y;q(T.w(*P[i],_y(y,i)),T.w(*P[j],_y(y,j)),T.w(*Q[j],_y(Yq,j)),T.w(*Q[i],_y(Yq,i)),t,col)
def banda(P,y0,y1,t,col,Q=None,m=1,cerr=True):
    n=len(P);Q=P if Q is None else Q
    for i in range(n if cerr else n-1):
        j=(i+1)%n
        for k in range(m):
            fa,fb=k/m,(k+1)/m;mix=lambda A,B,f:A*(1-f)+B*f;yy=lambda i,f:_y(y0,i)*(1-f)+_y(y1,i)*f
            q(T.w(*mix(P[j],Q[j],fa),yy(j,fa)),T.w(*mix(P[i],Q[i],fa),yy(i,fa)),T.w(*mix(P[i],Q[i],fb),yy(i,fb)),T.w(*mix(P[j],Q[j],fb),yy(j,fb)),t(i,k) if callable(t) else t,col(i,k) if callable(col) else col)
def largo(P):return float(np.hypot(*(np.roll(P,-1,0)-P).T).sum())
def arbol(u,v,y,h,tono=None,llora=False,tr=(120,98,78)):
    rn=T.rn;r=h*(.36 if h<8 else .33);tn=tono or ((.84,1.,.72),(.72,.96,.62),(.95,1.,.6),(.7,.92,.72))[int(rn.integers(4))];a0=rn.random()*3;g=[int(rn.uniform(215,255)) for _ in range(7)]
    global lod
    for lod in(0,1,2):
        if lod==2 and h<5.5:continue
        x,_,z=T.w(u,v,0);n=(6 if h>5 else 4) if lod==0 else 2
        if lod<2:cubo(x,z,a0,.16+h*.013,.16+h*.013,y-.1,y+h*.5,0,tr)
        for k in range(n):
            a=a0+k*np.pi/(3 if lod==0 else 2);d=(np.cos(a),np.sin(a));o=(0,0) if k<3 else (d[0]*r*.45,d[1]*r*.45);s_=r*(1. if k<3 else .8);yc=y+h*(.62 if k<3 else .76);c=tuple(min(255,int(g[k]*t)) for t in tn);b=1.6 if llora else 1.05
            q((x+o[0]-d[0]*s_,yc-s_*b,z+o[1]-d[1]*s_),(x+o[0]+d[0]*s_,yc-s_*b,z+o[1]+d[1]*s_),(x+o[0]+d[0]*s_,yc+s_,z+o[1]+d[1]*s_),(x+o[0]-d[0]*s_,yc+s_,z+o[1]-d[1]*s_),56,c)
    lod=0
def palma(u,v,y,h):
    global lod;rn=T.rn;x,_,z=T.w(u,v,0);a0=rn.random()*3
    for lod in(0,1):
        cubo(x,z,a0,.3,.3,y,y+h,0,(150,128,100));n=8 if lod==0 else 4
        for k in range(n):
            a=a0+2*np.pi*k/n;d=np.array([np.cos(a),np.sin(a)]);p=np.array([-d[1],d[0]])*h*.16;L=h*.42;q((x-p[0],y+h,z-p[1]),(x+p[0],y+h,z+p[1]),(x+p[0]+d[0]*L,y+h*(1.02-.1*(k%2)),z+p[1]+d[1]*L),(x-p[0]+d[0]*L,y+h*(1.02-.1*(k%2)),z-p[1]+d[1]*L),57,(255,255,225))
    lod=0
def mata(u,v,y,s_,c=(225,255,170)):
    x,_,z=T.w(u,v,0);a0=T.rn.random()*3
    for k in(0,1):d=(np.cos(a0+k*1.57),np.sin(a0+k*1.57));q((x-d[0]*s_,y-.2,z-d[1]*s_),(x+d[0]*s_,y-.2,z+d[1]*s_),(x+d[0]*s_,y+s_*1.3,z+d[1]*s_),(x-d[0]*s_,y+s_*1.3,z-d[1]*s_),56,c)
def flor(u,v,y,s_,c):x,_,z=T.w(u,v,0);rev(x,z,[(.05,y-.1),(s_,y+s_*.7),(s_*.7,y+s_*1.3),(.02,y+s_*1.55)],c,5,2)
def cuelga(P,y,l0,l1,pr,col=None,F=.22): # cortinas de tiras irregulares que caen del borde, en matas
    global lod;rn=T.rn;L=largo(P);cu=P.mean(0);X=np.r_[P,P[:1]];YP=np.array([_y(y,k) for k in range(len(P))]);YY=np.r_[YP,YP[:1]];ac=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))];f=lambda s_:np.array([np.interp(s_%L,ac,X[:,0]),np.interp(s_%L,ac,X[:,1])]);fa=rn.uniform(0,6.3,3);den=lambda s_:.5+.5*np.sin(s_/L*2*np.pi*3+fa[0])*.6+.5*np.sin(s_/L*2*np.pi*7+fa[1])*.4
    for lod in(0,1,2):
        w=(1.25,2.6,7.)[lod];m=int(L/w)
        for k in range(m):
            z0,z1=L*k/m,L*(k+1)/m;d_=den((z0+z1)/2)
            if d_<1-pr-.12:continue
            A,B=f(z0),f(z1);ya=float(np.interp((z0+z1)/2,ac,YY));o=(A+B)/2-cu;o=o/np.hypot(*o)*(F+.12*(k%3));h=(l0+(l1-l0)*d_*rn.uniform(.35,1.1))*(1. if lod<2 else .8);g=rn.uniform(.72,1.);c=col or (int(200*g),int(255*g),int(150*g));M=(A+B)/2;a=.55 if lod==0 else .3
            q(T.w(*(M+(A-M)*(1-a)+o*1.3),ya-h),T.w(*(M+(B-M)*(1-a)+o*1.3),ya-h),T.w(*(B+(B-M)*.35+o),ya+.8),T.w(*(A+(A-M)*.35+o),ya+.8),56,c,(.3,.7),(.22+.02*(k%5),.72))
    lod=0
def losa(R,y,g=1.5,cu=0,cv=0,Ri=.45,jar=VER,borde=HOR,t=41,f=0.,luz=None,N=(60,30,15),baranda=True,enr=(2.,6.5,.62),alza=None):
    global lod;c=np.array([cu,cv]);al=lambda P:0 if alza is None else alza(P)
    for lod in(0,1,2):
        P=pol(R,cu,cv,N[lod],f);I=c+(P-c)*Ri;J=c+(P-c)*.955;M=c+(P-c)*.62;K=c+(P-c)*.72;K2=c+(P-c)*.76
        yP,yI,yJ,yM=(y+al(k) for k in(P,I,J,M));B0=c+(P-c)*.90 # canto inferior biselado: recibe la luz de abajo
        banda(B0,yP-g,yP-g*.35,t,osc(borde,.9),P);banda(P,yP-g*.35,yP+.55,t,borde);tapa(J,P,yJ+.55,2,borde,yP+.55)
        if lod<2:
            tapa(K,I,y+al(K)-g,2,osc(borde,.80),yI-g);tapa(K2,K,y+al(K)-g+.01,29,(255,222,170));tapa(B0,K2,yP-g,2,osc(borde,.86),y+al(K)-g+.01)
            banda(J,yJ,yJ+.55,2,osc(borde,.9));tapa(I,M,yI+.03,63,(226,216,198),yM+.03);tapa(M,J,yM+.12,2,jar,yJ+.12)
        else:tapa(B0,I,yP-g,2,osc(borde,.9),yI-g);tapa(I,J,yI+.05,2,jar,yJ+.05)
        if lod==0 and baranda:banda(J,yJ+.55,yJ+1.35,58,(200,226,232))
    lod=0;P=pol(R,cu,cv,N[0],f)
    if enr:cuelga(P,y+al(P),*enr)
    if luz:
        P=c+(pol(R,cu,cv,30,f)-c)*1.006;yp=y+al(P)-g*.35;yp=yp if hasattr(yp,'__len__') else np.full(30,yp)
        for i in range(30):
            if i%6==5:continue
            j=(i+1)%30;fq(T.w(*P[j],yp[j]),T.w(*P[i],yp[i]),T.w(*P[i],yp[i]+.2),T.w(*P[j],yp[j]+.2),None,luz)
def dentro(R,cu,cv,r0,r1,f=0.): # punto al azar entre dos fracciones del contorno
    a=T.rn.uniform(0,2*np.pi);k=np.sqrt(T.rn.uniform(r0*r0,r1*r1));r=(R(a) if callable(R) else R)*k;return cu+r*np.cos(a+0),cv+r*np.sin(a+0)
def jardin(R,y,na,nm,cu=0,cv=0,h=(3.5,8.),r0=.62,r1=.9,techo_=99,al=lambda u,v:0,**k):
    for _ in range(int(na*1.7)):u,v=dentro(R,cu,cv,r0,r1);arbol(u,v,y+.1+al(u,v),min(techo_,float(T.rn.uniform(*h))),**k)
    for _ in range(int(nm*1.5)):u,v=dentro(R,cu,cv,.66,.94);mata(u,v,y+.1+al(u,v),float(T.rn.uniform(.6,1.3)))
VENT=(31,55,54,25)
def cuerpo(R,y0,y1,cu=0,cv=0,f=0.,N=(28,20,10),col=(196,208,214),R1=None,vid=.35,piso=3.6):
    global lod;rn=T.rn;S_=rn.integers(1<<30)
    for lod in(0,1,2):
        P=pol(R,cu,cv,N[lod],f);Q=pol(R1 if R1 is not None else R,cu,cv,N[lod],f);r2=np.random.default_rng(S_);tb=r2.random((N[lod],40));m=max(1,round((y1-y0)/(piso*(6 if lod<2 else 8))))
        banda(P,y0,y1,lambda i,k:58 if tb[i,k]<vid else VENT[int(tb[i,k]*97)%3],lambda i,k:osc(col,.86+.2*tb[i,k]),Q,m)
        if lod==0: # entrepisos marcados
            nl=max(2,round((y1-y0)/(piso*2)))
            for k in range(1,nl):
                y=y0+(y1-y0)*k/nl;g=k/nl;K=(P*(1-g)+Q*g);c=np.array([cu,cv]);O=c+(K-c)*1.03;banda(O,y-.16,y+.16,2,HOR);tapa(K,O,y+.16,2,HOR)
    lod=0
def faroles(R,y,n,cu=0,cv=0,r=.72,h=2.4):
    for k in range(n):
        a=2*np.pi*(k+.3)/n;ra=(R(a) if callable(R) else R)*r;x,_,z=T.w(cu+ra*np.cos(a),cv+ra*np.sin(a),0);cubo(x,z,a,.1,.1,y,y+h,2,(52,58,56));cubo(x,z,a,.42,.42,y+h,y+h+.5,29,(255,214,150))
def columna_(u0,v0,y0,u1,v1,y1,r0,r1,col=HOR,N=(10,6,4),t=41):
    global lod
    for lod in(0,1,2):
        P=pol(1.,0,0,N[lod]);banda(P*r0+[u0,v0],y0,y1,t,col,P*r1+[u1,v1],max(1,int((y1-y0)//14)) if lod==0 else 1)
    lod=0
def muro(P,y0,y1):MUR.append((float(y0),float(y1),[tuple(float(k) for k in T.w(*p,0)[::2]) for p in P]))
def cascada(a,b,y1,y0,sal=.5): # paño de agua entre dos puntos del borde
    a,b=np.array(a,float),np.array(b,float);d=(a+b)/2;d=d/(np.hypot(*d) or 1);L=np.hypot(*(b-a));n=5;h=y1-y0
    for k in range(n):
        f0,f1=k/n,(k+1)/n;o0,o1=d*sal*np.sqrt(f0)*1.6,d*sal*np.sqrt(f1)*1.6;AGUA.append(((T.w(*(a+o0),y1-h*f0),T.w(*(b+o0),y1-h*f0),T.w(*(b+o1),y1-h*f1),T.w(*(a+o1),y1-h*f1)),((0,h*f0),(L,h*f0),(L,h*f1),(0,h*f1))))
def cupula(cu,cv,y,r,alto=1.,n=(14,5),luz=(150,255,190)):
    A,B=n;F=lambda i,j:(cu+r*np.cos(np.pi/2*j/B)*np.cos(2*np.pi*(i+.5*(j%2))/A),cv+r*np.cos(np.pi/2*j/B)*np.sin(2*np.pi*(i+.5*(j%2))/A),y+r*alto*np.sin(np.pi/2*j/B));bar=[]
    for j in range(B):
        for i in range(A):
            p,q_,a,b=F(i,j),F(i+1,j),F(i,j+1),F(i+1,j+1)
            tr=[(p,q_,a),(q_,b,a)] if j%2==0 else [(p,q_,b),(p,b,a)]
            for t in tr:VID.append([T.w(*k) for k in t])
            bar+=[(p,q_),(p,a),(q_,a) if j%2==0 else (p,b)]
    global lod;ce=np.array([cu,cv,y])
    for lod in(0,1):
        for a,b in bar if lod==0 else bar[::1]:
            a,b=np.array(a),np.array(b);o=(a+b)/2-ce;o/=np.linalg.norm(o) or 1;t=np.cross(b-a,o);t/=np.linalg.norm(t) or 1;t*=.13 if lod==0 else .2;e=o*.08;q(T.w(*(a-t+e)),T.w(*(b-t+e)),T.w(*(b+t+e)),T.w(*(a+t+e)),2,(222,232,226))
    lod=2
    for j in range(3):
        for i in range(8):
            G=lambda i,j:(cu+r*np.cos(np.pi/2*j/3)*np.cos(2*np.pi*i/8),cv+r*np.cos(np.pi/2*j/3)*np.sin(2*np.pi*i/8),y+r*alto*np.sin(np.pi/2*j/3));q(T.w(*G(i,j)),T.w(*G(i+1,j)),T.w(*G(i+1,j+1)),T.w(*G(i,j+1)),58,(190,235,210))
    lod=0
    for k in range(24):
        a,b=2*np.pi*k/24,2*np.pi*(k+1)/24;fq(T.w(cu+r*1.01*np.cos(b),cv+r*1.01*np.sin(b),y+.1),T.w(cu+r*1.01*np.cos(a),cv+r*1.01*np.sin(a),y+.1),T.w(cu+r*1.01*np.cos(a),cv+r*1.01*np.sin(a),y+.42),T.w(cu+r*1.01*np.cos(b),cv+r*1.01*np.sin(b),y+.42),None,luz)
def plaza(sendas,libres,na,pasto=VER,hh=(5,11),**k): # planta baja: césped y sendas de piedra por las que se puede manejar
    global lod;y=T.y;u0=T.w;inv=lambda x,z:((x-T.c[0])*np.cos(T.a)+(z-T.c[1])*np.sin(T.a),-(x-T.c[0])*np.sin(T.a)+(z-T.c[1])*np.cos(T.a));M=Polygon([inv(*p) for p in T.m.exterior.coords]).buffer(0);S=unary_union(sendas).intersection(M)
    for g,t,c,dy in((M,2,pasto,.26),(S,63,(222,212,194),.33)):
        x0,z0,x1,z1=g.bounds;pa=8.
        for i in np.arange(x0,x1,pa):
            for j in np.arange(z0,z1,pa):
                r=g.intersection(box(i,j,i+pa,j+pa))
                for p in (r.geoms if hasattr(r,'geoms') else [r]):
                    if p.geom_type!='Polygon' or p.area<.05:continue
                    for s in cdt(p).geoms:
                        k3=np.array(s.exterior.coords)[:3];V=[T.w(a,b,0) for a,b in k3];V=[(x,suelo(x,z)+dy,z) for x,_,z in V]
                        for lod in(0,1):q(V[2],V[1],V[0],V[0],t,c)
    lod=0;pu=[];X=unary_union([S.buffer(1.4)]+libres);x0,z0,x1,z1=M.bounds
    for _ in range(4000):
        if len(pu)>=na:break
        u,v=T.rn.uniform(x0,x1),T.rn.uniform(z0,z1);p=Point(u,v)
        if not M.buffer(-2).contains(p) or X.contains(p) or any(np.hypot(u-a,v-b)<5.2 for a,b in pu):continue
        pu.append((u,v));x,_,z=T.w(u,v,0);h=float(T.rn.uniform(*hh));ys=suelo(x,z);arbol(u,v,ys+.1,h,**k)
        if h>6:MUR.append((ys-1,ys+3,[(x-.45,z-.45),(x+.45,z-.45),(x+.45,z+.45),(x-.45,z+.45)]))
    for a in S.boundary.geoms if hasattr(S.boundary,'geoms') else [S.boundary]: # bolardos de luz
        for s in np.arange(4,a.length,11):p=a.interpolate(s);x,_,z=T.w(p.x,p.y,0);ys=suelo(x,z);cubo(x,z,0,.24,.24,ys,ys+.55,2,(60,64,62));cubo(x,z,0,.26,.26,ys+.55,ys+.75,29,(255,220,160))
    return M
def empezar(S):
    global T,sec,lod;T=Torre(S);lod=0;i,j=int(T.c[0]//130),int(T.c[1]//170);sec='0t%d_%d'%(i,j) if i>=0 and j>=0 else '0t%d_%d'%(int(T.c[0]/130),int(T.c[1]/170));return T.y
def rosedal(S):
    # pétalos de hormigón que giran al subir; cada uno es un rosal con glicinas; corona en capullo
    y=empezar(S);n=14;e=12.6;b0=15.5;rosa=(255,96,150);ROS=[(226,64,96),(244,150,172),(250,236,226),(236,188,92),(190,40,66)]
    M=plaza([box(-90,-5.5,90,5.5),box(-5.5,-90,5.5,90),Point(0,0).buffer(27)],[],46)
    esc=lambda k:1.06-.56*(k/(n-1))**.9
    def forma(k):s,ph=esc(k),np.radians(36*(k%2)+7*k);return lambda t:s*(24.5+13.5*abs(np.cos(2.5*(t-ph)))**.8-1.5)
    ros=(255,226,220)
    cuerpo(9.5,y-1,y+b0,N=(20,14,8),vid=.8,col=(214,200,206));muro(pol(9.8,0,0,12),y-2,y+b0)
    for k in range(5):
        a=2*np.pi*(k+.5)/5+np.radians(0);u,v=21*np.cos(a),21*np.sin(a);columna_(u,v,y-1,26*np.cos(a),26*np.sin(a),y+b0-1.2,1.25,2.4,(214,206,200));muro(pol(1.7,u,v,8),y-2,y+6)
    for k in range(n):
        yk=y+b0+e*k;R=forma(k);s=esc(k);pk=1.6+3.4*k/(n-1);AL_=lambda P:pk*np.clip((np.hypot(*(P-0.).T)/s-20)/16,0,1.1)**2;al_=lambda u,v:float(pk*np.clip((np.hypot(u,v)/s-20)/16,0,1.1)**2);losa(R,yk,1.6,Ri=.30,luz=(255,110,165) if k%2==0 else (255,196,120),enr=(1.2,4.6,.36),borde=ros,alza=AL_,N=(80,40,20))
        cuerpo(16.5*s,yk,yk+e-1.5,R1=15.6*s,col=(214,206,212),vid=.4);jardin(R,yk,int(9*s)+2,int(26*s),h=(3.2,6.6),techo_=8,al=al_)
        for _ in range(int(120*s)):u,v=dentro(R,0,0,.66,.93);flor(u,v,yk+.35+al_(u,v),float(T.rn.uniform(.3,.62)),ROS[int(T.rn.integers(5))])
        P=pol(R,0,0,60) # glicinas
        for i in range(60):
            if T.rn.random()<.55:
                a=P[i]*1.012;yk=y+b0+e*k+al_(*P[i]);h=T.rn.uniform(.5,1.3);d=P[(i+1)%60]-P[i];d=d/np.hypot(*d)*.32;c=[(188,150,238),(214,176,246),(240,170,214)][i%3];q(T.w(*(a-d*.2),yk-1.3-h),T.w(*(a+d*.2),yk-1.3-h),T.w(*(a+d),yk-1.1),T.w(*(a-d),yk-1.1),2,c)
        yk=y+b0+e*k;faroles(R,yk,10,r=.55)
        if k%3==1: # pérgola en dos pétalos
            for m in(0,2):
                a=np.radians(36*(k%2)+7*k)+2*np.pi*m/5;c_=np.array([np.cos(a),np.sin(a)]);p_=np.array([-c_[1],c_[0]]);r0=15.5*s
                for g in range(6):
                    o=c_*(r0+g*2.1*s);A,B=o-p_*3.2*s,o+p_*3.2*s
                    for w_ in(A,B):x,_,z=T.w(*w_,0);cubo(x,z,a,.16,.16,yk,yk+2.9,2,(244,240,232))
                    x,_,z=T.w(*o,0);an=T.a+a+np.pi/2;cubo(x,z,an,6.8*s,.14,yk+2.9,yk+3.1,2,(244,240,232));x,_,z=T.w(*o,0);cubo(x,z,an,.3,.3,yk+2.5,yk+2.85,29,(255,206,150))
    # capullo
    yt=y+b0+e*n;s=esc(n-1);losa(lambda t:15.5*s+2,yt,1.4,Ri=.2,luz=rosa,borde=(222,212,206));global lod
    for lod in(0,1,2):
        m=(8,5,3)[lod];K=(6,4,2)[lod]
        for cap,(rr,hh,ab,c) in enumerate(((13.5*s,26,.0,(232,196,206)),(9.5*s,34,np.pi/5,(240,214,220)))):
            for p in range(5):
                F=lambda i,j:(lambda t,g:(rr*np.sin(np.pi*(.36+.60*g))**.8*(1.06-.55*g)*np.cos(t)*1.5,rr*np.sin(np.pi*(.36+.60*g))**.8*(1.06-.55*g)*np.sin(t)*1.5,yt+hh*g))(ab+2*np.pi*p/5+(i/m-.5)*1.34*(1-.62*(j/K)**2),j/K)
                for i in range(m):
                    for j in range(K):q(T.w(*F(i,j)),T.w(*F(i+1,j)),T.w(*F(i+1,j+1)),T.w(*F(i,j+1)),2 if cap else 41,osc(c,.8+.25*j/K))
    lod=0
    for p in range(5):
        a=2*np.pi*p/5
        for j in range(7):
            f0,f1=j/7,(j+1)/7;r=lambda g:13.5*s*np.sin(np.pi*(.36+.60*g))**.8*(1.06-.55*g)*1.53;A=(r(f0)*np.cos(a),r(f0)*np.sin(a),yt+26*f0);B=(r(f1)*np.cos(a),r(f1)*np.sin(a),yt+26*f1);d=(-np.sin(a)*.16,np.cos(a)*.16);fq(T.w(A[0]-d[0],A[1]-d[1],A[2]),T.w(A[0]+d[0],A[1]+d[1],A[2]),T.w(B[0]+d[0],B[1]+d[1],B[2]),T.w(B[0]-d[0],B[1]-d[1],B[2]),None,rosa)
    return yt+34-y
def miguelete(S):
    # terrazas onduladas que se corren hacia atrás: el agua baja de una a otra hasta el estanque
    y=empezar(S);n=15;e=12.2;b0=14.;hw=min(39.,S['ancho']/2-3.5);cel=(70,220,235)
    est=lambda t:1+.07*np.sin(3*t+.6)+.05*np.sin(5*t);ES=Polygon(pol(lambda t:12.5*est(t),0,hw-13,40))
    M=plaza([box(-90,-24,90,-14),box(-30,-90,-20,90),box(20,-90,30,90)],[ES.buffer(2)],44,hh=(6,12))
    def forma(k):
        g=k/(n-1);prof=1-.60*g;w=1-.40*g # el lado del agua (+v) retrocede más
        w*=(1,.88,.96,.84)[k%4]
        def R(t):
            c,s_=np.cos(t),np.sin(t);a=hw*w*1.0;b=(hw*prof if s_>0 else hw*.80*(1-.30*g));p=2.7;r=1/((abs(c)/a)**p+(abs(s_)/b)**p)**(1/p);return r*(1+.075*np.sin(3*t+k*1.7)+.045*np.sin(5*t-k*1.3)) if s_<.2 else r*(1+.03*np.sin(3*t+k*1.7))
        return R
    cuerpo(lambda t:12+2*np.cos(2*t),y-1,y+b0,cv=-6,N=(20,14,8),vid=.8);muro(pol(lambda t:12.3+2*np.cos(2*t),0,-6,14),y-2,y+b0)
    for u,v in((-15,14),(15,14),(-33,4),(33,4),(-15,-27),(15,-27)):
        if abs(u)>20 and abs(u)<30:u=np.sign(u)*33
        u=np.clip(u,-hw+3,hw-3);columna_(u,v,y-1,u*1.02,v*1.02,y+b0-1.4,1.1,2.1);muro(pol(1.6,u,v,8),y-2,y+6)
    for k in range(n):
        yk=y+b0+e*k;R=forma(k);g=k/(n-1);losa(R,yk,1.7,Ri=.3,luz=cel if k%2 else None,enr=(2.,8.,.66),borde=(224,232,232));ce=-hw*.10*(1-g)-4*g
        cuerpo(lambda t:hw*(.62-.20*g)*1/((abs(np.cos(t)))**3+(abs(np.sin(t))/.62)**3)**(1/3),yk,yk+e-1.7,cv=ce,col=(186,204,212),vid=.5);jardin(R,yk,int(12-5*g),int(30-12*g),h=(3.4,8.),techo_=8.5,r0=.66)
        for _ in range(3 if k%2 else 2):u=T.rn.uniform(-.5,.5)*hw*(1-.4*g);v=R(np.pi/2)*.84;arbol(u,v,yk+.1,float(T.rn.uniform(5,7.5)),(.9,1.,.62),llora=True)
        faroles(R,yk,9,r=.6)
        # canal y caída
        x0=(-1)**k*hw*.16*(1-.5*g);wd=5.4-1.8*g;ve=R(np.arctan2(1,x0/(hw*(1-.6*g))))
        v1=lambda u:next(r*np.sin(t) for t in[np.arctan2(1,0)] for r in[R(t)])
        vb=R(np.pi/2);abajo=y+.45 if k==0 else yk-e+.3
        cascada((x0-wd,vb*1.0-.2),(x0+wd,vb*1.0-.2),yk+.62,abajo,.9)
        global lod
        for lod in(0,1):q(T.w(x0-wd,vb*.55,yk+.2),T.w(x0+wd,vb*.55,yk+.2),T.w(x0+wd,vb+.1,yk+.64),T.w(x0-wd,vb+.1,yk+.64),62,(214,246,255))
        lod=0
    # estanque
    P=pol(lambda t:12.5*est(t),0,hw-13,40)
    for lod in(0,1):banda(P,y-1.2,y+.7,3,(206,200,190));tapa(np.array([0,hw-13])+(P-[0,hw-13])*.94,P,y+.7,2,(214,208,198));tapa(P*0+[0,hw-13],np.array([0,hw-13])+(P-[0,hw-13])*.95,y+.42,62,(170,216,226))
    lod=0;muro(P,y-2,y+1.4)
    for i in range(40):j=(i+1)%40;fq(T.w(*P[j],y+.5),T.w(*P[i],y+.5),T.w(*P[i],y+.66),T.w(*P[j],y+.66),None,cel)
    for k in range(7):a=np.pi*(k+.5)/7;u,v=16.5*np.cos(a),hw-13+15.5*np.sin(a);x,_,z=T.w(u,v,0);(arbol(u,v,suelo(x,z)+.1,float(T.rn.uniform(8,11)),(.92,1.,.6),llora=True) if T.m.buffer(-1).contains(Point(x,z)) else None)
    # remate: lago en el cielo bajo un aro
    yt=y+b0+e*n;R=lambda t:hw*.40*(1+.06*np.sin(3*t));losa(R,yt,1.7,cv=-4,Ri=.05,luz=cel);jardin(R,yt,9,16,cv=-4,h=(4,8))
    for lod in(0,1,2):P=pol(lambda t:R(t)*.55,0,-4,24);tapa(P*0+[0,-4],P,yt+.3,62,(180,226,236))
    lod=0;ra=hw*.36
    for lod in(0,1,2):
        N=(40,24,12)[lod];A=[(ra*np.cos(t),-4,yt+ra*.72+ra*np.sin(t)) for t in np.linspace(0,2*np.pi,N+1)]
        for a,b in zip(A,A[1:]):
            for s0,s1,rr in((-1.1,1.1,1.),(-1.1,1.1,.93)):fa=lambda p,s:T.w(p[0]*rr,-4+s,yt+ra*.72+(p[2]-yt-ra*.72)*rr);q(fa(a,s0),fa(a,s1),fa(b,s1),fa(b,s0),41,(212,214,212))
    lod=0
    for a,b in zip([(ra*np.cos(t),yt+ra*.72+ra*np.sin(t)) for t in np.linspace(0,2*np.pi,33)][:-1],[(ra*np.cos(t),yt+ra*.72+ra*np.sin(t)) for t in np.linspace(0,2*np.pi,33)][1:]):
        for s in(-1.15,1.15):fq(T.w(a[0]*.965,-4+s,yt+ra*.72+(a[1]-yt-ra*.72)*.965),T.w(b[0]*.965,-4+s,yt+ra*.72+(b[1]-yt-ra*.72)*.965),T.w(b[0]*.99,-4+s,yt+ra*.72+(b[1]-yt-ra*.72)*.99),T.w(a[0]*.99,-4+s,yt+ra*.72+(a[1]-yt-ra*.72)*.99),None,cel)
    cascada((-3.2,-4.6),(3.2,-4.6),yt+ra*1.62,yt+.4,.05)
    return yt+ra*1.72-y
def invernadero(S):
    # dos tallos de acero que florecen en cúpulas de vidrio, unidos por un puente
    y=empezar(S);ver=(140,255,190);bl=(224,230,224);d=43.
    M=plaza([box(-120,-6,120,6),Point(-d,0).buffer(25),Point(d,0).buffer(19),box(-5.5,-90,5.5,90)],[],54,hh=(5,12))
    def tallo(cu,Rs,ys,b,nt):
        global lod;top=ys[-1]
        muro(pol(b*1.05,cu,0,12),y-2,y+40);cuerpo(b*.62,y-1,top,cu,0,N=(14,10,6),col=(190,214,206),vid=.6,R1=b*.42)
        for k in range(nt): # nervios que se abren como raíces
            a=2*np.pi*k/nt;c,s_=np.cos(a),np.sin(a);r=lambda h:b*(1+1.25*np.exp(-(h-y)/7.5)) if h<y+34 else b*(1-.32*(h-y-34)/(top-y-34))
            for lod in(0,1,2):
                H=np.linspace(y-1,top,(26,14,8)[lod])
                for h0,h1 in zip(H,H[1:]):
                    A=(cu+r(h0)*c,r(h0)*s_);B=(cu+r(h1)*c,r(h1)*s_);w=.42;p=(-s_*w,c*w)
                    q(T.w(A[0]-p[0],A[1]-p[1],h0),T.w(A[0]+p[0],A[1]+p[1],h0),T.w(B[0]+p[0],B[1]+p[1],h1),T.w(B[0]-p[0],B[1]-p[1],h1),2,bl)
                    if lod==0:e=(c*.8,s_*.8);q(T.w(A[0]-e[0],A[1]-e[1],h0),T.w(*A,h0),T.w(*B,h1),T.w(B[0]-e[0],B[1]-e[1],h1),2,osc(bl,.8))
        lod=0
        for k in range(nt):a=2*np.pi*k/nt;u,v=cu+b*2.1*np.cos(a),b*2.1*np.sin(a);muro(pol(.7,u,v,6),y-2,y+3)
        for i,(R,h) in enumerate(zip(Rs,ys)):
            losa(R,h,1.6,cu,0,Ri=.12,luz=ver,borde=bl,t=2,enr=(1.5,5.,.45),jar=(120,170,84));f=.80;cupula(cu,0,h+.3,R*f,.92,(16,6) if R>20 else (12,5))
            for lod in(0,1): # ménsulas
                for k in range(nt):
                    a=2*np.pi*k/nt;p=(-np.sin(a)*.3,np.cos(a)*.3);r0,r1=b*.7,R*.9;q(T.w(cu+r0*np.cos(a)-p[0],r0*np.sin(a)-p[1],h-R*.42),T.w(cu+r0*np.cos(a)+p[0],r0*np.sin(a)+p[1],h-R*.42),T.w(cu+r1*np.cos(a)+p[0],r1*np.sin(a)+p[1],h-1.2),T.w(cu+r1*np.cos(a)-p[0],r1*np.sin(a)-p[1],h-1.2),2,osc(bl,.9))
            lod=0
            for _ in range(int(R*.75)):u,v=dentro(R*f*.80,cu,0,.34,1.);r_=np.hypot(u-cu,v);palma(u,v,h+.2,min(R*.62,float(np.sqrt(max(1,(R*f)**2-r_**2))*.78)*T.rn.uniform(.6,1)))
            for _ in range(int(R*1.5)):u,v=dentro(R*f*.88,cu,0,.3,1.);mata(u,v,h+.2,float(T.rn.uniform(.8,1.7)))
            for _ in range(int(R*.5)):a=T.rn.uniform(0,6.28);arbol(cu+R*.89*np.cos(a),R*.89*np.sin(a),h+.1,float(T.rn.uniform(2.6,4.6)))
            faroles(R*f,h,8,cu,0,r=.55,h=3.2)
            for k in range(12):
                a=2*np.pi*k/12;rr=b*.75;p=(-np.sin(a)*.25,np.cos(a)*.25);u,v=cu+rr*np.cos(a),rr*np.sin(a);fq(T.w(u-p[0],v-p[1],h+.5),T.w(u+p[0],v+p[1],h+.5),T.w(u+p[0],v+p[1],h+R*.5),T.w(u-p[0],v-p[1],h+R*.5),None,(150,235,175))
    tallo(-d,[29,26,22.5,18.5,14],[y+30,y+68,y+103,y+134,y+160],8.2,10);tallo(d,[21,17.5,13],[y+26,y+58,y+86],6.,8)
    # remate del tallo mayor: aguja de invernadero
    x,_,z=T.w(-d,0,0);rev(x,z,[(1.6,y+160+13),(.9,y+186),(.12,y+198)],bl,8);aro_=lambda u,v,h,r,c:[fq(T.w(u+r*np.cos(b),v+r*np.sin(b),h),T.w(u+r*np.cos(a),v+r*np.sin(a),h),T.w(u+r*np.cos(a),v+r*np.sin(a),h+.3),T.w(u+r*np.cos(b),v+r*np.sin(b),h+.3),None,c) for a,b in zip(np.linspace(0,2*np.pi,15)[:-1],np.linspace(0,2*np.pi,15)[1:])]
    for h,r in((y+178,4.),(y+184,2.8),(y+190,1.7)):aro_(-d,0,h,r,ver)
    # puente de vidrio entre los tallos
    h=y+58.6;h2=y+58.6;global lod
    A,B=-d+6,d-16
    for lod in(0,1,2):
        n=(12,6,2)[lod]
        for i in range(n):
            a,b=A+(B-A)*i/n,A+(B-A)*(i+1)/n;q(T.w(a,-2.2,h),T.w(b,-2.2,h),T.w(b,2.2,h),T.w(a,2.2,h),2,(200,206,200));q(T.w(a,-2.2,h-.7),T.w(b,-2.2,h-.7),T.w(b,2.2,h-.7),T.w(a,2.2,h-.7),2,(150,156,150))
            for v in(-2.2,2.2):q(T.w(a,v,h-.7),T.w(b,v,h-.7),T.w(b,v,h+.5),T.w(a,v,h+.5),30,bl)
    lod=0;m=10;K=6
    for i in range(m):
        a,b=A+(B-A)*i/m,A+(B-A)*(i+1)/m
        for k in range(K):
            t0,t1=np.pi*k/K,np.pi*(k+1)/K;p=[T.w(a,-2.2*np.cos(t0),h+.5+2.9*np.sin(t0)),T.w(b,-2.2*np.cos(t0),h+.5+2.9*np.sin(t0)),T.w(b,-2.2*np.cos(t1),h+.5+2.9*np.sin(t1)),T.w(a,-2.2*np.cos(t1),h+.5+2.9*np.sin(t1))];VID.extend([[p[0],p[1],p[2]],[p[0],p[2],p[3]]]);w=.12;q(T.w(a-w,-2.25*np.cos(t0),h+.5+2.95*np.sin(t0)),T.w(a+w,-2.25*np.cos(t0),h+.5+2.95*np.sin(t0)),T.w(a+w,-2.25*np.cos(t1),h+.5+2.95*np.sin(t1)),T.w(a-w,-2.25*np.cos(t1),h+.5+2.95*np.sin(t1)),2,bl)
        for v in(-2.3,2.3):fq(T.w(a,v,h-.85),T.w(b,v,h-.85),T.w(b,v,h-.68),T.w(a,v,h-.68),None,ver)
        mata((a+b)/2,(-1)**i*1.5,h+.1,.7)
    return 198
def monte(S):
    # megaestructura de hormigón con plataformas cruzadas: monte nativo en ménsula, miradores y pistas de aerotaxi
    y=empezar(S);cal=(255,170,70);n=8;e=23.5;b0=17.;H=S['ancho']/2-4
    M=plaza([box(-90,-6,90,6),box(-6,-90,6,90),box(-24,-24,24,24)],[],60,hh=(6,13),tr=(96,80,66));hor=(212,204,192)
    def oct_(a,b,c=.13):return lambda t:(lambda cc,ss:min(1/max(abs(cc)/a,1e-6),1/max(abs(ss)/b,1e-6),(a+b)*(1-c)/(abs(cc)+abs(ss)+1e-9)))(np.cos(t),np.sin(t))
    alt_=y+b0+e*n
    cuerpo(oct_(9,9),y-1,alt_,N=(16,16,8),col=(150,148,142),vid=.15,f=np.pi/8);muro(pol(oct_(9.3,9.3),0,0,16),y-2,y+30)
    for a,b in((1,1),(-1,1),(-1,-1),(1,-1)):
        u,v=17*a,17*b;columna_(u,v,y-1,u*.86,v*.86,alt_-14,2.5,1.7,hor,(8,6,4));muro(pol(2.8,u,v,8),y-2,y+12)
    MONTE=[(.80,.94,.62),(.70,.86,.60),(.88,.98,.70),(1.,.78,.48)]
    for k in range(n):
        yk=y+b0+e*k;g=k/(n-1);s=1-.34*g;A,B=(H*.96*s,H*.46*s) if k%2==0 else (H*.46*s,H*.96*s);R=oct_(A,B);du,dv=((3.5*(-1)**(k//2)*(1-g),0) if k%2==0 else (0,3.5*(-1)**(k//2)*(1-g)))
        losa(R,yk,3.4,du,dv,Ri=.2,luz=cal if k%2==0 else (120,255,150),borde=hor,t=30,enr=(3.,10.,.72),N=(48,32,16),jar=(94,128,60));jardin(R,yk,int(30-11*g),int(52-20*g),du,dv,h=(4.5,10.5),r0=.42,techo_=13,tr=(92,76,62))
        for _ in range(int(9-3*g)):u,v=dentro(R,du,dv,.5,.9);arbol(u,v,yk+.1,float(T.rn.uniform(4,7)),MONTE[3] if T.rn.random()<.35 else (1.,.52,.42)) # ceibos
        faroles(R,yk,8,du,dv,r=.45)
        # cuerpos habitables debajo de la plataforma siguiente
        a2,b2=(A*.40,B*.74) if k%2==0 else (A*.74,B*.40);cuerpo(oct_(a2,b2,.2),yk,yk+e*.50,du*.5,dv*.5,N=(16,16,8),f=np.pi/16,col=(190,186,176),vid=.1);R2=oct_(a2*1.07,b2*1.07,.2);losa(R2,yk+e*.50+.9,.9,du*.5,dv*.5,Ri=.3,borde=hor,enr=(1.5,5.,.6),N=(32,16,8));jardin(R2,yk+e*.5+.9,5,12,du*.5,dv*.5,h=(3,5.5),r0=.6)
        global lod # tornapuntas
        for lod in(0,1,2):
            for a in(-1,1):
                for w in(-1,1):
                    P0=(a*15,w*15*.8);P1=(du+a*A*.80,dv+w*B*.62) if k%2==0 else (du+a*A*.62,dv+w*B*.80);h0,h1=yk-e*.52,yk-3.2;d=np.array(P1)-P0;d=d/np.hypot(*d);p=np.array([-d[1],d[0]])*.55
                    if k==0:h0=yk-10
                    q(T.w(*(np.array(P0)-p),h0),T.w(*(np.array(P0)+p),h0),T.w(*(np.array(P1)+p),h1),T.w(*(np.array(P1)-p),h1),41,hor);q(T.w(*(np.array(P0)-p),h0-1.1),T.w(*(np.array(P0)+p),h0-1.1),T.w(*(np.array(P1)+p),h1-1.1),T.w(*(np.array(P1)-p),h1-1.1),41,osc(hor,.7))
                    if lod<2:
                        for z_ in(-1,1):q(T.w(*(np.array(P0)+p*z_),h0-1.1),T.w(*(np.array(P1)+p*z_),h1-1.1),T.w(*(np.array(P1)+p*z_),h1),T.w(*(np.array(P0)+p*z_),h0),41,osc(hor,.85))
        lod=0
        if k in(2,5): # pista de aerotaxi
            a=(k%4-1)*1.;u,v=(du+(A+8)*np.sign(a or 1),dv) if k%2==0 else (du,dv+(B+8));losa(9.,yk-.6,1.1,u,v,Ri=.05,borde=(70,74,78),jar=(58,62,66),enr=None,N=(8,8,8),f=np.pi/8,t=2,baranda=False,luz=(60,230,255))
            for r in(3.6,6.4):
                for i in range(16):
                    if i%4==3:continue
                    t0,t1=2*np.pi*i/16,2*np.pi*(i+1)/16;fq(T.w(u+r*np.cos(t0),v+r*np.sin(t0),yk-.36),T.w(u+r*np.cos(t1),v+r*np.sin(t1),yk-.36),T.w(u+(r+.3)*np.cos(t1),v+(r+.3)*np.sin(t1),yk-.36),T.w(u+(r+.3)*np.cos(t0),v+(r+.3)*np.sin(t0),yk-.36),None,(60,230,255) if r<5 else (255,190,70))
        if k in(1,4): # hilo de agua en una esquina
            cascada((du+A*.30-1.6,dv+B*.985),(du+A*.30+1.6,dv+B*.985),yk+.5,yk-e*.9,.6)
    R=oct_(15,15);losa(R,alt_,2.4,Ri=.05,borde=hor,luz=cal,enr=(3,9,.8),jar=(94,128,60),N=(32,24,12));jardin(R,alt_,16,24,h=(6,11),r0=.1,tr=(92,76,62))
    for u,v,h in((-6,-6,26),(5,3,17)):x,_,z=T.w(u,v,0);cubo(x,z,.4,.7,.7,alt_,alt_+h*.6,30,hor);cubo(x,z,.4,.25,.25,alt_+h*.6,alt_+h,2,hor);fq((x-.35,alt_+h,z),(x+.35,alt_+h,z),(x+.35,alt_+h+.7,z),(x-.35,alt_+h+.7,z),None,(255,60,60))
    return alt_+26-y
_L=pickle.load(open(AQ+'/torres_sitios.pkl','rb'))['S'];HOLO=[]
for S in _L:
    r=S['m'].minimum_rotated_rectangle.exterior.coords;S['ancho']=min(np.hypot(r[0][0]-r[1][0],r[0][1]-r[1][1]),np.hypot(r[2][0]-r[1][0],r[2][1]-r[1][1]));h=dict(rosedal=rosedal,miguelete=miguelete,invernadero=invernadero,monte=monte)[S['n']](S);print(S['n'],'alto',round(h),'ancho manzana',round(S['ancho']),{l:sum(len(v[0]) for (k,l_),v in G.items() if l_==l and k==sec)*2 for l in(0,1,2)})
Z_=lambda a,b,zt=650:(lambda f:'%d_%d'%(int((f(a,130)+1300)//zt),int((f(b,170)+2300)//zt)))(lambda i,t:(i+.5*np.sign(i))*t)
out=[]
for (k,ld),(p,u,c) in sorted(G.items()):
    if not p:continue
    p=np.array(p,float).reshape(-1,3);u=np.clip(np.array(u),0,1);c=np.clip(np.array(c),0,255).astype('u1').reshape(-1,3);n=len(p)//4;ix=(np.arange(n)[:,None]*4+[0,1,2,0,2,3]).reshape(-1,3);V=p[ix];ix=ix[np.linalg.norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),axis=1)>1e-4]
    assert np.isfinite(p).all();cl=k[1:]
    if ld==2:cl='tz'+Z_(*map(int,k[2:].split('_')))
    out.append((0,cl,ld,p,np.round(u.reshape(-1,2)*65535).astype('u2'),c,ix))
p=np.array([a for a,_ in AGUA]).reshape(-1,3);u=np.array([b for _,b in AGUA]).reshape(-1,2);n=len(AGUA);out.append((16,'cascadas',0,p,np.round(u*[1/16.,1/64.]*65535).clip(0,65535).astype('u2'),np.full((len(p),3),255,'u1'),(np.arange(n)[:,None]*4+[0,1,2,0,2,3]).reshape(-1,3)))
p=np.array(VID).reshape(-1,3);out.append((17,'vidrio',0,p,None,np.full((len(p),3),255,'u1'),np.arange(len(p)).reshape(-1,3)))
pickle.dump(dict(out=out,fut=FUT,muros=MUR),open(AQ+'/torres.pkl','wb'));print('luces',len(FUT),'agua',len(AGUA),'vidrio',len(VID),'muros',len(MUR))
