# Acevedo Díaz entre Nicaragua y Miguelete: pinta los frentes con las mismas herramientas de nic_pinta.py.
# Los murales son composiciones propias en la gama de los reales; no se copia la obra de sus autores.
from nic_pinta import *
from PIL import Image,ImageDraw,ImageFont
TTF=os.environ.get('LETRA','/mnt/skills/examples/canvas-design/canvas-fonts/WorkSans-Bold.ttf')
def texto(f,b,t,col,n=1): # letrero centrado en la caja
    i,j=f.sl(b);h,w=i.stop-i.start,j.stop-j.start;im=Image.new('L',(w,h));d=ImageDraw.Draw(im);L_=t.split('|');s=int(h/len(L_)*.82)
    while s>6 and max(d.textlength(k,font=ImageFont.truetype(TTF,s)) for k in L_)>w*.94:s-=3
    F_=ImageFont.truetype(TTF,s)
    for k,a in enumerate(L_):d.text((w/2,h*(k+.5)/len(L_)),a,255,font=F_,anchor='mm')
    m=(np.asarray(im)/255.)[...,None];f.C[i,j]=f.C[i,j]*(1-m)+np.asarray(col,np.float32)*m
def px(f,P):return np.array([[x*R,(f.H-y)*R] for x,y in P],np.int32)
def poly(f,P,c,bor=None,g=.03):
    cv2.fillPoly(f.C,[px(f,P)],tuple(map(float,c)),cv2.LINE_AA)
    if bor is not None:cv2.polylines(f.C,[px(f,P)],True,tuple(map(float,bor)),max(1,int(g*R)),cv2.LINE_AA)
def hoja(f,x,y,l,a,w,c,bor=(20,26,34),ner=True): # hoja con nervadura
    t=np.linspace(0,1,14);e=np.sin(np.pi*t**.8)*w;k,s=np.cos(a),np.sin(a);cu=.18*l*np.sin(np.pi*t)
    A=[(x+k*l*u-s*(v+q),y+s*l*u+k*(v+q)) for u,v,q in zip(t,e,cu)];B=[(x+k*l*u-s*(-v+q),y+s*l*u+k*(-v+q)) for u,v,q in zip(t,e,cu)];poly(f,A+B[::-1],c,bor,.016)
    if ner:f.linea([((p[0]+q[0])/2,(p[1]+q[1])/2) for p,q in zip(A,B)],np.asarray(c)*1.35,.014);[f.linea([((A[i][0]+B[i][0])/2,(A[i][1]+B[i][1])/2),(A[i+2][0]*.8+B[i+2][0]*.2,A[i+2][1]*.8+B[i+2][1]*.2)],np.asarray(c)*.72,.01) for i in range(2,11,2)]
def flor(f,x,y,r,c,n=6):
    for k in range(n):hoja(f,x,y,r,2*np.pi*k/n+.3,r*.24,c,(24,26,50))
    cv2.circle(f.C,tuple(px(f,[(x,y)])[0]),int(r*.16*R),(214.,190.,120.),-1,cv2.LINE_AA)
def ave(f,x,y,s,c,a=0): # silueta de pájaro en vuelo
    k=lambda u,v:(x+s*(u*np.cos(a)-v*np.sin(a)),y+s*(u*np.sin(a)+v*np.cos(a)));poly(f,[k(*p) for p in((-1,.05),(-.45,.12),(-.5,.85),(-.05,.2),(.35,.18),(.62,.28),(.85,.12),(.6,.02),(.2,-.14),(-.1,-.7),(-.3,-.1))],c)
def letras_(f,b,cs,bor,n=9,sem=1,g=.05): # graffiti abstracto: formas trabadas con contorno y brillo
    x0,x1,y0,y1=b;r=np.random.default_rng(sem);h=y1-y0;w=(x1-x0)/n
    for k in range(n*2):
        cx=x0+(k/2+.5)*w+r.uniform(-.2,.2)*w;cy=y0+h*r.uniform(.3,.7);a=r.uniform(-.9,.9)+(1.57 if k%2 else 0);l=h*r.uniform(.5,.85);e=h*r.uniform(.11,.17);d=np.array([np.cos(a),np.sin(a)]);q=np.array([-d[1],d[0]]);c0=np.array([cx,cy]);c=np.asarray(cs[k%len(cs)],float)
        P=[c0-d*l/2-q*e,c0-q*e*.7+d*l*.1,c0+d*l/2-q*e*2.1,c0+d*l*.62,c0+d*l/2+q*e*1.6,c0+q*e*.9,c0-d*l/2+q*e*1.3,c0-d*l*.62+q*e*.1];P=[(min(x1,max(x0,p[0])),min(y1,max(y0,p[1]))) for p in P];poly(f,P,c,bor,g);f.linea([tuple(c0-d*l*.35+q*e*.5),tuple(c0+d*l*.25+q*e*.6)],np.minimum(c*1.3+20,255),g*.5)
