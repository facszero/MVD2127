# Emblemáticos de Pocitos: alturas del modelo de superficie y rasgos vistos en la Guía arquitectónica y la ortofoto
BL=hx('f4f2ec')
def ret(g,k=0):return [P[j] for j in I if cuer[j]==(g,'retiro')]
@hito(185784207)
def malecon(p,i,e):
    p=orient(p.simplify(.9));y1=W[i][1];yr=e['su'];S=dict(c=BL,cl=hx('fdfcf8'),mod=3.5,faja=0,pisos=[(4.6,'r',3.0,(.03,.86),{'v':18,'marco':0,'c':hx('8f8d88')})]+[(2.85,'r',2.3,(.12,.84),{'v':16,'marco':0,'alf':0})]*18,rem='1.1');Z,_=cuerpo(p,i,y1,S,yr=yr);H=(y1-yr-4.6)/18
    if lod==0:
        for C in Z: # balcones en punta, piso por piso
            if C.L<9 or not VUELO(C):continue
            n=round(C.L/3.5);b=C.L/n
            for f in range(18):
                y=yr+4.6+H*f
                for k in range(n):
                    if (k%3)==2:continue
                    a,m,z_=b*k+.1,b*(k+.68),b*(k+1)-.1;q(C.p(a,y,0),C.p(m,y,1.6),C.p(z_,y,0),C.p(m,y,-.1),2,osc(BL,.72));q(C.p(a,y+.98,0),C.p(m,y+.98,1.6),C.p(m,y,1.6),C.p(a,y,0),2,BL);q(C.p(m,y+.98,1.6),C.p(z_,y+.98,0),C.p(z_,y,0),C.p(m,y,1.6),2,osc(BL,.84))
    for r in ret(185784207):bloque(r,y1,y1+5.4,dict(c=BL,mod=5,pisos=[(1,'r',1.6,(.3,.7),{'marco':0})]))
@hito(185780180)
def rambla_hotel(p,i,e):
    p=orient(p.simplify(.8));y1=W[i][1];yr=e['su'];S=dict(c=BL,cl=hx('fbfaf6'),mod=3.4,tb=2,faja=1,fp=.45,pisos=[(5.2,'r',3.0,(.03,.86),{'v':18,'marco':0,'c':hx('9a958c')})]+[(3.1,'r',2.7,(.1,.82),{'v':18,'marco':0,'alf':0})]*4+[(2.9,'r',2.3,(.05,.8),{'v':16,'marco':0,'corr':2})]*11,rem='1.0');cuerpo(p,i,y1,S,yr=yr)
    for r,h in zip(ret(185780180),(4,8,8,11)):bloque(r,y1,y1+h,dict(c=BL,mod=4,pisos=[(1,'r',2.2,(.25,.75),{'marco':0,'v':16})],rem='.6'))
@hito(185780454)
def pilar(p,i,e):
    p=orient(p.convex_hull.simplify(.6));y1=W[i][1];yr=e['su'];c=hx('5b6b78');S=dict(c=c,cl=hx('e9e8e2'),mod=2.1,faja=1,fp=.38,pisos=[(4.4,'r',1.9,(.03,.9),{'v':18,'marco':0})]+[(3.1,'r',1.95,(.05,.9),{'v':18,'marco':0,'alf':0,'cv':(150,172,190)})]*9,rem='.9');cuerpo(p,i,y1,S,yr=yr)
    for r in ret(185780454):bloque(r,y1,y1+5,liso(hx('d9d6cd')))
    x,z=p.centroid.x,p.centroid.y;rev(x,z,[(2,y1),(2,y1+7),(1.6,y1+7.6),(.05,y1+7.8)],hx('d9d6cd'),10)
