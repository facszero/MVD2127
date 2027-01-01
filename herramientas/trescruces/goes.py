# Acevedo Díaz entre Miguelete y Goes: hotel, casas con jardín, gimnasio y comercios. Lo ejecuta gen_tcr.py en dos partes, después de acevedo.py. Mismo marco que acevedo.py.
GOE={'HG':([(133.6,-9.3),(137.6,-9.3),(137.6,-22),(127.4,-22),(127.4,-14)],28.2),'F2':([(137.6,-13.6),(146.2,-13.6),(146.2,-21),(137.6,-21)],3.5),'F3':([(146.2,-12.4),(156.6,-12.4),(156.6,-23),(146.2,-23)],4.5),'F3B':([(156.6,-14.5),(166.3,-14.5),(166.3,-23),(156.6,-23)],4.3),
'F4':([(166.3,-9.2),(177.2,-9.2),(177.2,-22),(166.3,-22)],7.4),'F5':([(177.2,-9.2),(187.6,-9.2),(187.6,-22),(177.2,-22)],7.5),'F6':([(187.6,-9.2),(200.5,-9.2),(200.5,-12.6),(197.3,-12.6),(197.3,-22),(187.6,-22)],5.3),'F7':([(203.2,-10.5),(214,-16.7),(214,-28.5),(201.5,-28.5),(197.6,-18)],4.2),
'F8':([(214,-9.2),(221.8,-9.2),(221.8,-20.8),(214,-20.8)],7.2),'F9':([(221.8,-9.3),(230.2,-9.3),(230.2,-20.5),(221.8,-20.5)],7.7),
'G1':([(230.3,10.1),(227.4,7.1),(214,7.1),(214,17.3),(230.3,17.3)],7.3),'G2':([(214,7),(208.2,7),(208.2,15.5),(214,15.5)],4.2),'G3':([(208.2,7),(199,7),(199,13.5),(208.2,13.5)],4.3),'G4':([(199,7),(194.3,7),(194.3,8.8),(189.3,8.8),(189.3,18),(199,18)],4.6),
'G5':([(189.3,7),(177.5,7),(177.5,18),(189.3,18)],7.3),'G6':([(177.5,7),(168.8,7),(168.8,17.6),(177.5,17.6)],10.),'G7':([(168.8,7),(158.5,7),(158.5,18),(168.8,18)],4.1),'G8':([(158.5,7),(148.5,7),(148.5,18),(158.5,18)],4.),'G9':([(148.5,7),(138.2,7),(138.2,18),(148.5,18)],4.1),'G10':([(138.2,7),(127.3,7),(124.2,10.1),(124.2,15.5),(138.2,15.5)],3.9)}
GPOL={k:orient(Polygon([aw(*q_) for q_ in v[0]])) for k,v in GOE.items()};GGID={k:990201+j for j,k in enumerate(GOE)};GOE_Z=Polygon([aw(*q_) for q_ in((116,-10.5),(236,-10.5),(236,9),(116,9))]);HOTP=Polygon([aw(*q_) for q_ in((124.5,-8.7),(137.6,-8.7),(137.6,-22),(124.5,-22))]);F9P=Polygon([aw(*q_) for q_ in((221.8,-8.1),(231.4,-8.1),(231.4,-20.5),(221.8,-20.5))]);GTOD=unary_union([p.buffer(.06,join_style=2) for p in GPOL.values()]+[HOTP])
GYS={k:float(np.mean([suelo(*aw(*q_)) for q_ in v[0][:2]]))+.17 for k,v in GOE.items()}
def _parte_goe(AL):
    out=[]
    for r in AL:
        if r[0] in(905069,902044):continue
        if not r[1].intersects(GTOD) or 990000<r[0]<990200:out.append(r);continue
        cu=[]
        for k,(c,y) in enumerate(r[4]):
            d=c.difference(GTOD).buffer(-.3).buffer(.3);d=max(d.geoms,key=lambda g:g.area) if hasattr(d,'geoms') and len(d.geoms) else d
            if d.is_empty or d.area<(14 if k==0 else 7):
                if k==0:break
                continue
            cu.append((orient(Polygon(d.exterior)),y))
        if cu:out.append((r[0],cu[0][0],*r[2:4],cu,*r[5:]))
    for k,p in GPOL.items():out.append((GGID[k],p,GYS[k],GYS[k]-.5,[(p,GYS[k]+GOE[k][1])],True))
    return out