def madeja(f,b,c,bor,n=60,sem=2): # cintas onduladas
    x0,x1,y0,y1=b;r=np.random.default_rng(sem)
    for k in range(n):
        x,y=r.uniform(x0+.3,x1-.3),r.uniform(y0+.3,y1-.3);a=r.uniform(0,6.3);cu=r.uniform(-2.2,2.2);t=np.linspace(0,1,12);P=[(x,y)]
        for v in t[1:]:
            p=(P[-1][0]+.11*np.cos(a+cu*v),P[-1][1]+.11*np.sin(a+cu*v))
            if not(x0<p[0]<x1 and y0+.25*abs(np.sin(p[0]*1.3))<p[1]<y1-.3*abs(np.sin(p[0]*.9))):break
            P.append(p)
        if len(P)<3:continue
        f.linea(P,bor,.13);f.linea(P,c,.075)
def arcov(f,b,tipo,d=.14,aro=None,reja=None,px_=.16,py_=.35,col=BL,radial=True,hojas=2): # vano con arco de medio punto
    x0,x1,y0,y1=b;r=(x1-x0)/2;yi=y1-r;xm=(x0+x1)/2;c=(int(xm*R),int((f.H-yi)*R))
    if aro is not None:
        for k in range(22):
            a=np.pi*k/22;a2=np.pi*(k+.86)/22;P=[(xm+q*np.cos(t),yi+q*np.sin(t)) for q,t in((r+.05,a),(r+.42,a),(r+.42,a2),(r+.05,a2))];poly(f,P,np.asarray(aro)*(.9+.2*((k*7)%5)/5))
    cv2.ellipse(f.C,c,(int((r+.05)*R),)*2,0,180,360,tuple(map(float,col)),-1,cv2.LINE_AA);cv2.ellipse(f.C,c,(int((r-.05)*R),)*2,0,180,360,(92.,98.,100.) if tipo=='vidrio' else tuple(float(v) for v in tipo[1]),-1,cv2.LINE_AA)
    q=(x0,x1,y0,yi)
    if tipo=='vidrio':vent(f,q,'vidrio',col,d,None,cort=.55,m=(2,1))
    else:vent(f,q,tipo[0],tipo[1],d,None,hojas=hojas,tab=3,n=5)
    if radial:[f.linea([(xm+.3*r*np.cos(a),yi+.3*r*np.sin(a)),(xm+(r-.03)*np.cos(a),yi+(r-.03)*np.sin(a))],col,.035) for a in np.linspace(0,np.pi,7)];f.linea([(xm+.3*r*np.cos(a),yi+.3*r*np.sin(a)) for a in np.linspace(0,np.pi,14)],col,.035)
    if reja is not None:f.barras(q,reja,px_,py_)
HOR_=np.array((112,108,100.))
# ================= vereda oeste (de izquierda a derecha: Miguelete a Nicaragua)
def wn():
    f=frente('WN',45.5,6.8,'Wo',920,2052,385,590);m=f.m;f.revoque((0,45.5,0,6.8),HOR_,0,.15,2.6);f.hollin((0,45.5,4.4,6.8),.34,(58,56,50));f.revoque(m(920,2052,385,392),HOR_*.9,.04);f.caja(m(920,2052,385,391),.12);f.revoque(m(920,2052,436,440),HOR_*.62,.03)
    b=m(470,1700,1000,1278,'W1');b=(0,21.6,.02,b[3]);T=b[3];f.revoque(b,(166,186,158),0,0,1.6)
    for k in range(34):x=.3+k*.64;poly(f,[(x-.7,0),(x-.3,.35+.3*abs(np.sin(k*1.7))),(x+.2,.5+.45*abs(np.sin(k*.9))),(x+.8,0)],[(196,150,40),(150,120,46),(128,116,80)][k%3])
    letras_(f,(.3,4.9,.35,2.6),[(122,92,160),(60,138,122),(186,120,164),(84,166,150)],(30,24,44),5,3);ave(f,7.1,3.5,1.,(30,36,52),.5);ave(f,8.2,2.4,.85,(44,48,54),-.3);ave(f,19.,3.6,.9,(24,28,36),.9)
    for x,y,l,a,c in((10.3,.5,2.6,1.9,(36,120,128)),(10.5,.4,2.9,1.2,(44,138,140)),(10.4,.4,2.2,.6,(56,112,150)),(15.5,.4,3.,1.75,(38,116,126)),(15.7,.4,2.,1.1,(60,140,138))):hoja(f,x,y,l,a,l*.15,c)
    for k in range(11):hoja(f,17.6,2.4,1.9,.25+k*.26,.24,[(64,134,166),(88,156,184),(50,112,150)][k%3]);
    f.linea([(16.9,.4),(17.2,1.3),(17.6,2.4)],(50,92,92),.11);letras_(f,(5.6,9.9,.3,1.9),[(206,130,160),(214,150,60),(60,104,168),(222,176,190)],(34,28,40),5,8)
    x=m(48,150,1013,1248,'W2');f.rollo(x,(112,108,98),0,.11);f.marco(x,HOR_*.86,.12,.02,False);f.hueco(x,.14);f.revoque((x[0]-.15,x[1]+.15,0,x[2]),(150,146,138),.02)
    y=m(156,313,995,1278,'W2');f.revoque((y[0],y[1],0,T),(150,120,40),0,0,2.5)
    for k in range(9):xx=y[0]+.3+k*.32;poly(f,[(xx,.2),(xx+.2,T-.3-.25*(k%3)),(xx+.34,.2)],[(92,70,30),(196,160,64),(60,48,30)][k%3])
    z0=y[1];f.revoque((z0,45.5,0,T),(28,32,46),0,0,1.6);r=np.random.default_rng(3)
    for k in range(26):hoja(f,z0+.8+r.uniform(0,3.4),r.uniform(.2,2.4),r.uniform(1.,1.7),r.uniform(.3,2.8),.22,[(70,130,190),(110,170,214),(214,206,196),(44,84,140)][k%4])
    letras_(f,(z0+5.2,z0+13.6,.55,3.2),[(196,198,214),(168,150,190),(140,176,190),(212,212,220)],(26,22,38),11,5,.045);madeja(f,(z0+14.4,45.1,.35,3.3),(206,208,204),(18,38,34),190,6)
    q_=m(1358,1420,1032,1058,'W2');f.revoque(q_,NE,.03);f.linea([(q_[0]+.25,(q_[2]+q_[3])/2),(q_[1]-.1,(q_[2]+q_[3])/2)],BL,.09);poly(f,[(q_[0]+.07,(q_[2]+q_[3])/2),(q_[0]+.35,q_[3]-.08),(q_[0]+.35,q_[2]+.08)],BL);f.caja(q_,.05);return f.fin(1.5)