@hito(185789462)
def mastil(p,i,e):
    yr=e['su'];c=hx('c4bcab');cl=hx('d3ccbd');pb=orient(p.simplify(.8));y0_=yr+6;b=hx('b3ab9b');cuerpo(pb,i,y0_,dict(c=b,cl=cl,mod=4,pisos=[(1,'r',3.2,(.04,.78),{'v':20,'marco':0})],rem='.8'),yr=yr)
    T=max(ret(185789462),key=lambda k:k.area);T=orient(T.minimum_rotated_rectangle.intersection(p.buffer(.3)).simplify(1));S=lambda n,**k:dict(c=c,cl=cl,tb=2,mod=3.7,pisos=[(2.95,'r',1.6,(.08,.76),{'bal':1,'v':14})]*n,pil=(0,n,.6,.3,2),rem='.9',**k);a=yr
    bloque(T,y0_,a+24.3,S(6));y=a+24.3
    for d,h in((2.2,3.1),(4.0,3.1),(5.8,3.0)):
        q_=T.buffer(-d,join_style=2)
        if q_.is_empty:break
        bloque(q_,y,y+h,S(1));y+=h
    x,z=T.centroid.x,T.centroid.y;w=3.6
    for k in range(4):cubo(x,z,.72,w*2,w*2,y,y+2.0,2,osc(c,1.04));y+=2.0;w*=.7
    rev(x,z,[(.35,y),(.22,y+5),(.06,y+13)],hx('8b8f90'),6)
@hito(185789120)
def ed_pocitos(p,i,e):
    p=orient(p.simplify(.6));y1=W[i][1];yr=e['su'];la=(232,200,182);S=dict(c=BL,cl=BL,mod=4.4,faja=1,fp=.3,pisos=[(4.2,'r',3.6,(.03,.86),{'v':20,'marco':0,'t':4,'c':la})]+[(3.0,'r',3.9,(.04,.86),{'v':18,'marco':0,'corr':58})]*9,rem='1.0');Z,_=cuerpo(p,i,y1,S,yr=yr)
    for C in Z[:4]:
        m=C.L/2;w=1.9 if C.L>14 else 1.3
        for k in range(12):C.caja(m-w,m+w,yr-.4+(y1+4-yr)*k/12,yr-.4+(y1+4-yr)*(k+1)/12+.02,1.15 if VUELO(C) else .3,la,4,abajo=0)
    x,z=p.centroid.x,p.centroid.y;bloque(_rot(_box(x-4.5,z-3.5,x+4.5,z+3.5),39),y1,y1+6.4,liso(la,4,tm=4));bloque(_rot(_box(x-8,z-6.5,x+8,z+6.5),39),y1,y1+3.3,dict(c=BL,mod=4,pisos=[(1,'r',3.4,(.1,.85),{'v':18,'marco':0})],rem='.7'))
@hito(185789381)
def goleta(p,i,e):
    p=orient(p.simplify(.7));y1=W[i][1];yr=e['su'];S=dict(c=BL,cl=BL,mod=3.6,faja=1,fp=.5,pisos=[(4.4,'r',3.1,(.03,.86),{'v':20,'marco':0,'c':hx('8d8a84')})]+[(2.95,'r',2.9,(.06,.84),{'v':16,'marco':0,'corr':58})]*9,rem='1.0');Z,_=cuerpo(p,i,y1,S,yr=yr);H=(y1-yr-4.4*(y1-yr)/(4.4+2.95*9))/9
    if lod==0:
        for C in Z: # paños de madera corredizos, salteados
            n=max(1,round(C.L/3.6));b=C.L/n
            for f in range(9):
                for k in range(n):
                    if (k*2+f*3)%5==0:C.r4(b*k+.2,b*(k+.55),y1-H*(9-f)+.15,y1-H*(8-f)-.4,5,(120,74,52),.35)
    for r in ret(185789381)[:2]:bloque(r,y1,y1+4,dict(c=BL,mod=4,pisos=[(1,'r',3,(.1,.8),{'v':18,'marco':0})]))
