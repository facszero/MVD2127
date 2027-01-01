# Nicaragua entre Acevedo Díaz y Duvimioso Terra: pinta cada frente por código (color, relieve y luz) y arma un atlas propio.
# Las láminas de Fernando sirven de referencia para vanos, materiales y colores; no se pega ningún píxel de ellas.
# Coordenadas: píxeles de los recortes (N0..S2) de cada lámina; se llevan a metros con el ancho y la altura medidos.
import os,pickle,numpy as np,cv2
from scipy import ndimage as nd
AQ=os.path.dirname(os.path.abspath(__file__));REF=os.environ.get('LAMINAS','/home/claude/datos/tcr/laminas');PM=96;SS=2;R=PM*SS
IM={k:cv2.imread(f'{REF}/{k}.png')[:,:,::-1].astype(np.float32) for k in 'NSWEFG' if os.path.exists(f'{REF}/{k}.png')}
CR={'N':((40,740,1440),(750/1700,750/1700,732/1700),210),'W':((0,720,1440),(732/1700,)*3,40),'E':((0,720,1440),(732/1700,)*3,260)};CR['S']=CR['N'];CR['F']=((0,720,1440),(732/1700,)*3,260);CR['G']=((0,720,1440),(732/1700,)*3,180) # F0 arranca en y=40
def ori(c,X,Y): # recorte numerado, u 'o' para los píxeles de la lámina entera
    if c[1]=='o':return X,Y
    o,k,y=CR[c[0]];i=int(c[1]);y=40 if c=='F0' else y;return o[i]+k[i]*X,y+k[i]*Y
RG=np.random.default_rng(23)
def ruido(h,w,e,s=0):
    a=np.random.default_rng(s).normal(size=(max(2,int(h/e)+2),max(2,int(w/e)+2))).astype(np.float32);return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