def wo(): # ochava de Nicaragua: máscara propia sobre rojo
    f=frente('WO',4.3,6.8,'W2',1425,1612,805,1275);f.revoque((0,4.3,0,6.8),(186,52,46),0,0,1.4);f.revoque((0,.22,0,6.8),(98,160,150));f.revoque((4.08,4.3,0,6.8),(98,160,150));c=(126,170,216)
    poly(f,[(1.,2.3),(.95,4.6),(1.25,5.7),(2.15,6.1),(3.05,5.7),(3.35,4.6),(3.3,2.3),(2.15,1.7)],c,(40,60,100),.04)
    for s in(-1,1):cv2.ellipse(f.C,tuple(px(f,[(2.15+s*.55,4.2)])[0]),(int(.34*R),int(.2*R)),0,0,360,(232.,186.,70.),-1,cv2.LINE_AA);cv2.circle(f.C,tuple(px(f,[(2.15+s*.55,4.2)])[0]),int(.1*R),(24.,24.,30.),-1,cv2.LINE_AA);f.linea([(2.15+s*(.2+.8*t),4.65+.25*np.sin(np.pi*t)) for t in np.linspace(0,1,9)],(28,28,40),.1)
    for k in range(9):hoja(f,1.3+k*.21,5.7,.75,1.57+(k-4)*.12,.1,(34,36,52))
    f.linea([(2.15,4.1),(1.95,3.3),(2.3,3.2)],(70,104,160),.05);f.linea([(1.7,2.7),(2.15,2.6),(2.6,2.72)],(190,90,90),.08)
    for k in range(12):hoja(f,.5+k*.3,.9,1.1,1.57+.5*np.sin(k*2.1),.2,[(70,130,86),(96,156,104),(48,100,70)][k%3])
    return f.fin(1.3)