@hito(185789215)
def perotti(p,i,e):
    p=orient(p.simplify(.5));yr=e['su'];y1=W[i][1];S=dict(c=BL,cl=hx('fdfdfa'),mod=3.8,faja=0,pisos=[(3.6,'r',2.2,(.25,.75),{'marco':0,'v':16}),(3.7,'r',3.6,(.34,.72),{'marco':0,'v':16})],rem='.8');Z,_=cuerpo(p,i,y1,S,yr=yr);C=Z[0];rev(*C.p(C.L*.5,0,-1.2)[::2],[(2.6,yr),(2.6,y1+2.8),(.05,y1+2.9)],BL,14 if lod==0 else 8)
    for k in range(6):C.caja(C.L*.8,C.L*.8+1.1,yr+1.4+k*.95,yr+1.6+k*.95,.7,BL)
@hito(185789339)
def escuela(p,i,e):
    p=orient(p.simplify(.8));yr=e['su'];c=hx('c9b594');y1=yr+11.2;S=dict(c=c,cl=hx('dccbaa'),mod=3.7,pisos=[(5.2,'a',1.9,(.16,.8),{}),(5,'r',1.7,(.14,.76),{'v':8})],corn=.6);cuerpo(p,i,y1,S,yr=yr);r=p.minimum_rotated_rectangle;Z=[Cara(a,b) for a,b in zip(orient(r).exterior.coords,orient(r).exterior.coords[1:])];C=min(Z,key=lambda k:k.L);A=max(k.L for k in Z);te_=hx('c4552f');n=np.array([C.n[0],C.n[1]])
    w=6.4;m=C.L/2;dosaguas(C,m-w,m+w,.3,-A-.3,y1,y1+4.6,te_,5);D=max(Z,key=lambda k:k.L);dosaguas(D,D.L*.5-5,D.L*.5+5,.6,-C.L*.5,y1,y1+4.2,te_,5);techo(p,y1-.02,te_)
@hito(185789197)
def san_juan(p,i,e):
    yr=e['su'];c=hx('d8cfbb');cl=hx('e6decc');te_=hx('cf6a3c');pb=orient(p.simplify(1.0));cuerpo(pb,i,yr+4.6,dict(c=c,cl=cl,mod=5,pisos=[(1,'r',1.5,(.3,.7),{})],rem='.4'),yr=yr)
    o=np.array([123.8,-948.4]);u=np.array([.507,.862]);r_=np.array([u[1],-u[0]]);Q=lambda a,n:tuple(o+r_*a+u*n);A,B_=Q(-7.6,0),Q(7.6,0);C=Cara(A,B_)
    if C.n[0]*u[0]+C.n[1]*u[1]>0:C=Cara(B_,A)
    L=C.L;m=L/2;al=dict(c=c,cl=cl,mod=4.6,pisos=[(1,'a',1.2,(.35,.8),{})],corn=.3);bloque(rect(C,0,L,0,-38),yr-.5,yr+9,al);dosaguas(C,-.3,L+.3,.2,-38.3,yr+9,yr+17.6,te_,5);nv=dict(c=c,cl=cl,mod=4.6,pisos=[(1,'a',1.0,(.62,.95),{})])
    # frente a dos aguas con rosetón y portal
    q(C.p(0,yr-.5,.35),C.p(L,yr-.5,.35),C.p(L,yr+9,.35),C.p(0,yr+9,.35),2,c);fronton(C,0,L,yr+9,8.9,.4,-.4,c,cl);arco(C,m,yr,yr+3,1.7,46,hx('6b4630'),.5,aro=cl,ra=.7)
    for x in(m-4.6,m+4.6):arco(C,x,yr+.6,yr+3,.7,20,VID,.46,aro=cl)
    N=16 if lod==0 else 8;yc=yr+9.4
    for r1,r0,col,n,t in((2.9,2.3,cl,.55,2),(2.3,.8,(70,84,110),.5,2),(.8,0,cl,.56,2)):
        for k in range(N):a,b=2*np.pi*k/N,2*np.pi*(k+1)/N;q(C.p(m+r0*np.cos(a),yc+r0*np.sin(a),n),C.p(m+r1*np.cos(a),yc+r1*np.sin(a),n),C.p(m+r1*np.cos(b),yc+r1*np.sin(b),n),C.p(m+r0*np.cos(b),yc+r0*np.sin(b),n),t,col)
    if lod==0:
        for k in range(12):a=2*np.pi*k/12;q(*[C.p(m+x,yc+y,.58) for x,y in((np.cos(a)*.7-.09*np.sin(a),np.sin(a)*.7+.09*np.cos(a)),(np.cos(a)*.7+.09*np.sin(a),np.sin(a)*.7-.09*np.cos(a)),(np.cos(a)*2.4+.09*np.sin(a),np.sin(a)*2.4-.09*np.cos(a)),(np.cos(a)*2.4-.09*np.sin(a),np.sin(a)*2.4+.09*np.cos(a)))],2,cl)
    a=C.p(m,0,-38);rev(a[0],a[2],[(6.4,yr),(6.4,yr+9.4),(6.8,yr+9.5),(.1,yr+14)],c,12 if lod==0 else 8);rev(a[0],a[2],[(6.9,yr+9.5),(.1,yr+14.1)],te_,12 if lod==0 else 8,5)
    x,z=116.5,-938.2;Tq=_rot(_box(x-3,z-3,x+3,z+3),-30);bloque(Tq,yr-.5,yr+25,dict(c=c,cl=cl,mod=9,pisos=[(9,None,0,(0,1)),(8,'a',.9,(.2,.6),{}),(8,'a',.9,(.2,.6),{})],corn=.35));bloque(reg(x,z,3.5),yr+25,yr+30.4,dict(c=c,cl=cl,mod=9,pisos=[(1,'a',1.7,(.1,.86),{'v':2,'cv':(58,60,66)})],corn=.5));rev(x,z,[(4.5,yr+30.4),(.1,yr+33.6)],te_,8,5);rev(x,z,[(.08,yr+33.4),(.05,yr+35.6)],(60,60,60),4)