AL=_parte_goe(AL);SU['arb']=[a for a in SU['arb'] if not GOE_Z.contains(Point(a[0],a[1]))];NIC_Z=NIC_Z.union(GOE_Z)
#PARTE2
ND3=pickle.load(open(AQ+'/nic/datos3.pkl','rb'));NARJ=(214,140,50)
def en_goe(fn):
    def f(*a):
        global nw,ND,SECN;g=nw,ND,SECN;nw,ND,SECN=aw,ND3,'7goe'
        try:return fn(*a)
        finally:nw,ND,SECN=g
    return f
axg=lambda u:-.0262*(min(u,200.7)-115.9) # el eje de la calle se corre hacia el este
def toldo(C,x0,x1,y1,y0,z,c,yb): # lona inclinada con faldón
    global sec;k=sec;sec=SCV0
    for a,b in zip(np.linspace(x0,x1,4),np.linspace(x0,x1,4)[1:]):q(C.p(a,yb+y0+.25,z),C.p(b,yb+y0+.25,z),C.p(b,yb+y1,.03),C.p(a,yb+y1,.03),2,c);q(C.p(a,yb+y0,z),C.p(b,yb+y0,z),C.p(b,yb+y0+.25,z),C.p(a,yb+y0+.25,z),2,osc(c,.85))
    for x in(x0,x1):P_=[C.p(x,yb+y0+.05,z),C.p(x,yb+y1,.03),C.p(x,yb+y0+.05,.03)];q(*P_,P_[2],2,osc(c,.75))
    sec=k
def cercog(u0,u1,v,yb,h,ht,n='MUR',c=(255,)*3,paso=.15): # murete con reja arriba
    C=Cara(aw(u1,v),aw(u0,v));L_=C.L;m=max(1,round(L_/5))
    if h>.1:
        for k in range(m):
            a,b=L_*k/m,L_*(k+1)/m
            for z,s in((.12,1),(-.12,-1)):P_=[C.p(a,yb-.3,z),C.p(b,yb-.3,z),C.p(b,yb+h,z),C.p(a,yb+h,z)];U_=[nuv(n,0,0),nuv(n,b-a,0),nuv(n,b-a,min(.8,h)),nuv(n,0,min(.8,h))];ne(P_ if s>0 else P_[::-1],U_ if s>0 else U_[::-1],c)
            ne([C.p(a,yb+h,.12),C.p(b,yb+h,.12),C.p(b,yb+h,-.12),C.p(a,yb+h,-.12)],[nuv('GRI',*w) for w in((0,1),(5,1),(5,1.3),(0,1.3))])
    if ht>h:nreja(C,.05,L_-.05,yb+h,yb+ht,-.01,NEG,paso,None,.022,False);lod and nba(C,0,L_,yb+ht-.05,yb+ht,0,NEG,.03)