def igl(): # frente de la iglesia
    X1=(920-0)/CR['W'][1][0];f=frente('IGL',20.7,11.1,'W0',1022,X1,476,1285);m=f.m;ro=np.array((208,184,176.));pi=np.array((134,122,108.));mad=np.array((104,44,42.));f.revoque((0,20.7,0,11.1),ro,0,.12,1.5)
    S=[(1022,745),(1040,712),(1075,682),(1120,664),(1172,655),(1172,628),(1198,628),(1198,597),(1240,590),(1280,568),(1312,545),(1347,538),(1347,510),(1372,510),(1390,488),(1430,476),(1470,488),(1490,510),(1515,510),(1515,538),(1550,548),(1585,580),(1625,608),(1672,618),(1905,618),(1925,690),(1990,735),(X1,745)];k=lambda X,Y:(m(X-.01,X+.01,Y,Y+.01)[0],m(X-.01,X+.01,Y,Y+.01)[3]);f.sil=[(0,0)]+[k(*p) for p in S]+[(20.7,0)];f.sil=[(min(20.7,max(0,a)),b) for a,b in f.sil]
    f.linea([(a,b-.05) for a,b in f.sil[1:-1]],ro*.72,.07)
    f.revoque((0,20.7,0,.16),pi*.9,.03)
    # portada de piedra: dos cuerpos
    f.piedra(m(1140,1712,935,1285),[pi,pi*1.06,pi*.94],pi*.8,.04,.7,.42,.1,.3)
    f.revoque(m(1350,1510,875,950),pi*.98,.03,0,2)
    for a,b,y0,y1,z in((1133,1720,862,882,.55),(1140,1355,882,935,.34),(1505,1712,882,935,.34),(1355,1505,875,890,.4),(1300,1370,735,750,.42),(1490,1560,735,750,.42)):x=m(a,b,y0,y1);f.revoque(x,pi*1.02,.05);f.caja(x,z);f.hollin(x,.22,(70,64,56))
    for a in np.arange(1150,1710,16):
        if not 1350<a<1505:f.linea([m(a,a+1,900,901)[::3] for _ in(0,)]+[(m(a+9,a+10,920,921)[0],m(a,a+1,920,921)[2])],pi*.66,.03)
    for a,b in((1146,1180),(1196,1222),(1308,1345),(1516,1552),(1640,1664),(1680,1710)):
        x=m(a,b,935,1285);f.tablas((x[0],x[1],.5,x[3]-.25),pi*1.08,4,True,.04,.03,.02);f.revoque((x[0]-.05,x[1]+.05,x[3]-.25,x[3]),pi*1.1,.06);f.revoque((x[0]-.06,x[1]+.06,0,.5),pi*.95,.05);f.caja((x[0],x[1],0,x[3]),.3)
    for a,b,yt,yb in((1228,1306,992,1268),(1346,1512,948,1285),(1555,1630,992,1268)):
        x=m(a,b,yt,yb);xm=(x[0]+x[1])/2;rr=(x[1]-x[0])/2;cv2.ellipse(f.C,tuple(px(f,[(xm,x[3]-rr)])[0]),(int((rr+.16)*R),)*2,0,180,360,tuple(map(float,pi*1.12)),-1,cv2.LINE_AA);arcov(f,x,('tablas',mad),.3,None,None,radial=False) if 0 else None
        cv2.ellipse(f.C,tuple(px(f,[(xm,x[3]-rr)])[0]),(int(rr*R),)*2,0,180,360,tuple(map(float,mad*.9)),-1,cv2.LINE_AA);q=(x[0],x[1],.12,x[3]-rr);f.tablas(q,mad,10 if b-a>100 else 5);f.linea([(xm,.12),(xm,x[3])],mad*.4,.04);f.hueco(q,.3)
        for s in(-1,1):f.revoque((xm+s*rr*.45-.12,xm+s*rr*.45+.12,1.7,2.15),(226,224,216),.01,0,.2)
    # segundo cuerpo: nicho azul, óculo y remates
    x=m(1318,1545,640,864);poly(f,[(x[0]+.1,x[2]),(x[0]+.1,x[2]+1.9),(x[0]+.75,x[2]+2.55),((x[0]+x[1])/2-.55,x[3]-.25),((x[0]+x[1])/2,x[3]),((x[0]+x[1])/2+.55,x[3]-.25),(x[1]-.75,x[2]+2.55),(x[1]-.1,x[2]+1.9),(x[1]-.1,x[2])],pi*1.05,pi*.6,.08)
    for a,b in((1315,1345),(1517,1545)):y=m(a,b,748,864);f.tablas(y,pi*1.1,3,True,.04,.04,.02);f.caja(y,.28)
    y=m(1393,1465,752,864);xm=(y[0]+y[1])/2;rr=(y[1]-y[0])/2
    for e,c in((.16,pi*.8),(0,np.array((28,70,170.)))):cv2.ellipse(f.C,tuple(px(f,[(xm,y[3]-rr)])[0]),(int((rr+e)*R),)*2,0,180,360,tuple(map(float,c)),-1,cv2.LINE_AA);f.revoque((y[0]-e,y[1]+e,y[2],y[3]-rr),c,0,0,.5)
    poly(f,[(xm-.22,y[2]+.3),(xm-.14,y[2]+.95),(xm,y[2]+1.05),(xm+.14,y[2]+.95),(xm+.22,y[2]+.3)],(236,232,222));cv2.circle(f.C,tuple(px(f,[(xm,y[2]+1.15)])[0]),int(.1*R),(226.,200.,170.),-1,cv2.LINE_AA);f.revoque((xm-.26,xm+.26,y[2],y[2]+.3),(230,226,216))
    o=m(1408,1444,668,716);ox,oy=(o[0]+o[1])/2,(o[2]+o[3])/2
    for a in range(4):cv2.circle(f.C,tuple(px(f,[(ox+.17*np.cos(a*1.57),oy+.2*np.sin(a*1.57))])[0]),int(.16*R),(36.,52.,84.),-1,cv2.LINE_AA)
    for a,b in((1222,1310),(1550,1642)): # veneras
        y=m(a,b,785,862);xm=(y[0]+y[1])/2;rr=(y[1]-y[0])/2;cv2.ellipse(f.C,tuple(px(f,[(xm,y[2])])[0]),(int(rr*R),int((y[3]-y[2])*R)),0,180,360,tuple(map(float,pi*1.1)),-1,cv2.LINE_AA);[f.linea([(xm,y[2]+.05),(xm+.92*rr*np.cos(t),y[2]+.92*(y[3]-y[2])*np.sin(t))],pi*.66,.035) for t in np.linspace(.15,2.99,9)]
    for X in(1150,1206,1329,1530,1652,1700):y=m(X-9,X+9,(672 if 1300<X<1560 else 790),(735 if 1300<X<1560 else 862));xm=(y[0]+y[1])/2;poly(f,[(y[0],y[2]),(y[0]+.04,y[2]+.5),(xm-.05,y[2]+.6),(xm,y[3]),(xm+.05,y[2]+.6),(y[1]-.04,y[2]+.5),(y[1],y[2])],pi*1.04,pi*.6,.03)
    # puertas laterales, cartel y placas
    d=m(1024,1090,1032,1282);arcov(f,(d[0]+.12,d[1],.3,d[3]),('tablas',mad*.8),.2,None,None,col=ro*.8,radial=False);f.revoque((d[0]+.12,d[1],0,.3),(140,62,50),.04)
    for a,b,y0 in((62,112,1052),(370,428,1040)):x=m(a,b,y0,1250,'W1');f.revoque(x,(40,38,38));f.barras(x,NE,.14,.6);f.hueco(x,.16);f.revoque((x[0],x[1],0,x[2]),(150,80,64),.05)
    x=m(140,165,905,1105,'W1');f.revoque(x,NE,.05);f.caja(x,.16);x=m(246,282,1198,1252,'W1');f.revoque(x,(92,96,96),.02)
    x=m(158,370,990,1068,'W1');f.revoque(x,(232,230,226),.05,0,.6);f.caja(x,.07);texto(f,x,'SAN EXPEDITO',(190,40,44));x=m(1148,1254,955,1028);f.revoque(x,(232,230,226),.06,0,.5);f.caja(x,.5);texto(f,x,'HORARIOS|DE MISA',(190,40,44));return f.fin(1.)