def chalet(g,c,torre=None,pisos=2,tej='b9583a'):
    @hito(g)
    def f(p,i,e):
        q_=orient(p.simplify(.7));yr=e['su'];h=3.4*pisos;y1=yr+h;cc=hx(c);cl=osc(cc,1.12);S=dict(c=cc,cl=cl,mod=3.5,pisos=[(3.4,'a',1.9,(.05,.8),{'v':20,'c':osc(cc,.92)})]+[(3.3,'r',1.4,(.12,.74),{'v':20,'bal':1})]*(pisos-1),corn=.35);cuerpo(q_,i,y1,S,yr=yr);t_=hx(tej);R_=q_.convex_hull.buffer(.7,join_style=2).simplify(1.);talud(R_,y1-.1,y1+2.3,3.6,t_,5)
        x,z=(torre or tuple(q_.centroid.coords[0]));T=_rot(_box(x-2,z-2,x+2,z+2),-16);yt=max([c_[1] for c_ in [W[j] for j in I if cuer[j]==(g,'retiro')]]+[y1+4])
        bloque(T,y1,yt-1,dict(c=cc,cl=cl,mod=5,pisos=[(1,'a',1.4,(.3,.8),{})]));talud(T.buffer(.8,join_style=2),yt-1,yt+.7,2.2,t_,5)
