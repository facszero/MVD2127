# Generador de Parque Rodó y la punta del faro: viste los volúmenes medidos, suma emblemáticos, parque, tránsito y peatones.
import sys,os,time,zlib,collections,pickle,json;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ)
from base import *;import base
from shapely.geometry.polygon import orient
from shapely import constrained_delaunay_triangles as _cdt,GeometryCollection
def cdt(p):
    for g in(p,p.simplify(.02).buffer(0),p.buffer(.01).buffer(-.01),p.convex_hull):
        try:return _cdt(g)
        except Exception:pass
    return GeometryCollection()
T0=time.time();NUC=os.environ.get('NUCLEO',os.path.join(AQ,'..','barrio'));SU=pickle.load(open(AQ+'/suelo.pkl','rb'));AL=pickle.load(open(AQ+'/alturas.pkl','rb'));FL=SU['FL'];gX,gZ,gNX,gNZ=SU['g'];TZ=np.load(AQ+'/traza.npy')
def suelo(x,z):
    u=min(max((x-gX)/4,0),gNX-1.001);v=min(max((z-gZ)/4,0),gNZ-1.001);i,j=int(u),int(v);a,b=u-i,v-j
    return float((FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b)
circ=LineString([(p[0],p[2]) for p in TZ]+[(TZ[0,0],TZ[0,2])]);NC=len(TZ)
alto_pista=lambda pt:TZ[int(circ.project(pt)/circ.length*NC)%NC,1]
ejes=[l for n,l in VIAS if l.intersects(PER.buffer(60))];nom=[n for n,l in VIAS if l.intersects(PER.buffer(60))];te=STRtree(ejes)
exec(compile(open(AQ+'/fuera.py').read(),'fuera.py','exec'))
W=[];cuer={};ED={}
for g,p,su,smin,cu,det in AL:
    if cu[0][0].area<9 or g in FUERA_G:continue
    if su==-9. and not det: # altura supuesta: se apoya en el terreno
        k_=suelo(*p.representative_point().coords[0]);cu=[(cu[0][0],cu[0][1]+9+k_)];su,smin=k_,min(suelo(*k) for k in p.exterior.coords)
    k0=len(W);ant=smin-.5
    for j,(q_,y1) in enumerate(cu):
        W.append([ant if j==0 else y1b,y1,q_]);cuer[len(W)-1]=(g,'base' if j==0 else 'retiro')
        if j==0:y1b=y1;yprev=y1
        else:
            # el retiro arranca en el techo que tiene debajo
            ab=[c[1] for c in cu[:j] if c[0].buffer(.3).contains(q_.representative_point()) and c[1]<y1-.5];W[-1][0]=max(ab) if ab else cu[0][1]
    c_=cu[0][0].representative_point();ED[g]=dict(gid=g,nombre=None,zona='B' if det else 'C',posicion_local=[c_.x,su,c_.y],altura_modelo_m=max(c[1] for c in cu)-su,su=su)
P=[orient(Polygon(w[2].exterior)) for w in W];I=[i for i in cuer if P[i].area>1];tr=STRtree([P[i] for i in I])
exec(compile(open(os.path.join(NUC,'nucleo.py')).read(),'nucleo.py','exec'));exec(compile(open(os.path.join(NUC,'hitos.py')).read(),'hitos.py','exec'));H_.clear();HEC=set()
COM=('BV ESPAÑA','GONZALO RAMÍREZ','CONSTITUYENTE','21 DE SETIEMBRE','MALDONADO','CANELONES','JACKSON','PABLO DE MARÍA','JULIO HERRERA','SALTERAIN','EDUARDO ACEVEDO');NEON=('BV ESPAÑA','GONZALO RAMÍREZ','CONSTITUYENTE','21 DE SETIEMBRE','ARTIGAS','RAMBLA WILSON','JACKSON')
VUELO=lambda C:min(circ.distance(Point(C.p(x,0,1.3)[::2])) for x in(0,C.L/2,C.L))>10.4
PAL=[hx(k) for k in 'f3f1ea ece8de e2dccf f2ecdf dcd6ca d2d0ca e8dfd0 f6f3ee e6e2d8 d9c9b2 e9d9bd cfc8bb'.split()];PCA=[hx(k) for k in 'e9dfc8 e3cfa6 d9b79a c9d3cf d8c0b4 efe9dc e4c9a0 b7c4c8 d99f82 f1ede2'.split()]
TIPO.update({'balcon':(3.7,2.85,3.7,2.6,2.0,(16,52),2,'cajon pretil'),'balconvid':(3.9,2.85,3.9,3.1,2.1,(18,16),2,'cajonV pretil'),'balconlad':(3.7,2.85,3.6,2.3,1.9,(16,52),4,'cajon pretil'),'corrido':(3.9,2.9,3.6,2.8,2.1,(16,18),2,'balconcorrido pretil'),'casa':(3.3,3.0,3.4,1.4,1.5,(52,20),2,'marco'),'casona':(3.7,3.2,3.2,1.2,1.9,(20,8),2,'balcon marco cornisa'),'apto50':(3.7,3.0,3.1,1.7,1.6,(52,14),2,'faja pretil')})
TIPO['aula']=(4.6,3.8,2.5,2.05,2.05,(18,20),41,'faja pretil');TIPO['clinica']=(4.4,3.6,2.9,1.6,1.7,(18,20),2,'faja pretil');LEJ.update({'aula':(54,6,4),'clinica':(54,6,4),'balcon':(54,6,4),'balconvid':(25,4,4),'balconlad':(54,6,4),'corrido':(54,6,4),'casa':(24,3,2),'casona':(24,3,2),'apto50':(49,4,8)})
def tipo(e,h,rn):
    ar=e.get('area',150)
    if h<5.2:L=['casa']*6+['casona']*3+['racional','eclectico']
    elif h<11.5:L=['casa']*5+['casona']*4+['racional']*2+['apto50']+['eclectico']*2+['quinta']*(4 if ar>170 else 1)
    elif h<21:L=['apto50']*4+['deco']*2+['ladrillo']+['balcon']*2+['balconlad']+['racional']
    else:L=['balcon']*7+['balconlad']*3+['corrido']*3+['balconvid']*3+['apto50']*2+['deco']
    return L[rn.integers(len(L))]
EXTRA_H=[];FUT=[]
def fq(a,b,c,e,u,col):FUT.append(((a,b,c,e),u,col))
lib=open(os.path.join(NUC,'letras.py')).read();exec(compile(lib,'letras.py','exec'));exec(compile(open(AQ+'/hitos_rod.py').read(),'hitos_rod.py','exec'));exec(compile(open(AQ+'/juegos.py').read(),'juegos.py','exec'));exec(compile(open(AQ+'/juegos26.py').read(),'juegos26.py','exec'));exec(compile(open(AQ+'/sudestada.py').read(),'sudestada.py','exec'))
exec(compile(open(os.path.join(NUC,'casas.py')).read(),'casas.py','exec'));ARB=[]
nf=0;ntej=0;FREN=[];MEDI=[]
for i in I:
    g,t=cuer[i];e=ED[g]
    if g in H_:
        if t=='base' and g not in HEC:
            HEC.add(g);x,_,zz=e['posicion_local'];sec='0v%d_%d'%(int(x//130),int(zz//170))
            for lod in(0,1):rn=np.random.default_rng(g%99991);H_[g](orient(P[i].simplify(.12)),i,e)
            lod=0
        continue
    y0,y1=W[i][0],W[i][1];z=e['zona'];p=P[i].simplify(.15 if z=='B' else .6)
    if p.geom_type!='Polygon' or p.area<4 or y1-y0<.6:continue
    p=orient(p);rn=np.random.default_rng(zlib.crc32(str(g).encode()));x,_,zz=e['posicion_local'];base=t=='base';h=e['altura_modelo_m'];e['area']=p.area;tp=material(tipo(e,h,rn),rn);fz=FORZ.get(int(g)) or FORZ.get(int(g)//100);tp=fz[0] if fz else tp;c=fz[1] if fz else color_de(tp,rn) if tp in CASAS or tp=='eclectico' or h<11.5 and rn.random()<.5 else PAL[rn.integers(12)];DES=int(rn.integers(3))
    if TIPO[tp][6]==4:c=(238,226,214)
    c=osc(c,rn.uniform(.9,1.02));stats[tp]+=base;ysb=e['su'] if z=='C' else min(suelo(*k) for k in p.exterior.coords[:-1]);bajo=y0-.4 if base else y0;co=list(p.exterior.coords)
    if z=='C': # fondo: una sola versión liviana
        d_=PER.distance(Point(x,zz));sec='2v%d_%d'%(int(x//390),int(zz//390));lod=0
        for a,b in zip(co,co[1:]):
            L=np.hypot(a[0]-b[0],a[1]-b[1])
            if L<(.6 if d_<200 else 2.5):continue
            C=Cara(a,b);m=C.p(L/2,0,.5);v=max([W[I[j]][1] for j in tr.query(Point(m[0],m[2]),predicate='within') if I[j]!=i],default=-99)
            if v>=y1-1:continue
            if d_>70:C.r4(0,L,max(bajo,v),y1,24 if h<12 else 54,osc(c,.95))
            else:lejana(C,max(bajo,v),y1,ysb,tp,c)
        techo(p,y1,hx('a5654c') if h<10 and rn.random()<.35 else hx('b0aaa0'));continue
    sec='0v%d_%d'%(int(x//130),int(zz//170));ph=.75 if y1-ysb>8 else .45;lejos=p.distance(circ)>11.5;frentes=[]
    for a,b,v in tramos(co,i,y1,bajo):
        C=Cara(a,b);m=C.p(C.L/2,0,.45);pm=Point(m[0],m[2])
        if v>=y1-.15:continue
        L=C.L;libre=v<-90 or (not base and v<=y0+.3);calle=None
        if libre and L>1.6:
            ray=LineString([(m[0],m[2]),(m[0]+C.n[0]*4,m[2]+C.n[1]*4)])
            if not any(I[j]!=i and W[I[j]][1]>y0+1.5 for j in tr.query(ray,predicate='intersects')):
                js=te.query(pm,predicate='dwithin',distance=30)
                if len(js):calle=nom[min(js,key=lambda j:ejes[j].distance(pm))]
                elif h>14 and L>3.2 or len(te.query(pm,predicate='dwithin',distance=70)):calle='-'
        ys=suelo(m[0],m[2]) if base else y0;yb=max(bajo,v)
        if calle and y1-ys>2.4:
            nf+=1;lod=0;fachada(C,bajo,y1,ys,tp,c,rn,'C' if calle=='-' else z,None if tp in('aula','clinica') else calle,base)
            if lejos and tp not in CASAS:pretil(C,y1,c,ph,False,z)
            lod=1;lejana(C,bajo,y1,ys,tp,c);lod=0
            if base and calle!='-':frentes.append((L,C,ys,y1))
            if calle!='-':FREN.append((a,b,ys,y1,calle,i))
            pt=Point(C.p(L/2,0,1)[::2])
            if base and calle!='-' and any(k in calle for k in NEON) and y1-ys>9 and L>4 and rn.random()<.35 and circ.distance(pt)>11.5 and all(np.hypot(pt.x-u[1],pt.y-u[3])>18 for u in CART):
                al=min(6.5,(y1-ys)*.4);k=C.p(L*.12 if rn.random()<.5 else L*.88,0,.35+al*.16);CART.append(('V',k[0],ys+4.2+al/2,k[2],al,float(np.arctan2(C.r[0],C.r[1])),int(rn.integers(8))))
        else:
            mc=osc(c if rn.random()<.6 else hx('c9c2b4'),rn.uniform(.8,.97))
            for lod in(0,1):C.r4(0,L,yb,y1,0,(osc(mc,.78),osc(mc,.78),mc,mc))
            lod=0
            if L>7.5 and y1-yb>9:MEDI.append((a,b,yb,y1,i))
            if L>5 and y1-yb>3.2:
                f0=max(yb,ys)
                for f in range(int((y1-f0)//3)):
                    for k in range(int(L//4)):
                        if rn.random()<.35:xx=4*k+2;yy=f0+f*3+1.1;C.r4(xx-.5,xx+.5,yy,yy+1.2,52+int(rn.random()<.25),(255,)*3,.04)
    te_=base and h<10.5 and 45<p.area<420 and len(co)<=9 and p.area/p.convex_hull.area>.86 and rn.random()<.62 and not any(cuer[j]==(g,'retiro') for j in range(i+1,min(i+4,len(W))) if j in cuer)
    rc=[hx('b9b2a8'),hx('a9a6a0'),hx('a5654c'),hx('c6c1b8'),hx('99958e')][rn.integers(5)]
    for lod in(0,1):
        if te_:
            d_=min(3.2,p.area/p.length*.95)
            try:talud(p.buffer(.35,join_style=2),y1-.05,y1+d_*.55,d_,osc(hx('c0603f'),1.0 if p.area%2<1 else .9),5)
            except Exception:techo(p,y1,rc)
        else:techo(p,y1,rc)
    lod=0;ntej+=te_
    if base and p.distance(circ)>14 and h<11.5 and p.area<520 and tp not in('apto50','balcon'):casa_frente(frentes,tp,rn,c,p.area,i)
    if te_ and lejos and rn.random()<.45:chimenea(p,y1,d_*.55,rn)
    if lejos and not te_ and p.area>60:
        a=np.arctan2(co[1][1]-co[0][1],co[1][0]-co[0][0]);ok=p.buffer(-2)
        if ok.is_empty:continue
        otros=[P[I[j]] for j in tr.query(p) if I[j]!=i and W[I[j]][1]>y1+.2];usados=[]
        for k in range(min(5,int(p.area//90)+1)):
            for _ in range(6):
                x0,z0,x1,z1=ok.bounds;xx,zq=rn.uniform(x0,x1),rn.uniform(z0,z1);pt=Point(xx,zq)
                if ok.contains(pt) and all(s.distance(pt)>2 for s in otros) and all(np.hypot(xx-u[0],zq-u[1])>3.6 for u in usados):break
            else:continue
            usados.append((xx,zq));u=rn.random()
            if u<.35:r=rn.uniform(.55,.9);y=y1+(.9 if rn.random()<.6 else 0);cc=[hx('6f8fae'),hx('d8d4ca'),hx('8fa0a8')][rn.integers(3)];(cubo(xx,zq,a,1.3,1.3,y1,y,2,hx('a39c92')) if y>y1 else None);rev(xx,zq,[(r,y),(r,y+1.5),(.01,y+1.7)],cc,8)
            elif u<.7:cubo(xx,zq,a,rn.uniform(2.2,3.2),rn.uniform(2,2.8),y1,y1+2.3,0,osc(c,.92),41,hx('a9a6a0'))
            else:cubo(xx,zq,a,1,.7,y1,y1+.9,26,(210,210,206))
lod=0;print('tramos partidos',TR[0]);print('emblemáticos',len(HEC),'de',len(H_),set(H_)-HEC,'tejados',ntej)
parque();faro_();teatro();franzini();puente_();golf_();skate();costa();juegos_();sudestada()
lod=0
# frentes de las casas: en el borde de la manzana, sólo donde atrás hay una casa retirada; se abre en los garajes
me=STRtree(ENTRADAS);ncer=0;EXC=PER.buffer(-2)
for M_ in [p for f in capa('cb_v_sig_manzanas_materializadas') for p in polis(f['geometry']) if p.intersects(PER)]:
    r=Polygon(M_.exterior).buffer(-.35);
    for an_ in ([r] if r.geom_type=='Polygon' else list(r.geoms)):
        if an_.is_empty:continue
        l=an_.exterior;n=int(l.length);tra=[];act=None;cw=1 if an_.exterior.is_ccw else -1
        for s in range(n+1):
            a,b=l.interpolate(s),l.interpolate(min(l.length,s+.5));d=np.hypot(b.x-a.x,b.y-a.y) or 1;nx,nz=-(b.y-a.y)/d*cw,(b.x-a.x)/d*cw;ok=s<n and EXC.contains(a) and not len(tr.query(a,predicate='dwithin',distance=1.1)) and not SU['cal'].contains(a) and not SU['pas'].contains(a) and circ.distance(a)>11.3;gi=None
            if ok:
                js=tr.query(LineString([(a.x,a.y),(a.x+nx*9,a.y+nz*9)]),predicate='intersects')
                if len(js):
                    j=min(js,key=lambda j:P[I[j]].distance(a));gi=I[j];ok=W[gi][1]-suelo(a.x,a.y)<11.5 and cuer[gi][0] not in H_ and P[gi].area<700
                else:ok=False
            if ok and act and act[1]==gi:act[2]=s
            else:
                if act and act[2]-act[0]>2.2:tra.append(act)
                act=[s,gi,s] if ok else None
        for s0,gi,s1 in tra:
            g_=LineString([l.interpolate(k).coords[0] for k in np.arange(s0,s1+.1,1.)]).simplify(.12);js=me.query(g_,predicate='dwithin',distance=2)
            if len(js):g_=g_.difference(unary_union([ENTRADAS[j].buffer(1.75) for j in js]))
            rn=np.random.default_rng(zlib.crc32(str(cuer[gi][0]).encode())+5);u=rn.random()
            if u>.88:continue
            cm=color_casa(rn);cm=osc(cm,.95);prof=P[gi].distance(g_)
            for t in (g_.geoms if hasattr(g_,'geoms') else [g_]):
                if t.geom_type!='LineString' or t.length<1.6:continue
                k=max(1,round(t.length/5.5));qs=[t.interpolate(t.length*f/k).coords[0] for f in range(k+1)];por=int(rn.integers(k)) if k>2 else -1
                for f,(c0,c1) in enumerate(zip(qs,qs[1:])):
                    if f==por:c1=(c0[0]+(c1[0]-c0[0])*.72,c0[1]+(c1[1]-c0[1])*.72) # portón de entrada abierto
                    sec='0v%d_%d'%(int(c0[0]//130),int(c0[1]//170));cerco(c0,c1,u/.88,cm,prof>5);ncer+=1
                    if prof>1.6: # cantero de césped
                        L_=np.hypot(c1[0]-c0[0],c1[1]-c0[1]);m_=((c0[0]+c1[0])/2,(c0[1]+c1[1])/2);nx,nz=-(c1[1]-c0[1])/L_*cw,(c1[0]-c0[0])/L_*cw;h_=min(prof-.25,3.6)
                        V=[c0,c1,(c1[0]+nx*h_,c1[1]+nz*h_),(c0[0]+nx*h_,c0[1]+nz*h_)]
                        if not any(Polygon(V).intersects(P[I[j]]) for j in tr.query(Polygon(V))) and not any(ENTRADAS[j].distance(Point(m_))<2 for j in js):
                            for lod in(0,1):q(*[(x,suelo(x,z)+.17,z) for x,z in V],2,(92,132,66))
                            lod=0
                            if rn.random()<.6:
                                x,z=m_[0]+nx*1.1,m_[1]+nz*1.1;y=suelo(x,z);s_=rn.uniform(.5,.95)
                                for a_ in(0,1.57):q((x-np.cos(a_)*s_,y-.1,z-np.sin(a_)*s_),(x+np.cos(a_)*s_,y-.1,z+np.sin(a_)*s_),(x+np.cos(a_)*s_,y+s_*1.5,z+np.sin(a_)*s_),(x-np.cos(a_)*s_,y+s_*1.5,z-np.sin(a_)*s_),56,(215,250,170))
lod=0;print('casas',dict(CUENTA),'cercos',ncer)
# alumbrado de las calles interiores (la rambla ya tiene el suyo)
LUZ=[];tlu=collections.defaultdict(list);_mu=lambda x,z:len(tr.query(Point(x,z),predicate='dwithin',distance=.9))>0
for n_,l in zip(nom,ejes):
    if l.length<20:continue
    for j_,s in enumerate(np.arange(14,l.length-6,30)):
        p0,p1=l.interpolate(s-.5),l.interpolate(s+.5);dx,dz=p1.x-p0.x,p1.y-p0.y
        if not PER.contains(p0):continue
        sg=1 if j_%2 else -1;o=next((k for k in np.arange(2.5,17,.5) if SU['ace'].contains(Point(p0.x-dz*sg*k,p0.y+dx*sg*k))),None)
        if o is None:continue
        o+=.6;x,z=p0.x-dz*sg*o,p0.y+dx*sg*o;pt=Point(x,z);ke=(int(x//15),int(z//15))
        if _mu(x,z) or SU['cal'].contains(pt) or any(ENTRADAS[j].distance(pt)<1.9 for j in me.query(pt,predicate='dwithin',distance=2)) or circ.distance(pt)<11.5 and alto_pista(pt)<suelo(x,z)+11.8 or any(np.hypot(x-a,z-b)<14 for i_ in(-1,0,1) for k_ in(-1,0,1) for a,b in tlu[ke[0]+i_,ke[1]+k_]):continue
        tlu[ke].append((x,z));sec='1v%d_%d'%(int(x//130),int(z//170));columna_luz(x,z,dz*sg,-dx*sg);LUZ.append((x,z))
lod=0;print('columnas de luz',len(LUZ))
# arbolado de vereda con especie y altura censadas
narb=0;MUE=[Polygon(m[2]).buffer(.6) for m in EXTRA_H];muro=lambda x,z,r=.5:len(tr.query(Point(x,z),predicate='dwithin',distance=r))>0;ARB=[]
PALM=[];_po=STRtree(PALO) if PALO else None;RB_=unary_union([l for n_,l in VIAS if 'RAMBLA' in n_])
def pal_(x,z,h,c):
    p=Point(x,z);return bool(_po is not None and len(_po.query(p,predicate='dwithin',distance=3))) or (4.5<h<15 and c<2.7 and RB_.distance(p)<46 and not SU['man'].contains(p))
ESP=['Platano','Tipa','Paraiso','Fresno','Arce','Eucalipto'];PE2=FON.buffer(5)
for x,z,h,co_ in SU['arb']:
    pt=Point(x,z)
    if pal_(x,z,h,co_):PALM.append((x,z,h));continue
    n=ESP[abs(int(x*3+z*17))%5]
    if not PE2.contains(pt):continue
    if h>17 and SU['pas'].contains(pt):n='Eucalipto'
    if any(ENTRADAS[j].distance(pt)<1.7 for j in me.query(pt,predicate='dwithin',distance=2)) or any(np.hypot(x-a,z-b)<1.6 for a,b in tlu[int(x//15),int(z//15)]):continue
    if PIER.distance(pt)<8 or not SU['tierra'].contains(pt) or any(SU[k].contains(pt) for k in('roca','grava','playa','green','arena')) or JUE.contains(pt) or muro(x,z,.6) or SU['cal'].contains(pt) and min(SU['ace'].distance(pt),SU['pas'].distance(pt))>.6 or SU['can'].contains(pt) or SU['pis'].contains(pt) or SU['agua'].distance(pt)<2 or any(m_.contains(pt) for m_ in MUE):continue
    y=suelo(x,z);h=min(max(h,3.2),24.);dc=circ.distance(pt)
    rc_=min(max(h*.24,co_*1.05),h*.46)
    if dc-rc_*1.25<10.9:
        if dc>12.6:co_=(dc-10.9)/1.35;h=min(h,(dc-10.9)/.31)
        else:h=min(h,(alto_pista(pt)-3.4-y)/1.3);co_=min(co_,h*.34)
    if h<3 :continue
    if any(np.hypot(x-a,z-b)<2.6 for a,b in ARB[-160:]):continue
    ARB.append((x,z));narb+=1;sec='1v%d_%d'%(int(x//130),int(z//170));rn=np.random.default_rng(abs(int(x*7+z*131)));r=min(max(h*.24,co_*1.05),h*.46);jac=False
    for lod in(0,1):
        ct_=hx('8a7058') if n!='Platano' else hx('b8b09a')
        if not lod:cubo(x,z,0,.3,.3,y-.1,y+h*.5,0,ct_)
        else:[q((x-a_,y-.1,z-b_),(x+a_,y-.1,z+b_),(x+a_,y+h*.5,z+b_),(x-a_,y+h*.5,z-b_),0,ct_) for a_,b_ in((.16,0),(0,.16))]
        for k in range(6 if not lod else 2):
            a=k*np.pi/(3 if not lod else 2)+rn.random();dx,dz=np.cos(a),np.sin(a);yc=y+h*(.64 if k<3 else .73);s=r*(1 if k<3 else .78);ox,oz=(0,0) if k<3 else (dx*r*.4,dz*r*.4);gr=int(rn.uniform(205,255));cg=(190,150,255) if jac else (int(gr*.93),gr,int(gr*.8))
            q((x+ox-dx*s,yc-s*.95,z+oz-dz*s),(x+ox+dx*s,yc-s*.95,z+oz+dz*s),(x+ox+dx*s,yc+s*.95,z+oz+dz*s),(x+ox-dx*s,yc+s*.95,z+oz-dz*s),56,cg)
        if not lod:
            for yy in(.6,.78):s=r*(.95 if yy<.75 else .65);yc=y+h*yy;q((x-s,yc,z-s),(x+s,yc-.3,z-s),(x+s,yc+.3,z+s),(x-s,yc,z+s),56,(225,240,200))
def palmera(x,z,h):
    y=suelo(x,z);rn=np.random.default_rng(abs(int(x*7+z*131)));cub=5 if lod==0 else 3
    rev(x,z,[(.34,y-.1),(.24,y+h*.4),(.22,y+h)],hx('8c7759'),cub,0);m=15 if lod==0 else 7
    for k in range(m):
        a=k*2.4+rn.random()*.4;L=2.6+.5*(k%3);dx,dz=np.cos(a),np.sin(a);u_=.8-.5*(k%3);v=[(0,0,.1),(L*.4,.75*u_+.35,.3),(L*.8,.25+.6*u_-.4,.3),(L*1.12,-1.05+.5*u_,.03)];cv=[(98,140,66),(84,122,58),(112,150,78)][k%3]
        for (r0,h0,w0),(r1,h1,w1) in zip(v,v[1:]):
            for sg in(1,-1):q((x+dx*r0,y+h+h0,z+dz*r0),(x+dx*r1,y+h+h1,z+dz*r1),(x+dx*r1-dz*w1*sg,y+h+h1-w1*.55,z+dz*r1+dx*w1*sg),(x+dx*r0-dz*w0*sg,y+h+h0-w0*.55,z+dz*r0+dx*w0*sg),47,osc(cv,1 if sg>0 else .82))
npal=0
for x,z,h in PALM:
    pt=Point(x,z);dc=circ.distance(pt);h=min(max(h,5.5),13)
    if dc<13.5:h=min(h,alto_pista(pt)-5.4-suelo(x,z))
    if h<3.2 or PIER.distance(pt)<7 or muro(x,z,1.2) or JUE.contains(pt) or SU['cal'].contains(pt) or SU['agua'].distance(pt)<1 or any(m_.contains(pt) for m_ in MUE):continue
    npal+=1;sec='1v%d_%d'%(int(x//130),int(z//170))
    for lod in(0,1):palmera(x,z,h)
lod=0;print('arboles',narb,'palmeras',npal)
# torres 2127 en el horizonte, fuera del límite
rn=np.random.default_rng(2127)
for x,z,h,r in((-1500,-700,150,14),(-1750,-200,120,12),(-1350,-1500,140,13),(-700,-2150,170,15),(-100,-2250,130,12),(500,-2200,160,15),(1050,-1700,140,14),(1250,-900,170,15),(1200,-100,120,12),(-1900,700,150,14),(-1500,1500,130,13),(1500,900,160,15)):
    y=min(suelo(x,z)-6,-4) if abs(x)<1000 and abs(z)<1950 else -22;k=rn.integers(4);n=rn.integers(5,8);a0=rn.random();u0=.5+k*.125;yy=y;cN=[(60,230,255),(255,80,160),(255,180,60)][k%3]
    for f,al in((1,.55),(.82,.3),(.6,.15)):
        y2=yy+h*al;Q=[(x+r*f*np.cos(a0+2*np.pi*j/n),z+r*f*np.sin(a0+2*np.pi*j/n)) for j in range(n)]
        for j in range(n):
            A,B_=Q[(j+1)%n],Q[j];m=max(1,round((y2-yy)/16))
            for s_ in range(m):ya,yb=yy+(y2-yy)*s_/m,yy+(y2-yy)*(s_+1)/m;fq((A[0],ya,A[1]),(B_[0],ya,B_[1]),(B_[0],yb,B_[1]),(A[0],yb,A[1]),((u0+.004,.846),(u0+.121,.846),(u0+.121,.708),(u0+.004,.708)),(255,)*3)
            fq((A[0],y2,A[1]),(B_[0],y2,B_[1]),(x,y2+.5,z),(x,y2+.5,z),None,(24,34,52));fq((A[0],y2,A[1]),(B_[0],y2,B_[1]),(B_[0],y2+.7,B_[1]),(A[0],y2+.7,A[1]),None,cN)
        yy=y2
    fq((x-.3,yy,z),(x+.3,yy,z),(x+.05,yy+16,z),(x-.05,yy+16,z),None,(255,70,80))
exec(compile(open(AQ+'/futuro_rod.py').read(),'futuro_rod.py','exec'))
exec(compile(open(AQ+'/vida_rod.py').read(),'vida_rod.py','exec'))
out=[];tri=[0,0]
for (k,ld),(p,u,c) in sorted(G.items()):
    if not p or k[0]=='V':continue
    p=np.array(p,float).reshape(-1,3);u=np.clip(np.array(u),0,1);c=np.clip(np.array(c),0,255).astype('u1').reshape(-1,3);n=len(p)//4;ix=(np.arange(n)[:,None]*4+[0,1,2,0,2,3]).reshape(-1,3);V=p[ix];ar=np.linalg.norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),axis=1);ix=ix[ar>1e-4]
    assert np.isfinite(p).all();tri[ld]+=len(ix);out.append((int(k[0]),k[1:],ld,p,np.round(u.reshape(-1,2)*65535).astype('u2'),c,ix))
_t=STRtree([Polygon(w[2]).buffer(.25) for w in CERCOS+PORCHES+EXTRA_H]);_n=len(LIN);LIN=[l for l in LIN if not len(_t.query(LineString([l[:2],l[2:4]]),predicate='intersects'))];print('peatones que pasaban por cercos',_n-len(LIN))
VV=[]
for k_,v_ in enumerate(VIV):
    p,u,c=G.get(('V%d'%k_,0),([],[],[]));VV.append((v_['piv'],v_['tipo'],v_['vel'],v_['rum'],np.array(p,float).reshape(-1,3),np.round(np.clip(np.array(u),0,1).reshape(-1,2)*65535).astype('u2'),np.clip(np.array(c),0,255).astype('u1').reshape(-1,3),v_['neon'],v_.get('ex')))
pickle.dump(dict(viv=VV,vias=VIAS_M,pte=PTE_,out=out,fut=FUT,cart=CART,corn=CORN,holos=HOL,rut=RUT,lin=LIN,nom=NOM,traj=TRA,sal=SAL,muros=[(W[i][0],W[i][1],list(P[i].exterior.coords[:-1])) for i in I if ED[cuer[i][0]]['zona']=='B' or PER.distance(P[i])<3]+EXTRA_H+CERCOS+PORCHES),open(AQ+'/gen.pkl','wb'))
print('segundos',round(time.time()-T0),'fachadas',nf,'tri LOD0/1',tri,'mallas',len(out),'carteles',len(CART),'rutas',len(RUT),'lineas',len(LIN),dict(stats))