def wm(): # muro pintado a la izquierda de la iglesia
    f=frente('WM',15.5,5.8,'W0',185,1022,800,1280);m=f.m;f.revoque((0,15.5,0,5.8),(34,42,66),0,0,1.5);T=m(185,705,812,1270);r=np.random.default_rng(12)
    f.revoque((0,T[1],0,5.4),(30,40,64));cv2.circle(f.C,tuple(px(f,[(5.3,3.7)])[0]),int(1.05*R),(206.,190.,140.),-1,cv2.LINE_AA);cv2.circle(f.C,tuple(px(f,[(5.3,3.7)])[0]),int(1.2*R),(96.,104.,140.),int(.06*R),cv2.LINE_AA)
    for k in range(70):
        x,y=r.uniform(.1,T[1]-.2),r.uniform(.1,5.);e=abs(x-5.3)<1.3 and abs(y-3.7)<1.4
        if not e:hoja(f,x,y,r.uniform(.9,1.9),r.uniform(0,6.28),r.uniform(.14,.26),[(58,74,128),(78,96,154),(40,86,104),(96,84,140),(50,60,104)][k%5])
    for x,y,q in((1.2,2.9,.75),(8.5,1.3,.8),(2.6,.9,.6),(8.6,4.3,.65)):flor(f,x,y,q,(134,120,182))
    ave(f,5.1,3.5,1.1,(26,30,48),.35)
    a,b=T[1],m(995,996,812,813)[0];f.revoque((a,b,0,5.5),(118,178,176),0,0,1.3);poly(f,[(b-2.4,.05),(b-.3,5.5),(b,5.5),(b,.05)],(222,196,116));[poly(f,[(b-2.3+q*.3,.3+q*.5),(b-1.5+.3*np.sin(q*2),.9+q*.5),(b-1.+q*.1,.35+q*.55)],[(112,150,200),(160,126,176),(90,126,182),(184,150,190)][q%4],(60,66,96),.02) for q in range(8)]
    f.revoque((b,15.5,0,5.8),f.col(1030,1120,760,900),0,.1,1.4);x=m(757,822,1030,1150);arcov(f,x,'vidrio',.14,None,NE,.13,.25,col=(70,56,50),radial=False);f.revoque((0,b,5.4,5.8),HOR_*.6,.03);f.hollin((0,b,5.1,5.8),.3);f.caja((0,b,5.62,5.8),.14);f.revoque((0,15.5,0,.14),HOR_*.9,.03);return f.fin(1.)
def wd(): # diagonal hacia Miguelete
    f=frente('WD',19.6,5.2,'Wo',35,80,400,580);f.revoque((0,19.6,0,5.2),(64,60,92),0,0,1.8);f.revoque((0,9,0,4.6),(86,70,110));f.revoque((9,19.6,0,4.6),(40,54,84));letras_(f,(.4,6.4,.5,3.6),[(214,110,130),(90,160,190),(226,170,90),(176,96,150)],(28,24,40),7,21);letras_(f,(7.2,13.,.5,3.3),[(222,222,226),(196,60,64),(226,206,210)],(30,20,26),7,22);madeja(f,(13.6,19.2,.4,3.6),(110,170,200),(24,30,50),90,9);f.hollin((0,19.6,4.5,5.2),.45);f.caja((0,19.6,5.02,5.2),.12);return f.fin(1.6)