for a in((185774651,'efe6d0',(38,248)),(185778263,'c9b28e',(14,112)),(185778866,'b9a888',(-38,64)),(185779167,'dcc27a',None),(185780396,'e2cfa4',None)):chalet(*a)
@hito(185778946)
def antuna(p,i,e):
    p=orient(p.simplify(.6));y1=W[i][1];yr=e['su'];S=dict(c=BL,cl=hx('fcfbf6'),tb=2,mod=3.6,pisos=[(3.5,'r',2.2,(.1,.8),{'v':14})]+[(2.9,'r',1.9,(.14,.76),{'v':14,'bal':1})]*5,rem='.9');cuerpo(p,i,y1,S,yr=yr);k=max(p.exterior.coords,key=lambda k:k[0]*.95+k[1]*.3);H=(y1-yr-3.5)/5
    if lod==0:
        for f in range(5):y=yr+3.7+H*f;rev(k[0]-.4,k[1]-.3,[(2.3,y),(2.3,y+1.0),(2.15,y+1.0),(2.15,y+.1),(.05,y+.1)],BL,14);rev(k[0]-.4,k[1]-.3,[(.05,y-.02),(2.3,y)],osc(BL,.75),14)
KIB=(1206.4,-718.2)
def kibon(g):
    @hito(g)
    def f(p,i,e):
        x,z=KIB;yr=e['su'];N=28 if lod==0 else 14;rev(x,z,[(17,yr-.6),(17,yr+3.4)],hx('dfe3e4'),N,18);rev(x,z,[(18.4,yr+3.3),(18.4,yr+3.9),(6.0,yr+5.8),(5.6,yr+5.8)],hx('eef0f0'),N,5);rev(x,z,[(5.4,yr+5.6),(5.4,yr+7.4)],hx('cfe0e6'),N//2,18);rev(x,z,[(6.0,yr+7.4),(.05,yr+9.6)],hx('eef0f0'),N//2,5)
_k=[r[0] for r in AL if r[5] and r[1].distance(Point(KIB))<6 and r[1].area>300]
if _k:kibon(_k[0])
LET={'M':'10001 11011 10101 10101 10001 10001 10001','O':'01110 11011 10001 10001 10001 11011 01110','N':'10001 11001 11001 10101 10011 10011 10001','T':'11111 00100 00100 00100 00100 00100 00100','E':'11111 10000 10000 11110 10000 10000 11111','V':'10001 10001 10001 11011 01010 01110 00100','I':'01110 00100 00100 00100 00100 00100 01110','D':'11110 10011 10001 10001 10001 10011 11110'};LET={k:v.replace(' ','') for k,v in LET.items()}
def sueltos_poc():
    global sec,lod
    PV=OSMPOLI.get('Castillo Pittamiglio')
    for lod in(0,1):
        # letras MONTEVIDEO: 14 m, de frente al este, donde las muestra la ortofoto
        sec='0v%d_%d'%(int(1188//130),int(-832//170));C=Cara((1188.6,-839.2),(1188.6,-824.8));C=C if C.n[0]>0 else Cara((1188.6,-824.8),(1188.6,-839.2));y=min(suelo(1188,-839),suelo(1188,-825))-.1;C.caja(-.5,C.L+.5,y,y+.55,.9,hx('d9d6cd'),n0=-.9);b=C.L/10;u=b*.66/5
        for k,ch in enumerate('MONTEVIDEO'):
            for f in range(7):
                fila=LET[ch][f*5:f*5+5];j=0
                while j<5:
                    if fila[j]=='1':
                        j1=j
                        while j1<5 and fila[j1]=='1':j1+=1
                        yy=y+.55+(6-f)*.44;C.caja(b*k+.24+u*j,b*k+.24+u*j1+.005,yy,yy+.445,.16,(120,150,180),n0=-.16);C.r4(b*k+.24+u*j,b*k+.24+u*j1+.005,yy,yy+.445,2,(255,255,255),.17);D=Cara(C.p(0,0,-.17)[::2],C.p(C.L,0,-.17)[::2]);D.r4(C.L-(b*k+.24+u*j1),C.L-(b*k+.24+u*j),yy,yy+.445,2,(232,232,230));j=j1
                    else:j+=1
        if PV: # Castillo Pittamiglio: ladrillo y piedra, almenas, torre y la Victoria sobre la proa
            p=orient(Polygon(PV).buffer(0).simplify(.6));x,z=p.centroid.x,p.centroid.y;sec='0v%d_%d'%(int(x//130),int(z//170));yr=suelo(x,z);c=(226,190,166);S=dict(c=c,cl=hx('cbb99c'),tm=4,mod=3.8,pisos=[(4,'a',1.7,(.05,.8),{'t':1,'c':hx('b7a88f')}),(3.6,'o',1.2,(.1,.84),{'t':4,'c':c}),(3.6,'o',1.2,(.1,.84),{'t':4,'c':c})],corn=.3,rem='alm');bloque(p,yr-.5,yr+11.4,S)
            C=max((Cara(a,b) for a,b in zip(p.exterior.coords,p.exterior.coords[1:])),key=lambda k:k.n[0]*min(k.L,8));m=C.L/2;a=C.p(m,0,-3.4);T=_rot(_box(a[0]-2.5,a[2]-2.5,a[0]+2.5,a[2]+2.5),-18);bloque(T,yr+11.4,yr+18.6,dict(c=c,cl=hx('cbb99c'),mod=6,pisos=[(1,'o',1.3,(.2,.8),{'t':4,'c':c})],corn=.35,rem='alm'))
            for s_ in(-1,1):q(C.p(m+s_*1.6,yr+4.6,0),C.p(m,yr+5.2,3.6),C.p(m,yr+7.4,4.1),C.p(m+s_*1.6,yr+7.2,0),4,osc(c,.9))
            q(C.p(m-1.6,yr+7.2,0),C.p(m+1.6,yr+7.2,0),C.p(m,yr+7.4,4.1),C.p(m,yr+7.4,4.0),2,hx('cbb99c'));v=C.p(m,0,2.9);ma_=hx('e9e5da');rev(v[0],v[2],[(.55,yr+7.3),(.42,yr+8.6),(.3,yr+9.4),(.36,yr+9.9),(.12,yr+10.2)],ma_,7)
            for s_ in(-1,1):q(C.p(m+s_*.2,yr+9.0,2.8),C.p(m+s_*1.5,yr+9.3,1.9),C.p(m+s_*1.9,yr+10.9,1.7),C.p(m+s_*.2,yr+9.9,2.8),2,ma_)
        # playa: sombrillas, puestos de guardavidas y redes de vóley
        rg=np.random.default_rng(77);pl=SU['playa'].buffer(-7);Rb=[l for l,n in zip(ejes,nom) if n=='RBLA REPUBLICA DEL PERU'];n=0;pu=[]
        cs=[hx(k) for k in 'e8463c f2c230 2f86c9 f4f2ec 3aa66b f07f2e'.split()]
        for _ in range(5000):
            if n>=190:break
            x0,z0,x1,z1=pl.bounds;x,z=rg.uniform(x0,x1),rg.uniform(z0,z1);pt=Point(x,z);d=pl.boundary.distance(pt)
            if not pl.contains(pt) or suelo(x,z)>-17.2 and rg.random()<.6 or suelo(x,z)<-20.4 or any(np.hypot(x-a,z-b)<4.2 for a,b in pu):continue
            pu.append((x,z));n+=1;y=suelo(x,z);sec='1v%d_%d'%(int(x//130),int(z//170));cc=cs[rg.integers(6)];cubo(x,z,0,.06,.06,y,y+2.1,2,(235,235,230));N=8 if lod==0 else 5
            for k in range(N):a,b=2*np.pi*k/N,2*np.pi*(k+1)/N;q((x+1.35*np.cos(b),y+1.75,z+1.35*np.sin(b)),(x+1.35*np.cos(a),y+1.75,z+1.35*np.sin(a)),(x,y+2.25,z),(x,y+2.25,z),2,cc if k%2 else hx('f7f5ef'))
            if lod==0:
                for s_ in(-1,1):a=rg.uniform(0,3);cubo(x+s_*1.0,z+.6,a,1.8,.6,y+.18,y+.3,2,cs[rg.integers(6)])
        for x,z in((330,-330),(455,-520),(610,-700),(780,-850),(960,-845)):
            pt=Point(x,z)
            if not pl.contains(pt):x,z=pl.exterior.interpolate(pl.exterior.project(pt)).coords[0] if pl.geom_type=='Polygon' else (x,z)
            y=suelo(x,z);sec='0v%d_%d'%(int(x//130),int(z//170));ro=hx('d8362c')
            for a,b in((-1,-1),(1,-1),(-1,1),(1,1)):cubo(x+a,z+b,0,.16,.16,y-.2,y+2.6,2,hx('e9e5da'))
            cubo(x,z,0,2.6,2.6,y+2.5,y+2.7,2,ro);cubo(x,z,0,2.2,2.2,y+2.7,y+3.5,2,hx('f4f2ec'));cubo(x,z,0,2.8,2.8,y+4.9,y+5.1,2,ro)
            for a,b in((-1,-1),(1,-1),(-1,1),(1,1)):cubo(x+a,z+b,0,.1,.1,y+3.5,y+4.9,2,hx('f4f2ec'))
            cubo(x+1.2,z,0,.06,.06,y+5,y+8,2,(200,200,200));q((x+1.2,y+7,z),(x+2.6,y+7,z),(x+2.6,y+7.9,z),(x+1.2,y+7.9,z),2,ro)
        for x,z,a in((505,-560,.8),(540,-600,.8),(690,-775,.8),(720,-805,.8),(870,-862,0)):
            y=suelo(x,z);sec='0v%d_%d'%(int(x//130),int(z//170));k,s_=np.cos(a),-np.sin(a)
            for e_ in(-4.6,4.6):cubo(x+k*e_,z+s_*e_,0,.12,.12,y,y+2.6,2,hx('e9e5da'))
            q((x-k*4.6,y+1.5,z-s_*4.6),(x+k*4.6,y+1.5,z+s_*4.6),(x+k*4.6,y+2.5,z+s_*4.6),(x-k*4.6,y+2.5,z-s_*4.6),48,(240,240,240))
        # faroles y bancos de la rambla
        rl=SU['ram']
        for l in Rb+[l for l,n_ in zip(ejes,nom) if n_=='RBLA MAHATMA GANDHI']:
            for s in np.arange(9,l.length,27):
                p0,p1=l.interpolate(s-.5),l.interpolate(s+.5);dx,dz=p1.x-p0.x,p1.y-p0.y
                for sg in(1,-1):
                    hit=next((o for o in np.arange(5,16,.5) if rl.contains(Point(p0.x-dz*sg*o,p0.y+dx*sg*o))),None)
                    if hit is None:continue
                    x,z=p0.x-dz*sg*(hit+.6),p0.y+dx*sg*(hit+.6);y=suelo(x,z);pt=Point(x,z)
                    if circ.distance(pt)<11.5 and alto_pista(pt)<y+12.5:continue
                    sec='1v%d_%d'%(int(x//130),int(z//170));ve=hx('3d4a4d');rev(x,z,[(.2,y),(.11,y+1),(.07,y+8.6)],ve,5);a=np.arctan2(-(-dz*sg),1) if 0 else 0;ex,ez=dz*sg,-dx*sg
                    q((x,y+8.5,z),(x+ex*2.2,y+8.9,z+ez*2.2),(x+ex*2.2,y+9.0,z+ez*2.2),(x,y+8.6,z),2,ve);cubo(x+ex*2.4,z+ez*2.4,np.arctan2(ez,ex),.9,.36,y+8.8,y+8.95,29,(255,246,225))
                    if lod==0 and int(s)%2:xb,zb=x-ex*3.2,z-ez*3.2;cubo(xb,zb,np.arctan2(dz,dx),1.9,.5,y+.1,y+.5,2,hx('4f8a5a'));cubo(xb+ex*-.25,zb+ez*-.25,np.arctan2(dz,dx),1.9,.08,y+.5,y+.95,2,hx('4f8a5a'))
    lod=0