class F:
    def __init__(s,nom,W,H,c,x0,x1,yt,yb):
        s.nom,s.W,s.H=nom,W,H;s.c=c;s.x0,_=ori(c,x0,0);s.x1,_=ori(c,x1,0);_,s.yt=ori(c,0,yt);_,s.yb=ori(c,0,yb);s.h_,s.w_=int(H*R),int(W*R);s.C=np.full((s.h_,s.w_,3),200,np.float32);s.Z=np.zeros((s.h_,s.w_),np.float32);s.E=np.zeros((s.h_,s.w_),np.float32);s.hue=[];s.caj=[];s.n=zlib_(nom)
    def m(s,X0,X1,Y0,Y1,c=None): # a metros: izquierda, derecha, abajo, arriba
        c=c or s.c;a,t=ori(c,X0,Y0);b,d=ori(c,X1,Y1);k=s.W/(s.x1-s.x0);v=s.H/(s.yb-s.yt);return max(0,(a-s.x0)*k),min(s.W,(b-s.x0)*k),max(0,(s.yb-d)*v),min(s.H,(s.yb-t)*v)
    def col(s,X0,X1,Y0,Y1,c=None,q=60): # color de referencia: el tono medio de esa zona de la lámina
        c=c or s.c;a,t=ori(c,X0,Y0);b,d=ori(c,X1,Y1);p=IM[c[0]][int(t):max(int(t)+2,int(d)),int(a):max(int(a)+2,int(b))].reshape(-1,3);l=p.mean(1);return p[l>=np.percentile(l,q-45)].mean(0) if len(p)>8 else p.mean(0)
    def sl(s,b):x0,x1,y0,y1=b;return slice(max(0,int(round((s.H-y1)*R))),min(s.h_,int(round((s.H-y0)*R)))),slice(max(0,int(round(x0*R))),min(s.w_,int(round(x1*R))))
    def pon(s,b,C,z=0,Z=None):
        i,j=s.sl(b);h,w=i.stop-i.start,j.stop-j.start
        if h<1 or w<1:return
        s.C[i,j]=C[:h,:w] if isinstance(C,np.ndarray) and C.ndim==3 else np.asarray(C,np.float32)
        s.Z[i,j]=z+(Z[:h,:w] if Z is not None else 0);s.E[i,j]=0
    def tam(s,b):i,j=s.sl(b);return max(1,i.stop-i.start),max(1,j.stop-j.start)
    # ---- materiales
    def revoque(s,b,c,z=0,rug=.0,mancha=1.):
        h,w=s.tam(b);s.n+=1;g=ruido(h,w,R*.9,s.n)*.022*mancha+ruido(h,w,R*.22,s.n+1)*.015*mancha+ruido(h,w,R*.02,s.n+2)*.022;Z=ruido(h,w,R*.02,s.n+2)*.0015
        if rug:t=np.sin(ruido(h,w,R*.055,s.n+3)*3.2);g+=t*.085*rug;Z=Z+t*.007*rug
        s.pon(b,np.asarray(c,np.float32)*(1+g[...,None]),z,Z)
    def ladrillo(s,b,c,junta,z=0,bw=.235,bh=.068,var=.13,vert=False,j_=.011):
        h,w=s.tam(b);s.n+=1;yy,xx=np.mgrid[0:h,0:w]/R
        if vert:yy,xx=xx,yy
        f=(yy//bh).astype(int);xs=xx+(f%2)*bw/2;k=(xs//bw).astype(int);r=np.random.default_rng(s.n).normal(size=(997,)).astype(np.float32);v=r[(f*131+k*17)%997];fy,fx=yy%bh,xs%bw;mo=(fy<j_)|(fx<j_);g=ruido(h,w,R*.03,s.n)*.05
        C=np.asarray(c,np.float32)*(1+v*var+g)[...,None];C[mo]=np.asarray(junta,np.float32)*(1+g[mo])[:,None];s.pon(b,C,z,np.where(mo,-.008,v*.0015).astype(np.float32))
    def piedra(s,b,cs,junta,z=0,a=.34,al=.2,irr=.35,apl=1.): # lajas o sillares: celdas de Voronoi estiradas
        h,w=s.tam(b);s.n+=1;g=np.random.default_rng(s.n);nx,ny=int(w/R/a)+3,int(h/R/al)+3;P=np.array([((i+.5*(j%2)+g.uniform(-irr,irr)-1)*a,(j+g.uniform(-irr,irr)*.6-1)*al) for j in range(ny) for i in range(nx)],np.float32)
        from scipy.spatial import cKDTree
        yy,xx=np.mgrid[0:h,0:w]/R;e=a/al;Q=np.c_[xx.ravel(),yy.ravel()*e];Q[:,0]+=(ruido(h,w,R*.12,s.n)*.012).ravel();d,i=cKDTree(np.c_[P[:,0],P[:,1]*e]).query(Q,2,p=3.5 if irr<.3 else 2.4,workers=-1);bo=((d[:,1]-d[:,0])<.026).reshape(h,w);i=i[:,0].reshape(h,w);cs=np.asarray(cs,np.float32);K=cs[g.integers(len(cs),size=len(P))]*(1+g.normal(size=(len(P),1))*.1).astype(np.float32)
        t=ruido(h,w,R*.05,s.n+4)*.06+ruido(h,w,R*.015,s.n+5)*.05;C=K[i]*(1+t)[...,None];C[bo]=np.asarray(junta,np.float32);s.pon(b,C,z,np.where(bo,-.014,g.normal(size=len(P))[i]*.004+t*.05).astype(np.float32)*apl)
    def azulejo(s,b,c,junta,a=.15,al=.15,z=0,var=.05):
        h,w=s.tam(b);s.n+=1;yy,xx=np.mgrid[0:h,0:w]/R;v=np.random.default_rng(s.n).normal(size=997)[((yy//al).astype(int)*57+(xx//a).astype(int)*13)%997].astype(np.float32);mo=((yy%al)<.007)|((xx%a)<.007);C=np.asarray(c,np.float32)*(1+v*var)[...,None];C[mo]=junta;s.pon(b,C,z,np.where(mo,-.004,0).astype(np.float32))
    def tablas(s,b,c,n,vert=True,z=0,var=.05,j_=.008): # tablas o varillas
        h,w=s.tam(b);s.n+=1;yy,xx=np.mgrid[0:h,0:w]/R;t=xx if vert else yy;L=(w if vert else h)/R/n;k=(t//L).astype(int);f=t%L;v=np.random.default_rng(s.n).normal(size=997)[k*7%997].astype(np.float32);g=ruido(h,w,R*.015,s.n);g=nd.uniform_filter1d(g,int(R*.35),axis=0 if vert else 1)*.13;mo=(f<j_)|(f>L-j_*.5);C=np.asarray(c,np.float32)*(1+v*var+g)[...,None];C[mo]*=.5;s.pon(b,C,z,np.where(mo,-.01,0).astype(np.float32))
    def celosia(s,b,c,z=0,p=.045,marco=.06): # persiana de tablillas
        x0,x1,y0,y1=b;s.revoque(b,c,z,0,.5);b=(x0+marco,x1-marco,y0+marco*1.3,y1-marco*1.3);h,w=s.tam(b);f=(np.mgrid[0:h,0:w][0]/R)%p/p;C=np.asarray(c,np.float32)*(1.06-.5*f)[...,None];s.pon(b,C.astype(np.float32),z-.01,(-.012*f).astype(np.float32))
    def vidrio(s,b,z=0,cort=.0,luz=True,c=(44,52,58)):
        h,w=s.tam(b);s.n+=1;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);g=1+.35*(1-yy/h)+ruido(h,w,R*.5,s.n)*.12;C=np.asarray(c,np.float32)*g[...,None]
        if cort:pl=.5+.5*np.sin(xx/R*2*np.pi/.11+ruido(h,w,R*.3,s.n)*1.5);K=np.asarray((196,194,186),np.float32)*(.72+.28*pl)[...,None];C=C*(1-cort)+K*cort
        s.pon(b,C,z);i,j=s.sl(b)
        if luz:s.E[i,j]=(.75 if cort else .55)*(1-.35*yy/h)
    def rollo(s,b,c,z=0,p=.055):
        h,w=s.tam(b);f=(np.mgrid[0:h,0:w][0]/R)%p/p;s.pon(b,(np.asarray(c,np.float32)*(1.03-.2*f**3)[...,None]).astype(np.float32),z,(-.006*f**4).astype(np.float32))
    def marco(s,b,c,g=.07,z=.03,aba=True):
        x0,x1,y0,y1=b
        for k in((x0-g,x1+g,y1,y1+g),(x0-g,x0,y0,y1),(x1,x1+g,y0,y1))+(((x0-g*1.5,x1+g*1.5,y0-g,y0),) if aba else ()):s.revoque((max(0,k[0]),min(s.W,k[1]),max(0,k[2]),min(s.H,k[3])),c,z,0,.6)
    def barras(s,b,c,px,py=None,g=.016): # reja pintada, con su sombra detrás
        x0,x1,y0,y1=b;c=np.asarray(c,np.float32)
        for so in(1,0):
            o=.022 if so else 0
            for x in np.linspace(x0+g/2,x1-g/2,max(2,int(round((x1-x0)/px))+1)):
                i,j=s.sl((x-g/2+o,x+g/2+o,y0-o,y1-o));s.C[i,j]=s.C[i,j]*.55 if so else c
                if not so:s.Z[i,j]+=.03;s.E[i,j]=0
            for y in (np.linspace(y0+g,y1-g,max(2,int(round((y1-y0)/py))+1)) if py else (y0+g,y1-g)):
                i,j=s.sl((x0,x1,y-g*.6-o,y+g*.6-o));s.C[i,j]=s.C[i,j]*.55 if so else c
                if not so:s.Z[i,j]+=.03;s.E[i,j]=0
    def puerta(s,b,c,z=0,hojas=1,tab=3,mont=0): # puerta de tableros
        x0,x1,y0,y1=b;s.revoque(b,c,z,0,.6);w=(x1-x0)/hojas;yt=y1-mont
        if mont:s.vidrio((x0+.05,x1-.05,yt+.03,y1-.05),z-.02)
        for h in range(hojas):
            a,e=x0+w*h,x0+w*(h+1);i,j=s.sl((e-.006,e+.006,y0,yt));s.C[i,j]*=.45 if h<hojas-1 else 1;H=(yt-y0-.12)/tab
            for t in range(tab):q=(a+.1*min(1,w),e-.1*min(1,w),y0+.1+H*t,y0+.04+H*(t+1));s.revoque(q,np.asarray(c)*.8,z-.012,0,.5);s.revoque((q[0]+.03,q[1]-.03,q[2]+.03,q[3]-.03),np.asarray(c)*1.04,z,0,.5)
        i,j=s.sl((x1-.13,x1-.09,y0+.95,y0+1.08));s.C[i,j]=(150,130,80)
    def manchas(s,k=1.):
        # chorreaduras debajo de cada saliente, humedad arriba y zócalo sucio
        h,w=s.h_,s.w_;ZB=cv2.GaussianBlur(s.Z,(0,0),R*.03);bor=np.clip(np.roll(ZB,int(R*.05),0)-ZB,0,.1)*10;bor[:int(R*.05)]=.5;col=np.clip(ruido(1,w,R*.05,s.n+9)[0]*.5+ruido(1,w,R*.3,s.n+8)[0]*.45,0,1.6);D=np.zeros((h,w),np.float32);v=np.zeros(w,np.float32);de=np.exp(-1/(R*.55))
        for y in range(h):v=np.maximum(v*de,np.minimum(bor[y],1)*col);D[y]=v
        D=cv2.GaussianBlur(D,(0,0),R*.012);pie=np.exp(-(h-np.arange(h))/(R*.22))[:,None]*(.6+.3*ruido(h,w,R*.25,s.n+7));s.C*=(1-np.clip(D*.34*k+pie*.3*k,0,.6))[...,None]
    def hollin(s,b,f=.5,c=(64,62,56)): # verdín y hollín en pretiles
        i,j=s.sl(b);h,w=i.stop-i.start,j.stop-j.start;m=np.clip(f+ruido(h,w,R*.16,s.n+11)*.28+ruido(h,w,R*.04,s.n+12)*.16,0,.92)[...,None];s.n+=1;s.C[i,j]=s.C[i,j]*(1-m)+np.asarray(c,np.float32)*m
    def hueco(s,b,d):s.hue.append((*b,d))
    def caja(s,b,d,**k):s.caj.append((*b,d,k))
    def linea(s,P,c,g=.012):cv2.polylines(s.C,[np.array([[x*R,(s.H-y)*R] for x,y in P],np.int32)],False,tuple(float(v) for v in c),max(1,int(g*R)),cv2.LINE_AA)
    def fin(s,k=1.):
        s.manchas(k);Z=s.Z.copy()
        for a,b,c,d,e in s.hue:i,j=s.sl((a,b,c,d));Z[i,j]-=min(e,.12)
        for a,b,c,d,e,_ in s.caj:i,j=s.sl((a,b,c,d));Z[i,j]+=min(e,.15)
        ao=np.clip(cv2.GaussianBlur(Z,(0,0),R*.06)-Z,0,.1)*3.6+np.clip(cv2.GaussianBlur(Z,(0,0),R*.2)-Z,0,.12)*1.6;s.C*=(1-np.clip(ao,0,.5))[...,None]
        g=lambda a:cv2.resize(a,(s.w_//SS,s.h_//SS),interpolation=cv2.INTER_AREA);z=g(s.Z);gy,gx=np.gradient(z*PM);n=np.dstack([-gx,-gy,np.ones_like(z)*1.]);n/=np.linalg.norm(n,axis=2,keepdims=True);return np.clip(g(s.C),0,255).astype('u1'),((n*.5+.5)*255).astype('u1'),np.clip(g(s.E),0,1)
def zlib_(t):import zlib;return zlib.crc32(t.encode())%90000
L=[];PLA={}
def frente(nom,W,H,c,x0,x1,yt,yb):f=F(nom,W,H,c,x0,x1,yt,yb);L.append(f);return f
BL=np.array((226,224,218.));NE=np.array((34,34,36.));HI=np.array((52,50,50.))
def vent(f,b,tipo,c,d=.14,mc=None,g=.07,**k): # vano completo
    if mc is not None:f.marco(b,mc,g)
    x0,x1,y0,y1=b
    if tipo=='celosia':
        n=k.get('hojas',2);w=(x1-x0)/n
        for h in range(n):f.celosia((x0+w*h+.004,x0+w*(h+1)-.004,y0,y1),c)
    elif tipo=='rollo':f.rollo(b,c)
    elif tipo=='vidrio':
        f.vidrio(b,0,k.get('cort',0));m=k.get('m',(1,1));gg=.045
        f.revoque((x0,x0+gg,y0,y1),c,.02,0,.4);f.revoque((x1-gg,x1,y0,y1),c,.02,0,.4);f.revoque((x0,x1,y0,y0+gg),c,.02,0,.4);f.revoque((x0,x1,y1-gg,y1),c,.02,0,.4)
        for i in range(1,m[0]):x=x0+(x1-x0)*i/m[0];f.revoque((x-gg/2,x+gg/2,y0,y1),c,.02,0,.4)
        for i in range(1,m[1]):y=y0+(y1-y0)*i/m[1];f.revoque((x0,x1,y-gg/3,y+gg/3),c,.02,0,.4)
    elif tipo=='puerta':f.puerta(b,c,0,k.get('hojas',1),k.get('tab',3),k.get('mont',0))
    elif tipo=='tablas':f.tablas(b,c,k['n'],k.get('vert',True))
    elif tipo=='oscuro':f.revoque(b,c)
    if k.get('reja') is not None:f.barras(b,k['reja'],k.get('px',.12),k.get('py'))
    f.hueco(b,d)
# =================== VEREDA NORTE
def n1():
    f=frente('N1',9.2,6.3,'N0',65,598,170,718);m=f.m;ro=f.col(280,450,205,250);bl=f.col(120,170,420,640)*1.02
    f.revoque((0,9.2,0,6.3),bl);f.revoque(m(65,598,672,718),ro*.95,.04);f.revoque(m(65,598,328,345),ro,.05)
    f.revoque(m(65,598,195,262),ro,.0);f.revoque(m(65,598,262,295),ro*1.03,.06);f.revoque(m(275,455,170,258),ro*1.04,.05)
    for a,b in((85,255),(470,525),(540,590)):x=m(a,b,203,250);f.revoque(x,ro*.86,-.02);f.revoque((x[0]+.06,x[1]-.06,x[2]+.06,x[3]-.06),ro*1.03,0)
    f.caja(m(65,598,262,295),.24);f.caja(m(275,455,170,262),.32);f.caja(m(65,598,328,345),.07);f.caja(m(65,598,672,718),.05)
    for a in(262,428):b=m(a,a+28,282,335);f.revoque(b,bl,.05);f.caja(b,.24);f.linea([(b[0]+.1,b[2]+.1),(b[0]+.25,b[2]+.35),(b[0]+.12,b[3]-.06)],bl*.7,.03)
    # friso: guirnaldas y medallón
    x0,x1,y0,y1=m(95,590,297,326);yc=(y0+y1)/2
    for x in np.arange(x0+.2,x1,.34):
        if abs(x-(x0+x1)/2)>.55:t=np.linspace(0,5.5,14);f.linea([(x+.1*np.cos(v)*(1-v/8),yc+.085*np.sin(v)*(1-v/8)) for v in t],bl*.74,.022)
    f.linea([((x0+x1)/2+.26*np.cos(t),yc+.13*np.sin(t)) for t in np.linspace(0,6.3,24)],bl*.68,.03)
    for a,b in((192,272),(317,397),(456,538)):
        y=m(a-16,b+16,388,672);f.revoque(y,bl*1.02,.035);k=m((a+b)/2-14,(a+b)/2+14,350,400);f.revoque(k,bl*1.04,.07);f.caja(k,.1)
        for s_ in(-1,1):xx=(k[0]+k[1])/2;f.linea([(xx+s_*(.2+.22*t),k[2]+.18+.05*np.sin(t*9)) for t in np.linspace(0,1,10)],bl*.76,.025)
    for a,b in((192,272),(456,538)):
        vent(f,m(a,b,403,588),'celosia',f.col(a+8,b-8,420,570),.16);f.revoque(m(a-22,b+22,590,604),bl*1.04,.07);f.caja(m(a-22,b+22,590,604),.16)
        p=m(a-17,b+13,606,670);f.revoque(p,bl*.5,-.03);f.revoque((p[0],p[1],p[2],p[2]+.1),bl,.03)
        for x in np.linspace(p[0]+.1,p[1]-.1,7):
            for w,y_ in((.1,.16),(.17,.3),(.1,.46),(.07,.58)):f.revoque((x-w/2,x+w/2,p[2]+y_*(p[3]-p[2])*1.0,p[2]+min(1,y_+.17)*(p[3]-p[2])),bl*(1.03 if w>.12 else .92),.03,0,.3)
        f.reja=getattr(f,'reja',[])+[m(a-20,b+16,453,590)]
    d=m(317,397,403,708);vent(f,d,'puerta',f.col(325,390,430,690),.2,hojas=2,tab=4,mont=.02,reja=HI,px=.17,py=1.1);f.revoque((d[0],d[1],0,d[2]),(205,203,198),.03)
    f.revoque(m(80,150,395,655),bl*1.01,.02);f.hollin(m(65,598,170,295),.1)
    PLA['N1']=ro,bl;return f.fin(.9)
def n2():
    f=frente('N2',8.1,6.3,'N0',598,1040,182,718);m=f.m;be=f.col(725,920,300,400);br=np.array((116,62,34.))
    f.revoque((0,8.1,0,6.3),be);f.revoque(m(598,1040,182,196),(150,148,142),.04);f.caja(m(598,1040,182,196),.09)
    f.ladrillo(m(598,1040,478,676),br,(58,34,24),0,.2,.1,.16);f.azulejo(m(598,833,675,718),(196,180,146),(150,138,112),.1,.3)
    for a,b in((630,720),(928,1010)):vent(f,m(a,b,265,362),'vidrio',(170,172,178),.1,cort=.75,m=(2,1),reja=(120,124,134),px=.11)
    for a in(757,858):vent(f,m(a,a+33,267,290),'vidrio',NE,.1,m=(3,1))
    vent(f,m(630,797,535,652),'vidrio',BL,.12,BL,.05,cort=.6,m=(2,1),reja=BL,px=.14,py=.3);vent(f,m(833,880,535,712),'puerta',(70,52,44),.3,BL,.05,tab=3,reja=BL,px=.11,py=.8)
    g=m(895,1013,535,714);vent(f,g,'puerta',(232,232,230),.12,BL*.97,.05,hojas=2,tab=1)
    for k in range(3):w=(g[1]-g[0]-.1)/3;f.vidrio((g[0]+.05+w*k+.02,g[0]+.05+w*(k+1)-.02,g[3]-.26,g[3]-.06))
    b=m(590,1043,432,478);f.ladrillo(b,br*1.12,(60,36,26),0,.13,.12,.2);f.caja(b,.42)
    f.linea([(x,3.35-1.1*(1-(2*x/8.1-1)**2)*.55+(.7 if x>7 else 0)*0) for x in np.linspace(0,8.1,30)],NE,.022);return f.fin()
def n3():
    f=frente('N3',8.9,5.5,'N0',1040,1412,235,715);m=f.m;gr=f.col(1180,1290,250,290);st=f.col(1060,1390,345,370)
    f.revoque((0,8.9,0,5.5),st,0,.1);f.piedra(m(1040,1412,375,715),[(176,158,124),(160,142,108),(188,170,136),(150,136,110),(170,150,112)],(120,108,86),0,.42,.2,.12)
    f.revoque(m(1040,1412,235,300),gr,0,.15);f.revoque(m(1040,1412,300,325),gr*.95,.06);f.caja(m(1040,1412,302,324),.26);f.caja(m(1040,1412,235,246),.08)
    for a in(1053,1157,1290,1388):b=m(a,a+20,228,300);f.revoque(b,gr*1.04,.05);f.caja(b,.1)
    f.hollin(m(1040,1412,235,325),.42)
    for a,b,y0,y1 in((1080,1142,400,498),(1210,1272,400,700),(1315,1382,397,645)):
        x=m(a-9,b+9,y0-8,y0);f.revoque(x,st*1.1,.05);k=m((a+b)/2-9,(a+b)/2+9,368,402);f.revoque(k,st*1.12,.09);f.caja(k,.12)
    vent(f,m(1080,1142,400,498),'vidrio',BL,.14,BL*.95,.05,cort=.7,m=(2,2),reja=BL,px=.16,py=.35)
    vent(f,m(1057,1168,540,710),'puerta',f.col(1065,1160,560,690),.1,hojas=2,tab=2)
    b=m(1210,1272,400,700);vent(f,b,'puerta',(176,178,180),.16,hojas=2,tab=2,mont=.5,reja=BL,px=.15,py=.9)
    b=m(1315,1382,397,645);vent(f,b,'celosia',(200,200,196),.14,reja=BL,px=.16,py=1.3)
    for k in range(4):xx=b[0]+(b[1]-b[0])*(k+.5)/4;f.linea([(xx+.11*np.cos(t),b[2]+.35+.22*np.sin(t)) for t in np.linspace(0,6.3,16)],BL,.018)
    f.linea([(x,3.9+.05*np.sin(x*3)) for x in np.linspace(0,8.9,12)],NE,.02);return f.fin(1.3)
def n4():
    f=frente('N4',9.1,7.7,'N1',-174,303,52,718);m=f.m;az=f.col(20,110,345,425);os_=f.col(20,120,675,712);ma=f.col(10,115,225,320)
    f.revoque((0,9.1,0,7.7),az);f.revoque(m(-174,303,668,718),os_,.02);f.caja(m(-174,140,668,718),.04)
    for a,b in((-168,-88),(33,140)):
        x=m(a,b,497,627);n=int((x[1]-x[0])/.09)
        for k in range(n):f.revoque((x[0]+k*.09,x[0]+k*.09+.05,x[2],x[3]),az*1.06,.02,0,.3)
    v=m(-86,30,497,627);vent(f,v,'celosia',ma*.8,.14,az*1.03,.06,hojas=3);f.reja=[m(-91,35,495,640)]
    d=m(145,275,495,715);vent(f,d,'oscuro',(52,54,58),.2,(70,74,80),.06);xm=(d[0]+d[1])/2
    for cx in((d[0]+xm)/2,(xm+d[1])/2):
        for cy in np.linspace(d[2]+.5,d[3]-.45,3):
            for t0 in np.arange(0,6.28,np.pi/3):f.linea([(cx+.34*np.sin(t*np.pi)*np.cos(t0+(t-.5)*.9)*1.1,cy+.38*np.sin(t*np.pi)*np.sin(t0+(t-.5)*.9)*1.1) for t in np.linspace(0,1,9)],(98,102,108),.02)
    f.barras(d,(40,42,46),(xm-d[0]),None,.05)
    for a in(195,227,259):b=m(a,a+11,172,440);f.revoque(b,np.array((104,146,160.)),.03);f.caja(b,.05)
    # cuerpo volado, con un tramo central más salido
    q=m(-171,163,112,436);f.caja(q,.62,lado=1);f.caja(m(-35,163,140,420),.84);f.revoque(m(-171,163,425,436),az*.45,.02);f.caja(m(-171,163,425,437),.68)
    for a,b,y0,y1,z in((-174,-35,165,190,.8),(-40,185,118,142,1.05),(185,303,140,154,.12)):x=m(a,b,y0,y1);f.revoque(x,os_*1.15,.05);f.caja(x,z)
    f.revoque(m(-35,163,52,118),os_*1.35);f.caja(m(-35,163,58,118),.55);f.revoque(m(163,303,85,140),os_*1.3);f.revoque(m(-174,-35,110,165),os_*1.4)
    for a,b,y0,y1 in((-106,-49,243,337),(0,122,212,325)):
        x=m(a,b,y0,y1);f.revoque(m(a-14,b+14,y0-28,y0-6),az*1.05,.05);f.tablas(x,ma*1.05,int((x[3]-x[2])/.06),False,-.03);f.marco(x,az*.8,.04,-.02)
    f.hollin(m(-174,303,52,118),.25);return f.fin(.7)
def n5():
    f=frente('N5',8.2,5.6,'N1',303,878,215,718);m=f.m;be=f.col(320,370,500,640);pa=f.col(390,460,240,275)
    f.revoque((0,8.2,0,5.6),be);f.revoque(m(303,878,222,288),pa);f.revoque(m(303,878,286,300),pa*1.03,.06);f.caja(m(303,690,286,300),.22);f.revoque(m(303,878,664,718),be*.97,.03)
    for a in(322,362,660,770,838):b=m(a,a+18,212,300);f.revoque(b,pa*1.04,.06);f.caja(b,.12)
    f.hollin(m(303,878,212,300),.34,(84,76,60))
    for a,b in((375,490),(553,652)):
        x=m(a,b,335,382);f.marco((x[0]+.05,x[1]-.05,x[2]+.05,x[3]-.05),be*1.05,.04,.03);f.linea([(x[0]+.1,x[2]+.1),(x[1]-.1,x[3]-.1)],be*.82,.02);f.linea([(x[0]+.1,x[3]-.1),(x[1]-.1,x[2]+.1)],be*.82,.02)
    for a,b,y0,y1,t in((378,473,420,618,'v'),(557,648,418,705,'p')):
        x=m(a,b,y0,y1);f.marco(x,be*1.05,.1,.05,t=='v')
        if t=='v':vent(f,x,'celosia',BL,.14,hojas=3,reja=BL,px=.15,py=.8)
        else:vent(f,x,'puerta',(196,202,208),.16,hojas=2,tab=2,mont=.85,reja=BL,px=.15,py=.75)
        i,j=f.sl((x[0]+.03,x[1]-.03,x[3]-.42,x[3]-.03));f.C[i,j]*=.45;f.barras((x[0]+.03,x[1]-.03,x[3]-.42,x[3]-.03),BL,.15)
        for s_ in(0,1): # ochavas del dintel
            k=int(.2*R);i0=int((f.H-x[3])*R);j0=int((x[0] if s_==0 else x[1])*R)
            for r in range(k):w=int((k-r));jj=slice(j0,j0+w) if s_==0 else slice(j0-w,j0);f.C[i0+r,jj]=be*1.02
    g=m(685,845,510,712);f.marco(g,be*1.05,.12,.05,False);vent(f,g,'tablas',f.col(700,830,530,700),.14,n=12)
    i,j=f.sl(((g[0]+g[1])/2-.008,(g[0]+g[1])/2+.008,g[2],g[3]));f.C[i,j]*=.35
    b=m(683,852,285,490);f.revoque(b,be*1.01);x=m(700,838,292,390);f.vidrio(x,0,.25);f.barras(x,(228,226,220),.13,.45);f.revoque(m(683,852,392,402),be*1.05,.05);f.bow=(b,.7);f.revoque(m(683,852,470,490),be*.9,.03);return f.fin(1.1)
def n6():
    f=frente('N6',8.5,6.3,'N1',878,1300,195,718);m=f.m;bl=f.col(1110,1270,350,390)
    LA=[(160,128,92),(138,112,86),(176,150,116),(120,104,88),(150,136,118),(170,120,80)]
    f.revoque((0,8.5,0,6.3),bl);f.piedra(m(878,1245,465,718),LA,(96,86,74),0,.42,.22,.4);f.revoque(m(1245,1300,465,718),f.col(1248,1258,480,530))
    for y0,y1,z in((400,416,.12),(416,445,.04),(446,464,.1)):x=m(878,1300,y0,y1);f.revoque(x,bl*.97,.03);f.caja(x,z)
    f.revoque(m(905,965,427,442),(120,112,86),.03);vent(f,m(1125,1222,273,343),'vidrio',NE,.12,NE,.03,m=(3,2))
    g=m(882,1018,537,713);vent(f,g,'tablas',(52,36,34),.16,(150,150,150),.05,n=7,vert=False)
    for y in np.linspace(g[2]+.08,g[3]-.08,7):f.revoque((g[0],g[1],y-.025,y+.025),(122,126,136),.03,0,.3)
    f.revoque(((g[0]+g[1])/2-.04,(g[0]+g[1])/2+.04,g[2],g[3]),(132,136,146),.04,0,.3)
    d=m(1040,1097,533,715);vent(f,d,'puerta',(60,38,34),.16,(90,76,66),.05,tab=3);f.vidrio((d[0]+.3,d[1]-.3,1.35,1.75),.01)
    vent(f,m(1118,1183,520,648),'vidrio',BL,.12,BL,.09,cort=.7);vent(f,m(1260,1299,540,705),'tablas',(188,30,32),.1,(200,196,186),.05,n=12,vert=False);i,j=f.sl(m(1262,1297,588,612));f.C[i,j]*=.3
    f.linea([(x,3.05) for x in(0,8.5)],NE,.03);f.hollin(m(878,1300,396,420),.25);return f.fin()
def n7():
    f=frente('N7',9.2,7.9,'N1',1330,1786,105,718);m=f.m;ve=f.col(1490,1520,230,330);o=np.array((46,84,64.));ba=f.col(1485,1530,560,660);br=np.array((72,42,36.))
    f.revoque((0,9.2,0,7.9),ve);f.revoque(m(1330,1786,430,718),ba);f.revoque(m(1330,1786,670,718),o*1.05,.03);f.caja(m(1330,1786,670,718),.04)
    f.revoque(m(1330,1786,105,140),o*.8,.05);f.caja(m(1330,1786,112,138),.34);f.revoque(m(1330,1786,180,200),o*1.1,.04);f.caja(m(1330,1786,180,198),.1);f.hollin(m(1330,1786,105,145),.4)
    for a,b in((1355,1530),(1605,1772)):
        x=m(a,b,145,175)
        for k in np.arange(x[0],x[1],.17):f.revoque((k,k+.08,x[2],x[3]),(40,56,48),-.03,0,.3)
    for a,b in((1385,1468),(1527,1607),(1655,1738)):
        x=m(a,b,210,395);f.marco(x,o,.11,.05,False);f.revoque(x,(40,34,34));t=(x[0],x[1],x[3]-.5,x[3]);f.revoque(t,ve*1.05,.01);i,j=f.sl((x[0]+.3,x[1]-.3,x[2],x[3]-.55));f.E[i,j]=.45;f.hueco(x,.22)
        for s_ in(0,1):w=.36;p=(x[0],x[0]+w,x[2],x[3]-.55) if s_==0 else (x[1]-w,x[1],x[2],x[3]-.55);f.celosia(p,br,.02)
    f.revoque(m(1330,1786,395,432),ve*.96,.03);f.revoque(m(1330,1786,436,452),o*.6,.02);f.caja(m(1330,1786,450,464),.1)
    f.bal=m(1335,1786,395,430)
    for a,b,y0 in((1342,1395,470),(1427,1480,535),(1553,1607,520)):
        x=m(a,b,y0,710);vent(f,x,'puerta',br,.2,ba*1.04,.07,hojas=2,tab=3,mont=.45 if y0<500 else 0);f.revoque((x[0],x[1],0,x[2]),(196,192,184),.04)
    a=m(1535,1640,470,518);f.revoque(a,o*1.0,.04);f.caja(a,.5)
    w=m(1658,1730,483,680);vent(f,w,'celosia',br*1.05,.16,ba*1.04,.07);f.reja=[m(1652,1752,608,682)]
    for a in(1410,1497,1625):x=m(a-7,a+7,548,566);f.revoque(x,(222,214,206),.01)
    f.linea([(x,3.72+.03*np.sin(4*x)) for x in np.linspace(0,9.2,20)],NE,.05);return f.fin(1.)
def n8():
    f=frente('N8',7.6,4.3,'N2',205,553,365,733);m=f.m;f.ladrillo((0,7.6,0,4.3),(124,96,80),(92,78,68),0,.24,.07,.14);f.revoque(m(205,553,365,378),(206,204,198),.04);f.caja(m(205,553,365,378),.07)
    f.ladrillo(m(205,553,455,476),(108,82,68),(84,70,60),.02,.07,.24);f.caja(m(205,553,455,476),.04)
    for a,b,y0,y1 in((238,337,553,667),(430,480,550,660)):x=m(a,b,y0,y1);f.marco(x,BL,.07);vent(f,(x[0],x[1],x[2]+.16,x[3]),'rollo',(232,232,230),.1);f.vidrio((x[0],x[1],x[2],x[2]+.16),-.02)
    vent(f,m(357,395,563,722),'puerta',(196,120,44),.14,BL,.05,tab=4);vent(f,m(497,545,550,725),'puerta',(38,48,62),.14,BL,.05,tab=1);f.revoque(m(374,390,536,556),BL,.03);return f.fin()
def n9():
    f=frente('N9',8.7,6.9,'N2',560,970,197,733);m=f.m;g=f.col(820,950,270,420);b_=f.col(600,780,655,690);f.revoque((0,8.7,0,6.9),g,0,0,2.2);f.revoque(m(560,970,462,733),g*1.04,0,0,2.2);f.revoque(m(560,970,650,733),b_,0,0,2.4)
    f.revoque(m(560,970,197,245),g*.55,.03);f.hollin(m(560,970,197,248),.55,(56,54,48));f.caja(m(560,970,222,244),.2);f.caja(m(560,970,197,206),.12);f.revoque(m(560,970,440,458),g*.9,.04);f.caja(m(560,970,442,457),.1);f.revoque(m(590,790,640,651),g*1.1,.05);f.caja(m(590,790,640,651),.1)
    for a,b in((662,713),(752,808)):
        x=m(a,b,298,366);vent(f,x,'vidrio',(200,200,194),.16,g*1.08,.05);p=(x[0],x[0]+.3,x[2],x[3]);f.celosia(p,(214,214,208),.03)
    for a,b in((605,657),(717,778)):x=m(a,b,520,640);vent(f,x,'vidrio',(206,206,200),.14,BL*.94,.05,m=(2,1),reja=(60,60,60),px=.14,py=.28);f.celosia((x[1]-.22,x[1],x[2],x[3]),(210,210,204),.03)
    for a,b in((800,845),(862,910),(928,970)):
        x=m(a,b,545,722);r=(x[1]-x[0])/2;xm=(x[0]+x[1])/2;y=x[3];cv2.ellipse(f.C,(int(xm*R),int((f.H-y)*R)),(int((r+.09)*R),int((r*.85+.09)*R)),0,180,360,tuple(map(float,BL)),-1);cv2.ellipse(f.C,(int(xm*R),int((f.H-y)*R)),(int(r*.86*R),int(r*.72*R)),0,180,360,(84.,96.,104.),-1);f.marco(x,BL*.97,.07,.03,False);vent(f,x,'puerta',(228,228,224),.1,tab=3)
    f.bow=(m(620,875,370,455),.85);f.revoque(m(620,875,370,455),g*.55,0,0,2.5);f.hollin(m(620,875,378,455),.5,(70,66,56));f.revoque(m(620,875,370,380),g*1.1,.03)
    f.aire=[m(700,738,478,512)];return f.fin(1.7)
def n10():
    f=frente('N10',10.,9.2,'N2',970,1625,58,733);m=f.m;bl=f.col(1330,1540,120,420);f.revoque((0,10,0,9.2),bl,0,0,.8)
    for y0,y1 in((122,258),(317,470)):
        x=m(988,1182,y0,y1);f.marco(x,NE,.04,.02)
        if y0<200:f.vidrio(x,0,.55);f.rollo((x[0],x[1],x[3]-.42,x[3]),(214,214,210))
        else:
            f.rollo(x,(222,222,218))
        for t in(0,.25,.5,.75,1):xx=x[0]+(x[1]-x[0])*t;f.revoque((xx-.03,xx+.03,x[2],x[3]),NE,.02,0,.3)
        f.barras((x[0],x[1],x[2],x[2]+.85),NE,.14);f.hueco(x,.16)
    f.revoque((m(1125,1140,205,250)),(226,226,226),.02);f.revoque(m(1140,1150,205,250),(40,70,170),.02);f.revoque(m(1150,1162,205,250),(190,40,44),.02)
    for y0,y1 in((120,202),(317,407)):vent(f,m(1202,1295,y0,y1),'vidrio',NE,.14,NE,.03,cort=.35,m=(3,2))
    x=m(1550,1613,470,495);f.revoque(x,NE,.03);f.revoque((x[0]+.3,x[1]-.1,(x[2]+x[3])/2-.05,(x[2]+x[3])/2+.05),BL,.03);P=np.array([[x[0]+.08,(x[2]+x[3])/2],[x[0]+.36,x[3]-.05],[x[0]+.36,x[2]+.05]]);cv2.fillPoly(f.C,[np.int32(np.c_[P[:,0]*R,(f.H-P[:,1])*R])],tuple(map(float,BL)))
    f.caja(x,.05);pi=np.array((170,136,106.));y=m(970,1625,512,733);f.piedra((0,10,0,y[3]),[pi,pi*1.05,pi*.95],pi*.86,0,1.1,.8,.1,.3);f.revoque((0,.5,0,y[3]),bl*.9)
    g=m(1007,1158,515,733);f.revoque(g,(38,38,42));f.barras(g,(18,18,20),.13,.7,.03)
    rg=np.random.default_rng(5)
    for k in range(16): # garabatos de aerosol, abstractos
        cx,cy=rg.uniform(3.2,6.1),rg.uniform(.5,2.5);c=[(186,62,44),(70,128,150),(54,44,48),(150,60,48)][k%4];t=np.linspace(0,1,16);f.linea([(cx+.3*np.sin(5*v+k)*v+.25*v,cy+.22*np.cos(7*v+k*2)) for v in t],c,.028)
    f.linea([(.25,0),(.25,y[3])],bl*.7,.03);return f.fin(.9)
# =================== VEREDA SUR (vista de frente: Duvimioso Terra a la izquierda)
def s1():
    f=frente('S1',10.4,6.4,'S2',1070,1500,112,742);m=f.m;bl=f.col(1120,1400,130,200);f.revoque((0,10.4,0,6.4),bl,0,0,.6)
    for a,b in((1125,1255),(1272,1400)):vent(f,m(a,b,213,325),'vidrio',BL,.12,BL,.05,cort=.45,m=(2,1),reja=BL,px=.13,py=.26)
    f.revoque(m(1118,1408,325,336),bl*1.03,.05);f.caja(m(1118,1408,325,336),.1);f.revoque(m(1070,1500,494,500),bl*.9,.03);f.aire=[m(a,a+62,385,430) for a in(1190,1275,1362)]
    for a,b in((1103,1405),(1430,1485)):x=m(a,b,503,705);f.revoque(x,bl*.8);f.hueco((*x[:2],x[2],x[3]),2.4)
    f.porche=[m(a,b,590,705) for a,b in((1103,1405),(1430,1485))];f.hollin(m(1070,1500,112,122),.2);return f.fin(.7)
def s1b(): # ochava y costado sobre Acevedo Díaz (lámina E)
    f=frente('S1b',8.4,6.4,'E0',100,712,105,718);m=f.m;be=f.col(480,700,290,420);f.revoque((0,8.4,0,6.4),be,0,0,1.4);f.revoque(m(100,470,440,718),np.array((206,202,194.)));bl=np.array((204,200,192.))
    for y in(185,262,340,395):f.linea([(0,m(0,1,y,y+1)[2]),(8.4,m(0,1,y,y+1)[2])],be*.84,.02)
    for a,b in((205,332),(490,632)):vent(f,m(a,b,192,252),'vidrio',(70,68,64),.14,be*.9,.05,cort=.3,m=(3,1))
    f.revoque(m(388,712,445,718),bl,0,0,1.6);f.revoque(m(100,475,436,448),be*.8,.05);f.caja(m(100,475,436,448),.1)
    x=m(108,368,452,715);f.revoque(x,(52,92,112));g=np.random.default_rng(4)
    for k in range(60):a,b=g.uniform(x[0],x[1]),g.uniform(x[2],x[3]);f.revoque((a,min(x[1],a+.12),b,min(x[3],b+.1)),[(30,58,74),(90,140,160),(150,170,172)][k%3],0,0,.3)
    f.barras(m(108,368,515,715),(214,214,210),.17,1.1,.025);f.hueco(x,.5);f.revoque(m(370,388,450,712),(64,140,176),.02)
    vent(f,m(391,499,538,634),'vidrio',(120,118,112),.1,bl*.9,.04,cort=.4,reja=(150,146,138),px=.13,py=.14);vent(f,m(512,638,443,467),'vidrio',(60,58,54),.1,be*.86,.03,m=(2,1))
    b=m(524,683,546,713);f.tablas(b,(122,136,152),15);f.hollin((b[0],b[1],b[2]+1.2,b[3]),.02,(150,96,60));f.marco(b,be*.72,.05,.02,False);f.hueco(b,.12);return f.fin(1.2)
def s2():
    f=frente('S2',8.4,6.8,'S2',635,1070,85,745);m=f.m;g=f.col(840,885,210,280);gi=np.array((150,148,142.));f.revoque((0,8.4,0,6.8),g);f.revoque(m(635,1070,85,160),gi,0,0,2);f.hollin(m(635,1070,85,125),.25)
    for a,b in((698,830),(890,1015)):x=m(a,b,203,374);vent(f,x,'rollo',(216,212,202),.12,g*.8,.05)
    for a in(635,1047):b=m(a,a+22,160,400);f.revoque(b,gi,.03);f.caja(b,.5)
    b=m(635,1078,125,156);f.revoque(b,gi*1.06,.03);f.caja(b,1.05,lado=1);b=m(645,1078,372,412);f.revoque(b,gi*1.1,.03,0,2);f.caja(b,1.05,lado=1);f.bal=b
    vent(f,m(658,835,517,665),'vidrio',(170,170,168),.14,(70,72,74),.05,cort=.55,m=(2,1),reja=(205,205,202),px=.13,py=.42);x=m(907,1047,520,737);vent(f,x,'tablas',f.col(915,1040,540,720),.14,(74,72,70),.05,n=16)
    f.azulejo(m(635,905,670,745),(64,66,72),(44,46,50),.3,.28,.02);f.azulejo(m(1047,1070,670,745),(64,66,72),(44,46,50),.3,.28,.02);f.caja(m(635,905,670,745),.05);f.linea([(x_,3.35) for x_ in(0,8.4)],g*.6,.02);return f.fin(1.1)
def s3():
    f=frente('S3',8.4,5.6,'S2',155,635,190,742);m=f.m;r=f.col(430,470,300,620);p=f.col(160,460,690,735);oc=np.array((168,138,62.));pa=f.col(170,470,205,245)
    f.revoque((0,8.4,0,5.6),r,0,.75);f.revoque(m(155,635,683,742),p,.03,.4);f.caja(m(155,635,683,742),.05);f.revoque(m(155,488,190,253),pa,0,.3);f.revoque(m(155,488,253,278),pa*.95,.05);f.caja(m(155,488,255,277),.28);f.hollin(m(155,488,190,278),.34,(80,66,58))
    for a in(155,275,425):b=m(a,a+52,186,250);f.revoque(b,pa*1.03,.05,.2);f.caja(b,.12);f.hollin(b,.25,(80,66,58))
    n=m(190,265,430,675);f.revoque(n,r*.97,-.04,.75);f.hueco(n,.07)
    w=m(315,420,433,680);vent(f,w,'vidrio',oc*1.1,.14,oc*.9,.05,cort=.8,m=(2,3),reja=oc*1.15,px=.16,py=.85);d=m(475,540,520,735);vent(f,d,'puerta',oc,.16,oc*.55,.05,tab=2,reja=oc*1.1,px=.12,py=.9);f.revoque(m(475,635,414,424),r*.85,.04);f.caja(m(480,635,412,424),.06)
    f.linea([(0,3.55),(3,3.5),(5.8,3.3),(8.4,3.28)],NE,.02);return f.fin(1.3)
def s4():
    f=frente('S4',6.2,4.2,'S1',1355,1738,330,722);m=f.m;b_=f.col(1670,1730,500,690);g=f.col(1380,1460,345,400);f.revoque((0,6.2,0,4.2),b_,0,0,1.6);f.revoque(m(1355,1738,330,418),g,.02,0,2);f.hollin(m(1355,1738,330,418),.4);f.caja(m(1355,1738,402,420),.14)
    vent(f,m(1375,1443,485,712),'puerta',(92,36,32),.2,(168,164,154),.06,tab=3,reja=(60,56,56),px=.12,py=.9);x=m(1570,1652,483,622);vent(f,x,'celosia',(206,198,184),.12,b_*1.05,.07,hojas=3);f.revoque(m(1552,1668,626,638),b_*1.06,.05);f.caja(m(1552,1668,626,638),.1);f.linea([(0,3.5),(6.2,3.55)],NE,.02);return f.fin(1.5)
def s5():
    f=frente('S5',6.4,4.4,'S1',848,1355,325,722);m=f.m;a=f.col(1030,1095,520,610);f.revoque((0,6.4,0,4.4),a);f.revoque(m(848,1355,400,425),a*.9,.05);f.caja(m(848,1355,402,424),.2);f.hollin(m(848,1355,340,425),.14,(60,70,90));x=m(1085,1348,332,388);f.revoque(x,(30,44,84),-.05)
    for k in np.linspace(x[0]+.1,x[1]-.1,10):f.revoque((k-.07,k+.07,x[2],x[3]),a*1.05,.04)
    f.caja(m(1078,1355,322,334),.1)
    for p,q_ in((935,1015),(1235,1318)):x=m(p,q_,489,622);vent(f,x,'celosia',(222,222,216),.12,a*1.07,.1,hojas=3);f.revoque(m(p-20,q_+15,626,640),a*1.07,.05);f.caja(m(p-20,q_+15,626,640),.12)
    x=m(1110,1173,490,712);vent(f,x,'puerta',(226,228,228),.14,a*1.07,.08,tab=3,mont=.36);f.revoque((x[0]-.03,x[1]+.03,0,x[2]),(180,178,170),.05);f.revoque(m(1180,1210,485,645),a*1.05,.05);f.revoque(m(1075,1086,474,487),BL,.02)
    f.linea([(0,3.55),(6.4,3.5)],NE,.02);return f.fin(.9)
def s6():
    f=frente('S6',6.9,4.5,'S1',303,848,308,726);m=f.m;be=f.col(655,685,520,640);ma=np.array((122,92,52.));f.revoque((0,6.9,0,4.5),be);f.revoque(m(303,848,688,726),f.col(520,830,695,720),.03);f.caja(m(303,848,688,726),.04)
    for a,b in((403,502),(537,650),(687,792)):x=m(a,b,430,446);f.revoque(x,ma*.95,.05);f.caja(x,.12)
    vent(f,m(420,487,500,718),'tablas',ma,.18,ma*.9,.07,n=6);d=m(430,478,512,540);f.vidrio(d,.01);f.barras(d,NE,.1)
    for a,b in((553,628),(700,772)):vent(f,m(a,b,500,636),'celosia',ma*1.05,.14,ma*.95,.1,hojas=3)
    x=m(355,383,500,534);c=(int((x[0]+x[1])/2*R),int((f.H-(x[2]+x[3])/2)*R));cv2.circle(f.C,c,int(.21*R),tuple(map(float,ma)),-1,cv2.LINE_AA);cv2.circle(f.C,c,int(.16*R),(46.,58.,76.),-1,cv2.LINE_AA)
    f.hollin(m(303,848,308,345),.22);f.linea([(0,3.72),(6.9,3.68)],NE,.02);return f.fin(.9)
def s7():
    f=frente('S7',7.7,4.2,'S1',-57,303,340,726);m=f.m;f.revoque((0,7.7,0,4.2),f.col(20,260,380,480),0,1.15);f.revoque(m(-57,303,340,366),(118,114,106),.03,.3);f.caja(m(-57,303,340,364),.06);f.ladrillo(m(-57,303,505,686),(158,74,48),(112,62,46),0,.22,.055,.1);f.revoque(m(-57,303,493,505),BL,.04);f.caja(m(-57,303,493,505),.09)
    f.piedra(m(-57,303,685,726),[(112,108,92),(74,82,84),(140,130,104),(92,96,92)],(60,60,54),.02,.34,.22,.15);f.caja(m(-57,200,685,726),.05)
    x=m(10,142,512,615);vent(f,x,'vidrio',BL,.12,BL,.06,m=(2,1));f.barras((x[0]+.08,x[1]-.08,x[2]+.06,x[3]-.06),(24,26,28),.24,.15,.03);f.revoque(m(0,152,625,637),BL,.06);f.caja(m(0,152,625,637),.1)
    x=m(212,276,512,714);vent(f,x,'puerta',(232,232,230),.14,BL*.97,.09,tab=2,mont=.36);f.linea([(0,3.55),(7.7,3.5)],NE,.02);return f.fin(1.1)
def s8():
    f=frente('S8',12.8,4.2,'S0',815,1530,350,722);m=f.m;g=f.col(830,1060,405,480);f.revoque((0,12.8,0,4.2),g,0,.85,1.6);f.revoque(m(815,1530,350,384),g*.92,.03,.1,2);f.caja(m(815,1530,352,384),.08);f.hollin(m(815,1530,350,390),.35)
    f.ladrillo(m(815,1530,500,690),(176,142,92),(124,104,74),0,.26,.075,.15);f.ladrillo(m(815,1530,690,722),(168,136,90),(120,102,74),.02,.3,.085,.14,True);f.revoque(m(815,1530,494,502),(170,170,174),.04);f.caja(m(815,1530,494,502),.06)
    lj=(206,206,212);vent(f,m(977,1018,508,577),'vidrio',(54,54,60),.12,lj,.05,reja=NE,px=.12,py=.18)
    for a,b in((1098,1196),(1368,1468)):x=m(a,b,513,626);vent(f,x,'rollo',(196,192,188),.1,lj,.08);f.revoque(m(a-8,b+8,628,642),lj,.06);f.caja(m(a-8,b+8,628,642),.1)
    x=m(1254,1303,518,708);vent(f,x,'puerta',(226,226,224),.14,lj,.09,tab=2,mont=.32);f.revoque((x[0]-.05,x[1]+.05,0,x[2]),(120,116,108),.04);f.linea([(0,3.62),(6,3.58),(12.8,3.62)],NE,.022);return f.fin(1.3)
def s9():
    f=frente('S9',8.2,3.9,'S0',135,500,360,722);m=f.m;a=f.col(220,440,390,470);g=f.col(210,310,520,690);f.revoque((0,8.2,0,3.9),g,0,0,3);f.hollin((0,8.2,0,2.55),.22,(84,80,74));f.revoque(m(135,500,360,485),a,.03);f.caja(m(135,500,360,372),.06);f.revoque(m(135,500,478,486),a*.6,.04)
    vent(f,m(325,368,538,712),'puerta',(84,40,30),.16,(96,90,82),.04,tab=2);f.revoque(m(376,404,692,722),(92,104,98),.02);f.linea([(7.2,0),(7.2,3.9)],(50,50,52),.05);return f.fin(1.6)
def s9b(): # ochava azul hacia Duvimioso Terra
    f=frente('S9b',4.5,3.9,'S0',18,135,360,722);m=f.m;a=f.col(100,132,390,470);o=f.col(20,34,540,700);f.ladrillo((0,4.5,0,3.9),o,o*.7,0,.24,.1,.08);f.revoque(m(18,135,360,490),a,.03);f.caja(m(18,135,360,372),.06);vent(f,m(40,104,520,620),'vidrio',BL,.12,BL,.07,cort=.7,reja=BL,px=.13,py=.3)
    x=m(48,92,392,492);c=(int((x[0]+x[1])/2*R),int((f.H-(x[2]+x[3])/2)*R));cv2.ellipse(f.C,c,(int(.72*R),int(.5*R)),0,0,360,(206.,210.,214.),-1,cv2.LINE_AA);cv2.ellipse(f.C,c,(int(.58*R),int(.38*R)),0,0,360,tuple(map(float,a)),-1,cv2.LINE_AA);cv2.ellipse(f.C,c,(int(.3*R),int(.2*R)),0,0,360,(206.,210.,214.),-1,cv2.LINE_AA);return f.fin()
def s9m(): # muro pintado del pasaje: composición propia
    f=frente('S9m',5.,3.4,'S0',500,750,440,722);f.revoque((0,5,0,3.4),(38,38,46),0,0,2);g=np.random.default_rng(8)
    for k in range(9):cx,cy=g.uniform(.5,4.5),g.uniform(.6,2.9);c=[(52,110,140),(160,60,52),(190,150,60),(120,128,140)][k%4];cv2.circle(f.C,(int(cx*R),int((3.4-cy)*R)),int(g.uniform(.15,.42)*R),tuple(map(float,c)),int(.035*R) if k%3 else -1,cv2.LINE_AA)
    for k in range(26):
        x,y=g.uniform(.3,4.6),g.uniform(.4,3.);t=np.linspace(0,1,14);f.linea([(x+.5*v,y+.2*np.sin(8*v+k)) for v in t],[(200,196,188),(176,66,56),(70,140,170),(206,170,70)][k%4],.03)
    return f.fin(1.4)
def liso(nom,W,H,c,**k):f=frente(nom,W,H,'N0',0,100,0,100);f.revoque((0,W,0,H),c,0,k.get('rug',0),k.get('man',1.8));return f.fin(k.get('k',1.2)) if k.get('fin',1) else f.fin(0)
def vereda(): # baldosa de vainillas, 20 cm
    f=frente('VER',4.,4.,'N0',0,100,0,100);h,w=f.h_,f.w_;yy,xx=np.mgrid[0:h,0:w]/R;i,j=(yy//.2).astype(int),(xx//.2).astype(int);r=np.random.default_rng(3).normal(size=997).astype(np.float32)[(i*41+j*7)%997];a=((i+j)%2==0);t=np.where(a,xx,yy)%.05;s_=t<.011;jn=((yy%.2)<.005)|((xx%.2)<.005);C=np.full((h,w,3),(186,182,172),np.float32)*(1+r*.045+ruido(h,w,R*.5,4)*.05+ruido(h,w,R*.02,5)*.04)[...,None];C[s_]*=.8;C[jn]*=.74;f.C=C;f.Z=np.where(s_|jn,-.006,0).astype(np.float32);g=np.random.default_rng(6)
    for k in range(50):x,y=g.uniform(0,w),g.uniform(0,h);cv2.ellipse(f.C,(int(x),int(y)),(int(R*.05),int(R*.032)),g.uniform(0,180),0,360,tuple(float(v) for v in np.array((150,104,52))*g.uniform(.7,1.2)),-1,cv2.LINE_AA)
    return f.fin(0)
def corteza(): # plátano: placas claras y pardas
    f=frente('COR',2.,4.,'N0',0,100,0,100);h,w=f.h_,f.w_;a=ruido(h,w,R*.24,11)+.35*ruido(h,w,R*.07,12);b=ruido(h,w,R*.2,13)+.35*ruido(h,w,R*.06,14);y_=np.linspace(0,1,h)[:,None,None];C=np.full((h,w,3),(168,160,140),np.float32);C[a>.55]=(146,136,112);C[b>.7]=(190,184,166);C[(a>1.15)]=(128,116,94);C=cv2.GaussianBlur(C,(0,0),R*.006);f.C=C*(1+ruido(h,w,R*.02,15)*.05)[...,None];f.Z=(-a*.004).astype(np.float32);return f.fin(0)
def tierra():
    f=frente('TIE',1.5,1.5,'N0',0,100,0,100);f.revoque((0,1.5,0,1.5),(92,74,54),0,.6);g=np.random.default_rng(2)
    for k in range(90):x,y=g.uniform(0,f.w_),g.uniform(0,f.h_);cv2.ellipse(f.C,(int(x),int(y)),(int(R*.045),int(R*.03)),g.uniform(0,180),0,360,tuple(float(v) for v in np.array((156,108,54))*g.uniform(.6,1.25)),-1,cv2.LINE_AA)
    return f.fin(0)
def blanco():f=frente('BLA',.4,.4,'N0',0,100,0,100);f.C[:]=255;return f.fin(0)
LISOS=(('LAT',6.,6.,(196,190,178)),('GRI',6.,6.,(138,134,126)),('BLC',6.,6.,(220,218,212)),('AZO',6.,6.,(150,144,134)))
def atlas(FS,nom,lisos=LISOS,esc=1.):
    os.makedirs(AQ+'/nic',exist_ok=True);S=[]
    for g in FS:S.append((g(),L[-1]))
    for a in lisos:S.append((liso(*a),L[-1]))
    for g in(vereda,corteza,tierra,blanco):S.append((g(),L[-1]))
    if esc!=1:S=[(tuple(cv2.resize(k,(max(4,int(k.shape[1]*esc*getattr(f,'esc',1))),max(4,int(k.shape[0]*esc*getattr(f,'esc',1)))),interpolation=cv2.INTER_AREA) for k in t),f) for t,f in S]
    S=[((tuple(cv2.resize(k,(4080,k.shape[0]),interpolation=cv2.INTER_AREA) for k in t) if t[0].shape[1]>4080 else t),f) for t,f in S] # un muro más largo que el atlas se comprime a lo ancho
    A=4096;P=6;M={}
    if esc==1:
        od=sorted(range(len(S)),key=lambda i:-S[i][0][0].shape[0]);EST=[] # estantes: cada pieza va al primero donde entra
        for i in od:
            h,w=S[i][0][0].shape[:2]
            for e in EST:
                if e[2]+w+2*P<=A and h+2*P<=e[1]:break
            else:e=[sum(k[1] for k in EST),h+2*P,0];EST.append(e)
            M[i]=(e[2]+P,e[0]+P);e[2]+=w+2*P
    else: # rectángulos libres: aprovecha el hueco al costado de las piezas altas
        EST=[[0,0]];LI=[(0,0,A,A)]
        for i in sorted(range(len(S)),key=lambda i:-max(S[i][0][0].shape[0]*1.6,S[i][0][0].shape[1])):
            h,w=[k+2*P for k in S[i][0][0].shape[:2]];c=[(y+h,x,y) for x,y,a,b in LI if a>=w and b>=h];assert c,('no entra',S[i][1].nom,w,h);_,x,y=min(c);M[i]=(x+P,y+P);EST[0][1]=max(EST[0][1],y+h);N_=[]
            for a,b,c_,d in LI:
                if x>=a+c_ or x+w<=a or y>=b+d or y+h<=b:N_.append((a,b,c_,d));continue
                if x>a:N_.append((a,b,x-a,d))
                if x+w<a+c_:N_.append((x+w,b,a+c_-x-w,d))
                if y>b:N_.append((a,b,c_,y-b))
                if y+h<b+d:N_.append((a,y+h,c_,b+d-y-h))
            LI=[q for k,q in enumerate(N_) if not any(k!=m and q[0]>=o[0] and q[1]>=o[1] and q[0]+q[2]<=o[0]+o[2] and q[1]+q[3]<=o[1]+o[3] and (q!=o or k>m) for m,o in enumerate(N_))]
    AL_=sum(k[1] for k in EST);print(nom,'alto usado',AL_);assert AL_<=A;AH=int(np.ceil(AL_/256)*256);C=np.full((AH,A,3),128,'u1');N=np.full((AH,A,3),(128,128,255),'u1');E_=np.zeros((AH,A),np.float32);out={}
    for i,(x,y) in M.items():
        (c,n,e),f=S[i];h,w=c.shape[:2];s_=slice(y-P,y+h+P),slice(x-P,x+w+P);p=((P,P),(P,P));C[s_]=np.pad(c,(*p,(0,0)),'edge');N[s_]=np.pad(n,(*p,(0,0)),'edge');E_[s_]=np.pad(e,p,'edge');out[f.nom]=dict(W=f.W,H=f.H,uv=(x/A,y/AH,w/A,h/AH),hue=f.hue,caj=f.caj,**{k:getattr(f,k) for k in('reja','bow','bal','aire','porche','sil','bal2','toldo','marcos') if hasattr(f,k)})
    from PIL import Image
    a=(255*(1-.7*E_)).astype('u1');Image.fromarray(np.dstack([C,a])).save(AQ+f'/nic/color{nom}.png');Image.fromarray(N).save(AQ+f'/nic/normal{nom}.png');pickle.dump(out,open(AQ+f'/nic/datos{nom}.pkl','wb'));print('atlas',A,AH)
if __name__=='__main__':atlas((n1,n2,n3,n4,n5,n6,n7,n8,n9,n10,s1,s1b,s2,s3,s4,s5,s6,s7,s8,s9,s9b,s9m),'')