def camp(): # cara del campanario
    f=frente('CAM',2.5,2.9,'W1',88,165,265,420);pi=np.array((140,128,114.));f.revoque((0,2.5,0,2.9),(206,180,172),0,.1);x=(.5,2.,.1,2.55);c=tuple(px(f,[(1.25,1.8)])[0])
    for e,k in((.16,pi),(0,np.array((34,32,36.)))):cv2.ellipse(f.C,c,(int((.75+e)*R),)*2,0,180,360,tuple(map(float,k)),-1,cv2.LINE_AA);f.revoque((.5-e,2.+e,.1,1.8),k,0,0,.5)
    poly(f,[(.95,1.2),(1.05,1.75),(1.25,1.95),(1.45,1.75),(1.55,1.2)],(96,84,56))
    for k in range(6):f.revoque((.56+k*.25,.68+k*.25,.1,.72),pi*1.12,.03)
    f.revoque((.45,2.05,.72,.84),pi*1.15,.05);f.hueco((.5,2.,.84,1.8),.3);return f.fin()
def azulejos():f=frente('AZU',4.,4.,'N0',0,100,0,100);f.azulejo((0,4,0,4),(78,112,160),(190,200,206),.2,.16,0,.22);return f.fin(0)
# ================= vereda este (de izquierda a derecha: Nicaragua a Miguelete)
def e2():
    f=frente('E2',10.3,6.1,'E0',707,1182,205,725);m=f.m;ol=f.col(1010,1040,520,600);f.revoque((0,10.3,0,6.1),ol,0,0,1.5);f.revoque(m(707,1182,205,216),ol*.75,.05);f.caja(m(707,1182,205,216),.1);f.hollin(m(707,1182,205,262),.2)
    for a,b in((803,885),(1045,1130)):
        for y in(618,650,682):x=m(a,b,y,y+2);f.revoque(x,ol*.7,-.02,0,.3)
    f.revoque(m(707,1182,416,428),ol*.9,.05);x=m(700,1135,265,412);f.revoque(x,(232,232,230),.05,0,.5);f.caja(x,.16);texto(f,(x[0]+2.4,x[1]-2.4,x[2]+.3,x[2]+1.),'Pagani Shop',(28,28,30))
    vent(f,m(722,790,440,478),'vidrio',BL,.1,BL*.97,.06,cort=.6,reja=BL,px=.15);vent(f,m(722,790,535,705),'puerta',(228,228,226),.14,BL*.97,.06,tab=4);f.revoque(m(718,805,705,724),(150,92,72),.05);x=m(716,812,480,503);f.revoque(x,(62,62,66),.03);f.caja(x,.6)
    for a,b in((812,870),(1054,1118)):vent(f,m(a,b,440,610),'celosia',(224,224,218),.14,BL*.95,.07)
    vent(f,m(920,1002,440,705),'puerta',(128,126,124),.16,BL*.9,.07,hojas=2,tab=2,mont=.5,reja=(96,94,94),px=.17,py=.55);f.revoque(m(896,1045,705,718),(196,192,180),.05);f.revoque(m(842,858,695,708),NE,.01);return f.fin(1.1)
def e3():
    f=frente('E3',12.6,7.,'E0',1183,1823,130,728);m=f.m;bl=f.col(1460,1540,240,300)*1.02;ve=f.col(1320,1360,520,640);f.revoque((0,12.6,0,7.),bl,0,0,1.5);f.revoque(m(1183,1823,448,682),ve,0,.9);f.piedra(m(1183,1823,682,728),[(128,120,104),(92,92,92),(150,130,104),(110,104,96)],(66,62,58),.02,.5,.34,.4)
    f.revoque(m(1183,1823,130,150),bl*.95,.05);f.caja(m(1183,1823,130,148),.7,lado=1);f.hollin(m(1183,1823,130,152),.2)
    vent(f,m(1228,1310,215,306),'vidrio',(96,84,72),.12,bl*.9,.05,cort=.3,m=(2,1));vent(f,m(1382,1440,226,358),'puerta',(150,90,50),.14,(128,78,44),.05,tab=2,mont=.7);vent(f,m(1592,1772,198,358),'vidrio',BL,.12,BL*.9,.06,cort=.5,m=(4,2),reja=(190,190,186),px=.3)
    x=m(1183,1338,318,446);f.revoque(x,bl*.97,.02,0,1.8);f.caja(x,.5);x=m(1305,1808,358,442);f.revoque(x,bl*1.02,.03,0,1.8);f.caja(x,1.,lado=1);f.bal=x
    d=m(1220,1288,490,714);vent(f,d,'puerta',(70,40,32),.16,(50,32,28),.05,tab=1);f.vidrio((d[0]+.25,d[1]-.25,1.2,2.6),.01,.3);f.barras((d[0]+.25,d[1]-.25,1.2,2.6),(70,44,36),.17,.35)
    for a,b in((1366,1514),(1620,1734)):x=m(a,b,490,592);f.marco(x,BL*.95,.06);h=(x[2]+x[3])/2;f.rollo((x[0],x[1],h,x[3]),(206,202,192));vent(f,(x[0],x[1],x[2],h),'vidrio',(176,104,50),.1,None,cort=.6,m=(3,1))
    vent(f,m(1768,1808,493,710),'puerta',(206,208,210),.14,BL*.93,.05,tab=1);x=m(1774,1802,505,640);f.vidrio(x,.01);f.barras(x,BL,.15,.3);return f.fin(1.1)