def hotel(yb):
    global sec
    V=[aw(*w) for w in((124.5,-8.7),(137.6,-8.7),(137.6,-21.8),(124.5,-21.8))];P0=5.4;H=28.2;cols=[(0,1),(3,0)]
    for k,(a,b) in enumerate(((1,0),(0,3))): # frente y cara de Miguelete llevan la misma composición
        C=Cara(V[a],V[b]);nmuro(C,'HOT',yb,0,13.1,[(0,13.1,P0,H)])
        for x0,x1,y0,y1,z in ND['HOT'].get('marcos',[]):
            for w in((x0-.16,x1+.16,y0-.16,y0),(x0-.16,x1+.16,y1,y1+.16),(x0-.16,x0,y0,y1),(x1,x1+.16,y0,y1)):nba(C,w[0],w[1],yb+w[2],yb+w[3],.55,(70,92,120),.25)
    nlat(V[2],V[1],yb+P0-.1,yb+H,'BLC',(232,226,214));nlat(V[3],V[2],yb+P0-.1,yb+H,'BLC',(232,226,214));Q_=orient(Polygon(V));ntecho(Q_,yb+H-.3,(170,104,80));k=sec;sec=SCV0;techo(Q_,yb+P0,NARJ);sec=k # cielorraso naranja
    for u0,u1,v0,v1,h in((128.6,137.3,-21.6,-13.6,30.3),(130.4,137.3,-21.6,-16.4,33.4)):
        W_=[aw(*w) for w in((u0,v1),(u1,v1),(u1,v0),(u0,v0))];[nlat(W_[(i+1)%4],W_[i],yb+H-.4,yb+h,'BLC',(214,206,194)) for i in range(4)];ntecho(orient(Polygon(W_)),yb+h,(150,146,140))
    G_=[aw(*w) for w in GOE['HG'][0]];C=Cara(G_[1],G_[0]);nmuro(C,'HG',yb,9,9+C.L,[(9,9+C.L,0,5.4)],tapa=False);D_=Cara(G_[0],G_[4]);nmuro(D_,'HG',yb,1,1+D_.L,[(1,1+D_.L,0,5.4)],tapa=False);E_=Cara(G_[4],G_[3]);nmuro(E_,'HG',yb,2,2+E_.L,[(2,2+E_.L,0,5.4)],tapa=False);nlat(G_[2],G_[1],yb-.5,yb+5.4,'BLC')
    sec=SCV0
    for u,v,a,b in((125.,-9.3,.6,1.1),(127.9,-9.3,.6,1.1),(125.,-14.5,.6,1.1),(125.,-21,.6,1.1)):x,z=aw(u,v);cubo(x,z,np.arctan2(AU[1],AU[0]),a,b,yb-.3,yb+5.4,41,(150,154,160))
    x,z=aw(129.7,-9.9);cubo(x,z,np.arctan2(AU[1],AU[0]),3.6,.3,yb-.2,yb+1.05,41,(160,164,170));sec=k