def e4():
    f=frente('E4',17.9,7.1,'E1',153,1215,122,735);m=f.m;la=(128,82,62);f.ladrillo((0,17.9,0,7.1),la,(112,94,82),0,.25,.062,.17);f.revoque(m(153,1215,122,158),(206,202,192),.05,0,2);f.caja(m(153,1215,124,150),.3);f.hollin(m(153,1215,122,158),.16)
    f.revoque(m(153,1215,688,735),(186,182,170),.03,0,3);f.caja(m(153,1215,688,735),.05);f.hollin(m(153,1215,700,735),.2);r=np.random.default_rng(2);y=m(153,1215,158,200)
    for k in range(420):xx=r.uniform(.5,17.4);f.C;hoja(f,xx,y[3]-abs(r.normal(0,.22)),.16,r.uniform(3.4,6.),.05,[(104,120,44),(140,130,50),(76,98,42)][k%3],(60,70,30),False)
    for a,b in((222,380),(506,590),(692,780),(875,953),(1047,1131)):x=m(a,b,194,293);vent(f,x,'vidrio',BL*.95,.14,BL*.9,.06,cort=.75,m=(2,1),reja=(96,92,90),px=.15,py=.5);f.revoque((x[0]-.18,x[1]+.18,x[2]-.16,x[2]-.05),(206,202,194),.06);f.caja((x[0]-.18,x[1]+.18,x[2]-.16,x[2]-.05),.14)
    x=m(288,448,372,438);f.revoque(x,(226,224,220),.04,0,.5);f.caja(x,.1);texto(f,(x[0]+.2,x[1]-.2,x[2]+.3,x[3]-.15),'CENTRO TRES CRUCES',(50,46,44));lc=np.array((158,100,76.))
    x=m(308,420,467,722);arcov(f,x,('puerta',(222,220,216)),.16,lc,None,col=(224,222,216))
    for a,b in((565,676),(791,902),(1028,1137)):x=m(a,b,452,672);arcov(f,x,'vidrio',.16,lc,(150,148,142),.2,.42,col=(222,220,214));f.revoque((x[0]-.15,x[1]+.15,x[2]-.14,x[2]),(206,202,194),.06);f.caja((x[0]-.15,x[1]+.15,x[2]-.14,x[2]),.14)
    for a in(366,620,845,1083):y=434 if a<400 else 418;k=m(a-7,a+7,y,y+28);f.revoque(k,BL*.97,.06);f.caja(k,.1)
    f.aire=[m(a,a+66,b,b+54) for a,b in((437,178),(437,237),(638,240),(858,244),(1038,248),(485,446),(945,448))];f.linea([m(462,463,380,381)[::3],m(462,463,620,621)[::3]],BL,.07);f.linea([(6.,4.2),(8.,4.5),(11.,4.75)],NE,.05);return f.fin(1.1)
def e6m(): # mural del pasaje
    f=frente('E6M',16.9,4.3,'E2',0,345,290,620);f.revoque((0,16.9,0,4.3),(150,188,186),0,0,1.6);r=np.random.default_rng(5);poly(f,[(4.8,.9),(4.8,4.3),(7.4,4.3),(7.8,.9)],(226,190,104));
    for k in range(9):hoja(f,6.2,1.6,1.9,.25+k*.33,.17,[(70,140,150),(232,216,160),(52,104,128)][k%3])
    poly(f,[(0,.2),(0,2.3),(1.6,2.6),(3.4,2.2),(4.6,1.5),(4.4,.2)],(196,82,60));poly(f,[(3.6,.3),(4.6,2.4),(7.8,2.3),(8.6,.9),(7.6,.3)],(36,44,62))
    for k in range(40):x,y=r.uniform(3.9,8.),r.uniform(.5,2.1);hoja(f,x,y,.3,1.57,.08,[(226,226,220),(110,160,190),(232,190,110)][k%3],(36,44,62),False)
    cv2.circle(f.C,tuple(px(f,[(11.4,2.9)])[0]),int(.95*R),(206.,84.,70.),int(.09*R),cv2.LINE_AA);poly(f,[(9.8,2.8),(10.3,4.2),(11.,4.3),(10.5,3.1)],(38,40,48))
    for k in range(34):x,y=8.6+(k%9)*.85,.5+(k//9)*.42;cv2.circle(f.C,tuple(px(f,[(x,y)])[0]),int(.13*R),tuple(map(float,[(50,90,140),(90,150,190),(60,70,110)][k%3])),-1,cv2.LINE_AA)
    letras_(f,(10.2,16.2,1.2,2.9),[(176,182,184),(150,156,160)],(70,74,80),8,31,.03);f.revoque((0,16.9,4.12,4.3),(176,92,66),.04);f.caja((0,16.9,4.14,4.3),.12);x=(1.2,2.3,2.7,3.7);vent(f,x,'vidrio',(140,90,60),.12,(206,120,70),.06,m=(2,2));return f.fin(1.2)
def e6f():
    f=frente('E6F',4.7,4.6,'E2',345,575,318,728);m=f.m;f.revoque((0,4.7,0,4.6),(150,186,184),0,0,1.5);poly(f,[(2.2,4.6),(3.,2.9),(4.7,2.9),(4.7,4.6)],(96,160,160));x=m(355,548,446,690);f.revoque(x,(20,20,24));f.hueco(x,1.6);xm=(x[0]+x[1])/2+.1;f.hoj=(x[0],xm,x[2],x[3]);f.revoque((0,4.7,0,.18),HOR_,.02);return f.fin(1.2)
def hojam():
    f=frente('E6H',2.2,2.8,'E2',358,465,446,690);f.revoque((0,2.2,0,2.8),(196,156,104),0,0,1.5);r=np.random.default_rng(3);[f.linea([(0,y),(2.2,y)],(120,90,60),.03) for y in(.9,1.85)];poly(f,[(.7,1.9),(.7,1.2),(1.1,.75),(1.5,1.2),(1.5,1.9),(1.1,2.1)],(200,210,224),(50,70,130),.05)
    for k in range(14):cv2.circle(f.C,tuple(px(f,[(r.uniform(.1,2.1),r.uniform(.1,2.7))])[0]),int(.07*R),(110.,76.,50.),-1,cv2.LINE_AA)
    return f.fin(1.)
def e7():
    f=frente('E7',8.,6.,'E2',598,1035,175,728);m=f.m;be=f.col(980,1020,320,480)*1.02;f.revoque((0,8,0,6.),be,0,0,1.5);f.revoque(m(598,1035,175,256),be*.94,0,0,2);f.hollin(m(598,1035,175,262),.22)
    for a in(598,885,1010):x=m(a,a+22,172,256);f.revoque(x,be,.05);f.caja(x,.1)
    f.revoque(m(598,1035,258,280),be*.97,.06);f.caja(m(598,1035,258,278),.32);x=m(610,1025,284,302)
    for k in np.arange(x[0],x[1],.17):f.revoque((k,k+.09,x[2],x[3]),be*.8,.03,0,.3)
    f.revoque(m(598,1035,318,324),be*.88,.03)
    for a,b in((654,718),(899,960)):
        x=m(a,b,374,570);vent(f,x,'celosia',(74,48,46),.16,be*1.05,.1);k=m((a+b)/2-10,(a+b)/2+10,342,372);f.revoque(k,be*1.05,.07);f.caja(k,.1);y=m(a-18,b+20,572,586);f.revoque(y,be*1.03,.06);f.caja(y,.16)
        for s in(a-12,b+4):y=m(s,s+12,586,612);f.revoque(y,be*.98,.05);f.caja(y,.1)
    vent(f,m(764,828,374,710),'puerta',(84,46,40),.2,be*1.04,.08,hojas=2,tab=3,mont=.55,reja=(96,58,48),px=.14,py=.9);f.revoque(m(598,1035,630,728),be*.95,.02,0,2.4);f.aire=[m(836,892,390,434)];r=np.random.default_rng(6)
    for k in range(6):x0=5.+k*.45;f.linea([(x0+.25*np.sin(5*t+k)*t+.2*t,.75+.28*np.cos(6*t+k*2)) for t in np.linspace(0,1,16)],(40,38,42) if k<4 else (190,90,70),.03)
    return f.fin(1.3)
def e8_(nom,W,sem):
    f=frente(nom,W,4.8,'E2',1040,1395,318,722);ce=np.array((116,166,196.));f.revoque((0,W,0,4.8),ce,0,0,2.2);f.revoque((0,W,4.15,4.8),HOR_,.03,.1,2);f.caja((0,W,4.62,4.8),.1);f.hollin((0,W,3.9,4.8),.42);f.revoque((0,W,0,1.15),(168,164,152),.02,0,3);f.hollin((0,W,0,1.15),.16)
    letras_(f,(.2,W-.2,1.15,3.1),[(36,36,42),(48,48,56)] if sem==1 else [(120,84,140),(84,130,150),(170,110,120)],(222,224,226),max(4,int(W)),40+sem,.045);return f
def e8():
    f=e8_('E8',6.2,1);x=f.m(1308,1370,410,438);f.revoque(x,NE,.03);y=(x[2]+x[3])/2;f.linea([(x[0]+.1,y),(x[1]-.3,y)],BL,.09);poly(f,[(x[1]-.07,y),(x[1]-.35,x[3]-.08),(x[1]-.35,x[2]+.08)],BL);f.caja(x,.05);x=(.05,.5,2.5,3.5);f.revoque(x,(206,204,198),.03);f.caja(x,.2);return f.fin(1.4)
def e8b():return e8_('E8B',13.5,2).fin(1.4)
if __name__=='__main__':atlas((wn,wo,igl,wm,wd,camp,azulejos,e2,e3,e4,e6m,e6f,hojam,e7,e8,e8b),'2',LISOS+(('ROS',6.,6.,(208,184,176)),))