def casa_goe(k):
    global sec,lod,SCV,SCV0
    pu,H=GOE[k];yb=GYS[k];V=[aw(*q_) for q_ in pu];c_=GPOL[k].centroid;SCV=SCV0='0v%d_%d'%(int(c_.x//130),int(c_.y//170));T=yb+H-.35;n=len(V);tec=(176,170,160)
    for lod in(0,1):
        sec=SECN;C=Cara(V[1],V[0])
        if k=='HG':hotel(yb);continue
        if k=='G1':
            nmuro(C,k,yb,0,C.L,[(0,C.L,0,H)]);F_=Cara(V[2],V[1]);nmuro(F_,k,yb,C.L,C.L+F_.L);S_2=Cara(V[0],V[4]);nmuro(S_2,'G1S',yb,x1=S_2.L);nlat(V[3],V[2],yb-.5,yb+H-.3);nlat(V[4],V[3],yb-.5,yb+H-.3);ntecho(GPOL[k],T,tec);naire(F_,k,yb,C.L) if 0 else None
            # balcón corrido que dobla la esquina
            pb=[aw(*w) for w in((230.35,11.5),(230.35,9.9),(229.9,8.),(229.2,7.),(227.9,6.3),(226.5,6.15),(215.8,6.15),(215.3,7.1))];y0,y1=yb+3.35,yb+4.15;s0=0
            for a,b in zip(pb,pb[1:]):
                K=Cara(b,a);ne([K.p(0,y0),K.p(K.L,y0),K.p(K.L,y1),K.p(0,y1)],[nuv(k,2+s0%4,3.38),nuv(k,2+s0%4+min(K.L,10),3.38),nuv(k,2+s0%4+min(K.L,10),4.08),nuv(k,2+s0%4,4.08)]);s0+=K.L if K.L<5 else 0
            pq=orient(Polygon([*pb,aw(227.4,7.2),aw(229.9,9.8)]).buffer(0));pq=max(pq.geoms,key=lambda g:g.area) if hasattr(pq,'geoms') else pq;ntecho(orient(Polygon(pq.exterior)),y1,(206,198,182));ntecho(orient(Polygon(pq.exterior)),y0,(120,112,100))
            toldo(C,-.2,C.L+.2,3.25,2.45,1.5,(178,36,44),yb)
            if not lod: # cajones de fruta
                g=sec;sec=SCV0;r=np.random.default_rng(4);an=np.arctan2(C.p(1,0)[2]-C.p(0,0)[2],C.p(1,0)[0]-C.p(0,0)[0])
                for i,(x,z,y) in enumerate([(a,b,h) for a in(.5,1.35,2.2,3.05) for b,h in((.55,.75),(1.15,.38))]):
                    p=C.p(x,yb+y,z);cubo(p[0],p[2],an,.75,.5,yb,p[1],2,(168,122,70))
                    for j in range(6):w=C.p(x+r.uniform(-.28,.28),yb+y,z+r.uniform(-.16,.16));cubo(w[0],w[2],r.uniform(0,3),.15,.15,w[1],w[1]+.11,2,((232,136,36),(206,62,40),(122,160,56),(236,190,66))[(i+j//3)%4])
                sec=g
        elif k=='G10':
            F_=Cara(V[2],V[1]);nmuro(C,k,yb,0,C.L);nmuro(F_,k,yb,C.L,C.L+F_.L);S_2=Cara(V[3],V[2]);nmuro(S_2,k,yb,9.6,9.6+S_2.L);nlat(V[4],V[3],yb-.5,T);nlat(V[0],V[4],yb-.5,T);ntecho(GPOL[k],T,tec)
        elif k=='G4':
            nmuro(C,k,yb,0,C.L);R_=Cara(V[3],V[2]);nmuro(R_,k,yb,4.7,4.7+R_.L);nlat(V[2],V[1],yb-.3,yb+H,'GRI');[nlat(V[(j+1)%n],V[j],yb-.5,yb+H-.3) for j in(3,4,5)];ntecho(GPOL[k],T,tec)
            cercog(189.4,193.3,7.1,yb,.85,1.15,'GRI') if 0 else None;K=Cara(aw(189.4,7.15),aw(193.2,7.15));ncar([K.p(0,yb-.2,.1),K.p(K.L,yb-.2,.1),K.p(K.L,yb+.8,.1),K.p(0,yb+.8,.1)],'GRI',2,2);ncar([K.p(0,yb+.8,.1),K.p(K.L,yb+.8,.1),K.p(K.L,yb+.8,-.1),K.p(0,yb+.8,-.1)],'GRI',3,3);ncar([K.p(K.L,yb-.2,-.1),K.p(0,yb-.2,-.1),K.p(0,yb+.8,-.1),K.p(K.L,yb+.8,-.1)],'GRI',2,2);nreja(K,.1,K.L-.1,yb+.8,yb+1.15,0,NEG,.14,lat=False)
            if not lod:[npla(K,x,yb+y,-.7,s,205) for x,y,s in((.5,.9,.6),(1.4,.7,.5),(2.6,1.2,.8),(3.3,1.7,.75),(3.2,.8,.6))]
        elif k=='F7':
            nmuro(C,k,yb,x1=C.L);nlat(V[0],V[4],yb-.5,yb+H-.2,'LAT',(240,226,196));[nlat(V[(j+1)%n],V[j],yb-.5,yb+H-.2) for j in(1,2,3)];ntecho(GPOL[k],T,tec);cercog(200.6,211.5,-9.35,yb,.8,1.9);cercog(211.5,213.9,-9.35,yb,0,1.95,paso=.11)
            if not lod:K=Cara(aw(213.9,-9.35),aw(200.6,-9.35));[npla(K,x,yb+y,-z,s,205) for x,y,z,s in((.9,.8,.9,.75),(2.,.6,1.,.5),(8.3,.9,1.2,.9),(9.4,1.2,1.5,1.),(10.4,.8,1.,.7),(5.,.4,1.,.45))]
        elif k=='F6':
            nmuro(C,k,yb);[nlat(V[(j+1)%n],V[j],yb-.5,yb+H-.3) for j in range(1,n)];ntecho(GPOL[k],T,tec)
        elif k=='F9':
            yo=ND[k]['W'] and 3.68;nmuro(C,k,yb,0,C.L,[(0,C.L,0,yo)],cajas=False,tapa=False);S_2=Cara(V[2],V[1]);nmuro(S_2,'F9S',yb,0,S_2.L,[(0,S_2.L,0,yo)],cajas=False,tapa=False);B=[aw(*w) for w in((221.8,-8.1),(231.4,-8.1),(231.4,-20.5),(221.8,-20.5))];nmuro(Cara(B[1],B[0]),k,yb,0,9.6,[(0,9.6,yo,H)]);W_=Cara(B[2],B[1]);nmuro(W_,'F9S',yb,0,11.2,[(0,11.2,yo,H)]);nlat(Cara(B[2],B[1]).p(1.2,0)[::2],B[2],0,0) if 0 else None
            nlat(B[0],B[3],yb+yo,yb+H);nlat(B[3],B[2],yb,yb+H);P_=orient(Polygon(B));ntecho(P_,T,tec);ntecho(P_,yb+yo,(120,112,104))
            g=sec;sec=SCV0
            for u,v in((231,-8.5),(231,-14)):x,z=aw(u,v);cubo(x,z,0,.22,.22,yb-.2,yb+yo,41,(120,122,126))
            sec=g;K=Cara(aw(231.3,-8.05),aw(226.8,-8.05));nba(K,0,K.L,yb+2.95,yb+3.65,.02,(36,50,104),.12);x,z=aw(228.4,-15);g=sec;sec=SCV0;rev(x,z,[(.65,T),(.65,T+1.2),(.4,T+1.4),(.3,T+1.7),(.01,T+1.75)],(150,146,138),9);sec=g
        else:
            nmuro(C,k,yb,x1=C.L);naire(C,k,yb);al=.3 if k!='F2' else .05;[nlat(V[(j+1)%n],V[j],yb-.6,yb+H-al) for j in range(1,n)];ntecho(GPOL[k],T,tec) if k!='F2' else None
            if k=='F2':
                P3=lambda u,v,y:(aw(u,v)[0],yb+y,aw(u,v)[1]);g=sec;sec=SCV0;falda(P3(146.3,-13.1,3.3),P3(137.6,-13.1,3.3),P3(137.6,-17.3,5.),P3(146.3,-17.3,5.),(64,104,88));falda(P3(137.6,-21.3,3.3),P3(146.3,-21.3,3.3),P3(146.3,-17.3,5.),P3(137.6,-17.3,5.),(64,104,88));sec=g
                for u,b in((137.6,(-21,-13.6)),(146.2,(-13.6,-21))):ne([P3(u,b[0],3.3),P3(u,b[1],3.3),P3(u,-17.3,5.),P3(u,-17.3,5.)],[nuv('LAT',*w) for w in((0,0),(5,0),(2.5,2),(2.5,2))])
                W_=[aw(*w) for w in((144.5,-12.6),(145.9,-12.6),(145.9,-13.8),(144.5,-13.8))]
                for i in range(4):K=Cara(W_[(i+1)%4],W_[i]);ne([K.p(0,yb-.3),K.p(K.L,yb-.3),K.p(K.L,yb+5.8),K.p(0,yb+5.8)],[nuv('CHI',0,0),nuv('CHI',K.L,0),nuv('CHI',K.L,5.8),nuv('CHI',0,5.8)])
                ntecho(orient(Polygon(W_)).buffer(.12,join_style=2),yb+5.85,(110,98,84));cercog(137.7,146.1,-9.35,yb,.75,1.95)
                if not lod:K=Cara(aw(146.1,-9.35),aw(137.7,-9.35));[npla(K,x,yb+y,-z,s,205) for x,y,z,s in((.7,.7,.8,.6),(1.9,.9,1.2,.8),(3.1,1.4,1.6,1.05),(4.3,1.,1.1,.85),(5.6,.7,.9,.65),(6.9,.8,1.1,.7),(7.7,.6,.7,.5))]
            if k=='F3':
                K=Cara(aw(156.5,-9.35),aw(146.3,-9.35))
                def pil(x0,x1,h):
                    for z,s in((.14,1),(-.14,-1)):P_=[K.p(x0,yb-.3,z),K.p(x1,yb-.3,z),K.p(x1,yb+h,z),K.p(x0,yb+h,z)];U_=[nuv('BLC',1,1),nuv('BLC',1+x1-x0,1),nuv('BLC',1+x1-x0,1+h),nuv('BLC',1,1+h)];ne(P_[::s],U_[::s])
                    for x,s in((x0,1),(x1,-1)):P_=[K.p(x,yb-.3,-.14),K.p(x,yb-.3,.14),K.p(x,yb+h,.14),K.p(x,yb+h,-.14)];ne(P_[::s],[nuv('BLC',1,1),nuv('BLC',1.3,1),nuv('BLC',1.3,2),nuv('BLC',1,2)][::s])
                    nba(K,x0-.04,x1+.04,yb+h,yb+h+.1,-.18,(164,92,66),.36)
                for w in((0,.45,1.7),(2.,2.5,1.7),(2.5,4.7,.95),(4.7,5.2,1.7),(7.1,7.6,1.7),(9.6,10.1,1.7)):pil(*w)
                for a,b in((.5,1.95),(5.25,7.05)):nreja(K,a,b,yb+.15,yb+1.6,0,NEG,.13,None,.02,False)
                nreja(K,2.55,4.65,yb+1.,yb+1.55,0,NEG,.13,None,.02,False);nreja(K,7.65,9.55,yb+.1,yb+1.6,0,NEG,.13,None,.02,False)
            if k=='F4':
                for j,(a,b,c,d) in enumerate((ND[k]['bal'],ND[k]['bal2'])):ncaj(C,k,a,b,c,d,yb,.8)
                sh=(6.69,10.7)
            if k=='F5':a,b,c,d=ND[k]['bal'];ncaj(C,k,a,b,c,d,yb,1.);ncaj(C,k,a,b,c-.02,c+.12,yb,1.06)
            if k=='F8':
                a,b,c,d=ND[k]['toldo'];toldo(C,max(0,a),b,d,c,1.7,(34,74,190),yb)
                for w in ND[k]['reja']:nreja(C,w[0],w[1],yb+w[2],yb+w[3]+.3,.9,NEG,.13,None,.02,False)
            if k=='G9':
                W_=[aw(*w) for w in((139.5,8.5),(134.5,8.5),(134.5,13.2),(139.5,13.2))];y0=yb+H-.5;K=Cara(W_[1],W_[0]);nmuro(K,'G9U',y0+.15,x1=5.);[nlat(W_[(j+1)%4],W_[j],y0,y0+2.85,'BLC') for j in(1,2,3)];ntecho(orient(Polygon(W_)),y0+2.9,tec);nreja(C,.2,10.2,yb+H,yb+H+.45,-.1,(150,152,154),.22,None,.014,False)
            if k=='G2':pass
            for u_,v_ in {'F4':[(168.3,-12)],'F5':[(184,-15)],'G3':[(206.2,10)],'G6':[(176.5,9)]}.get(k,[]):
                X_=aw(u_,v_);g=sec;sec=SCV0;cubo(X_[0],X_[1],0,1.1,1.1,T,T+.9,2,(160,154,146));k!='G6' and rev(X_[0],X_[1],[(.5,T+.9),(.5,T+1.9),(.3,T+2.1),(.01,T+2.15)],(60,62,68),8);sec=g
    lod=0
for _k in GGID:H_[GGID[_k]]=(lambda k:en_goe(lambda p,i,e:casa_goe(k)))(_k)
GARB=[(139.,-5.9,4.6,1.1,41,1),(163.,-6.6,10.5,4.,42,0),(187.9,-7.2,12.,4.6,43,0),(201.,-7.4,11.,4.2,44,0),(224.,3.4,12.5,4.8,45,0),(183.6,3.9,11.,3.8,46,0),(161.,4.2,13.5,5.4,47,0),(130.5,5.2,11.5,4.8,48,0)]
def calle_goe():
    global sec,lod;NAL=.17;lo=lambda x,z:((x-AA[0])*AU[0]+(z-AA[1])*AU[1],(x-AA[0])*AV[0]+(z-AA[1])*AV[1]);casas=unary_union(list(GPOL.values())+list(APOL.values()));TM_=[];b=GOE_Z.buffer(30).bounds
    for n_,p_,I_,_ in SU['mallas']:
        if n_ in('aceras','manzanas','manzanas2','explanada','pasto','cordones'):t_=p_[I_];c_=t_.mean(1);TM_+=list(t_[(c_[:,0]>b[0])&(c_[:,0]<b[2])&(c_[:,2]>b[1])&(c_[:,2]<b[3])])
    tm=STRtree([Polygon(k[:,[0,2]]) for k in TM_])
    def sa(x,z):
        y=suelo(x,z)+NAL
        for j in tm.query(Point(x,z),predicate='dwithin',distance=.01):
            (x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=TM_[j];d=(x1-x0)*(z2-z0)-(x2-x0)*(z1-z0)
            if abs(d)>1e-4:a=((x-x0)*(z2-z0)-(x2-x0)*(z-z0))/d;b=((x1-x0)*(z-z0)-(x-x0)*(z1-z0))/d;y=max(y,y0+a*(y1-y0)+b*(y2-y0)+.05)
        return y-NAL
    pz=lambda *w:Polygon([aw(*k) for k in w]);cal=SU['cal'];este=pz((124,-10),(230.3,-10),(230.3,-7),(124,-6.5));oeste=pz((127.3,7.2),(227.4,7.2),(227.4,4.6),(127.3,4.6))
    jar=unary_union([pz((137.7,-9.45),(146.1,-9.45),(146.1,-13.6),(137.7,-13.6)),pz((200.6,-9.45),(213.9,-9.45),(213.9,-16.6),(203.3,-10.5))]).difference(casas)
    lib=SU['ace'].intersection(pz((118,-9.6),(234,-9.6),(234,7.4),(118,7.4))).union(este).union(oeste).union(pz((124.4,-9),(137.6,-9),(133.6,-9.4),(127.4,-14),(127.4,-22),(124.4,-22))).union(pz((146.2,-9),(156.6,-9),(156.6,-12.4),(146.2,-12.4))).union(pz((189.3,7),(194.3,7),(194.3,8.8),(189.3,8.8))).difference(casas).difference(cal).difference(jar)
    for lod in(0,1):
        sec=SECN;p_=2. if lod else 1.
        for i in np.arange(116,236,p_):
            for j in np.arange(-24,10,p_):
                c=Polygon([aw(i,j),aw(i+p_,j),aw(i+p_,j+p_),aw(i,j+p_)]).intersection(lib)
                for g in [k for k in (c.geoms if hasattr(c,'geoms') else [c]) if k.geom_type=='Polygon' and k.area>.02]:
                    for t in cdt(g).geoms:
                        V=orient(t).exterior.coords[:3][::-1];P_=[(v[0],sa(*v)+NAL,v[1]) for v in V];W4=[nuv('VER',lo(*v)[0]-i+i%4,lo(*v)[1]-j+(j+40)%4) for v in V];ne([*P_,P_[2]],[*W4,W4[2]])
        for u,v,*_,jv in GARB:w=.7 if not jv else .5;V=[aw(u-w,v+w),aw(u+w,v+w),aw(u+w,v-w),aw(u-w,v-w)];ne([(x,sa(x,z)+NAL+.015,z) for x,z in V],[nuv('TIE',*k) for k in((0,0),(1.5,0),(1.5,1.5),(0,1.5))])
        for g in (jar.geoms if hasattr(jar,'geoms') else [jar]):
            c_=g.centroid;sec='0v%d_%d'%(int(c_.x//130),int(c_.y//170))
            for t in cdt(g).geoms:V=orient(t).exterior.coords[:3][::-1];P_=[(v[0],sa(*v)+NAL+.05,v[1]) for v in V];q(*P_,P_[2],2,(58,96,40))
    lod=0
    for u,v,h,r,s,jv in GARB:platano(u,v,h,r,s,bool(jv))
    PO=[(128.5,-5.7,1),(157,-6.5,1),(186,-7.,1),(213,-7.3,1),(141.5,4.7,-1),(171,4.,-1),(199,3.3,-1)];U4=[nuv('BLA',.2,.2)]*4
    for lod in(0,1):
        for u,v,s in PO:
            x,z=aw(u,v);y=suelo(x,z);sec='1v%d_%d'%(int(x//130),int(z//170));rev(x,z,[(.15,y-.1),(.11,y+5),(.085,y+8.6)],(140,128,112),7 if not lod else 4);e=AV*s;q((x,y+8.1,z),(x+e[0]*2,y+8.5,z+e[1]*2),(x+e[0]*2,y+8.58,z+e[1]*2),(x,y+8.2,z),2,(90,92,92));cubo(x+e[0]*2.1,z+e[1]*2.1,np.arctan2(e[1],e[0]),.75,.3,y+8.44,y+8.58,29,(255,240,214))
            if not lod:LUZ.append((x,z))
        sec=SECN
        for A_,B_ in [(PO[i],PO[i+1]) for i in(0,1,2,4,5)]:
            for dy in(7.9,7.5,7.1):
                (x0,z0),(x1,z1)=aw(*A_[:2]),aw(*B_[:2]);a,b=np.array((x0,suelo(x0,z0)+dy,z0)),np.array((x1,suelo(x1,z1)+dy,z1));n=10 if not lod else 4;L_=[a+(b-a)*t-[0,2.2*t*(1-t),0] for t in np.linspace(0,1,n+1)];[ne([p0,p1,p1+[0,.03,0],p0+[0,.03,0]],U4,(26,26,28)) for p0,p1 in zip(L_,L_[1:])]
        if not lod: # hojas sueltas
            rn=np.random.default_rng(92)
            for k in range(700):
                u=rn.uniform(122,230);e=axg(u)
                if rn.random()<.6:v=e+(-3.7+abs(rn.normal(0,.22))) if rn.random()<.5 else e+3.7-abs(rn.normal(0,.22))
                else:t=GARB[rn.integers(1,8)];u,v=t[0]+rn.normal(0,1.6),t[1]+rn.normal(0,.7)
                x,z=aw(u,v);y=suelo(x,z)+(.03 if cal.contains(Point(x,z)) else NAL+.02);a=rn.uniform(0,6.3);w=rn.uniform(.05,.1);c=osc((188,122,48) if rn.random()<.6 else (150,92,44),rn.uniform(.7,1.15));k0,s0=np.cos(a)*w,np.sin(a)*w;ne([(x+k0,y,z+s0),(x+s0*.7,y+.015,z-k0*.7),(x-k0,y,z-s0),(x-s0*.7,y+.02,z+k0*.7)],U4,c)
    lod=0;cor=lambda p:[(float(a),float(b)) for a,b in p.exterior.coords[:-1]]
    for k,p in GPOL.items():EXTRA_H.append((GYS[k]-1,GYS[k]+GOE[k][1],cor(p)))
    EXTRA_H.append((GYS['HG']+5.4,GYS['HG']+28.2,cor(HOTP)));EXTRA_H.append((GYS['F9']+3.68,GYS['F9']+7.7,cor(F9P)))
    for w,h in((((137.7,-9.2),(146.1,-9.2),(146.1,-9.5),(137.7,-9.5)),2.),(((146.3,-9.2),(156.5,-9.2),(156.5,-9.5),(146.3,-9.5)),1.8),(((200.6,-9.2),(213.9,-9.2),(213.9,-9.5),(200.6,-9.5)),2.),(((189.4,7),(193.2,7),(193.2,7.3),(189.4,7.3)),1.2)):p=pz(*w);y=suelo(p.centroid.x,p.centroid.y);EXTRA_H.append((y-1,y+h,cor(p)))
    for u,v,r,h in [(a[0],a[1],.42 if not a[5] else .15,4) for a in GARB]+[(125.,-9.3,.5,5),(127.9,-9.3,.5,5),(125,-14.5,.5,5),(125,-21,.5,5),(231,-8.5,.2,3.5),(231,-14,.2,3.5)]:x,z=aw(u,v);y=suelo(x,z);EXTRA_H.append((y-1,y+h,cor(Point(x,z).buffer(r,quad_segs=2))))
calle_goe=en_goe(calle_goe)
