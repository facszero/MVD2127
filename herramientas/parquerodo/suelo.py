# Suelo de Parque Rodó: grilla de alturas de 4 m, mar, lagos y mallas por clase
import pickle,time;from base import *
from shapely import constrained_delaunay_triangles as _cdt,make_valid,contains_xy
from scipy import ndimage as nd
def cdt(p):
    for g in(p,p.simplify(.02).buffer(0),p.buffer(.01).buffer(-.01),p.convex_hull):
        try:return [t for t in _cdt(g).geoms]
        except Exception:pass
    return []
T0=time.time();T=MDT();X0,Z0,NX,NZ=-1060,-2040,550,1000
gx,gz=np.meshgrid(X0+4*np.arange(NX),Z0+4*np.arange(NZ));a=np.stack([T(gx+i,gz+j) for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))]);FL=np.nanmedian(np.where(np.isnan(a).all(0),-99,a),0);bad=FL<-90
ii=nd.distance_transform_edt(bad,return_distances=False,return_indices=True);FL=FL[tuple(ii)];sm=nd.gaussian_filter(FL,6);FL=np.where(bad,sm,FL)
FL0=FL.copy()
# el río: fuera de la costa y a ras del agua el terreno baja para que asome sólo el agua del juego
ti=contains_xy(TIE.buffer(1.),gx,gz);ti2=contains_xy(TIE.buffer(-3),gx,gz);FL=np.where(~ti|(~ti2&(FL<-COTA+.25)),-23.,np.maximum(FL,-COTA+.35))
AG=[]
for f in capa('agua'):
    for p in polis(f['geometry']):
        if p.area<14:continue
        m=contains_xy(p,gx,gz);v=FL0[m] if m.sum()>3 else np.array([float(T(*p.representative_point().coords[0]))]);n_=float(np.nanpercentile(v,30));AG.append((p,n_))
        if p.area>300:
            d=contains_xy(p.buffer(-.5),gx,gz);FL=np.where(d,n_-1.1,FL);e=contains_xy(p.buffer(5),gx,gz)&~d;FL=np.where(e,np.maximum(FL,n_+.12),FL);print('agua',round(p.area),[round(k) for k in p.centroid.coords[0]],'nivel',round(n_+COTA,1))
def suelo(x,z):
    u=np.clip((np.asarray(x)-X0)/4,0,NX-1.001);v=np.clip((np.asarray(z)-Z0)/4,0,NZ-1.001);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j
    return (FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b
U=lambda L:make_valid(unary_union([p.buffer(0) for p in L]));Z=make_valid(FON.buffer(20).intersection(TIE.buffer(.6)));cl=lambda n:[p for f in capa(n) for p in polis(f['geometry']) if p.intersects(Z)]
kl=lambda n,t=.15:U(cl(n)).simplify(t) if cl(n) else Polygon();pasto=kl('cb_v_sig_espacios_publicos',.2);ace=kl('cb_v_sig_aceras',.2);man=kl('cb_v_sig_manzanas_materializadas',.2);cal=kl('calzada',.2);can=kl('canchas');ten=kl('tenis');are=kl('arena');gre=kl('greens');playa=kl('playa',.3);roca=kl('roca',.5);grava=kl('grava',.5);paseo=kl('paseo',.12);agua=U([p for p,_ in AG])
sal=[];FM=nd.minimum_filter(FL,7)
def malla(nombre,g,col,dy=0.,paso=16,var=0):
    P=[];I=[];C=[];rg=np.random.default_rng(3);partes=[p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.05]
    for p in partes:
        x0,z0,x1,z1=p.bounds
        for i in range(int(np.floor(x0/paso)),int(np.floor(x1/paso))+1):
            for j in range(int(np.floor(z0/paso)),int(np.floor(z1/paso))+1):
                c=p.intersection(box(i*paso,j*paso,(i+1)*paso,(j+1)*paso))
                for r in (c.geoms if hasattr(c,'geoms') else [c]):
                    if r.geom_type!='Polygon' or r.area<.03:continue
                    k=1+rg.uniform(-var,var)
                    for s in cdt(r):
                        q=np.array(s.exterior.coords)[:3]
                        if (q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])>0:q=q[::-1]
                        I.append([len(P),len(P)+1,len(P)+2]);P.extend((x,z) for x,z in q);C.extend([tuple(min(255,v*k) for v in col)]*3)
    if not P:return
    P=np.array(P);y=suelo(P[:,0],P[:,1])+dy
    if nombre=='debajo':y=FM[np.clip(np.round((P[:,1]-Z0)/4),0,NZ-1).astype(int),np.clip(np.round((P[:,0]-X0)/4),0,NX-1).astype(int)]+dy
    sal.append((nombre,np.c_[P[:,0],y,P[:,1]],np.array(I),np.array(C).astype('u1')));print(nombre,len(I),round(time.time()-T0))
r_=lambda g,*m:make_valid(g.intersection(Z).difference(U(list(m)))) if m else make_valid(g.intersection(Z))
def R_(x):return make_valid(x)
cal_=r_(cal);agua_=r_(agua);playa_=r_(playa,cal_);roca_=r_(roca,cal_,playa_,agua_);grava_=r_(grava,cal_,playa_,roca_,agua_);can_=r_(can,cal_,agua_);ten_=r_(ten,cal_,can_,agua_);are_=r_(are,cal_,agua_);gre_=r_(gre,cal_,are_,agua_);otros=[playa_,roca_,grava_,can_,ten_,are_,gre_,agua_]
pas=r_(pasto,cal_,*otros);paseo_=r_(paseo,cal_,pas,*otros);man_=r_(man,pas,cal_,paseo_,*otros);ace_=r_(Z,cal_,pas,man_,paseo_,*otros)
fi=ace_.difference(ace_.buffer(-.75).buffer(.95));ace_=make_valid(ace_.difference(fi));cal_=make_valid(unary_union([cal_,fi.intersection(cal_.buffer(1.2)).difference(man_.buffer(.05)).buffer(.02)]));rs_=make_valid(Z.difference(unary_union([cal_,pas,man_,paseo_,*otros])));ace_=rs_
EJ=U([l.buffer(13) for n,l in VIAS if l.intersects(Z)]);malla('debajo',Z,(84,84,90),-.35,24);malla('calzada',cal_.intersection(EJ),(76,75,75),0,16);malla('explanada',cal_.difference(EJ),(98,97,94),0,16);malla('manzanas',man_,(120,119,108),.1,16,var=.03)
bo=ace_.buffer(0).difference(ace_.buffer(-.28,join_style=2));malla('aceras',ace_.buffer(-.28,join_style=2),(150,144,138),.12,18,var=.03);ck=cal_.buffer(.4,quad_segs=1);malla('cordones',bo.intersection(ck),(188,184,178),.13,24);malla('manzanas2',bo.difference(ck),(150,144,138),.12,24)
sen=U([LineString(loc(f['geometry']['coordinates'])).buffer(1.5) for f in capa('senderos') if f['properties']['t']!='steps']);malla('pasto',make_valid(pas.difference(sen)),(98,132,70),.1,12,0);malla('senderos',make_valid(sen.intersection(pas)),(186,150,120),.12,14);malla('paseo',paseo_,(190,172,150),.12,14,.03);malla('playa',playa_,(226,204,160),0,14,.03);malla('roca',roca_,(118,104,92),.12,6,.2);malla('grava',grava_,(150,134,116),.1,9,.05);malla('arena',are_,(236,218,172),.02,10,.03);malla('green',gre_,(126,172,86),.13,10,.02);malla('tenis',ten_,(176,92,64),.14,16)
# canchas con franjas de corte; la pista de atletismo es azul y el velódromo, cemento
fj=[];
for p in cl('canchas'):
    c=np.array(orient(p.minimum_rotated_rectangle).exterior.coords) if 0 else np.array(p.minimum_rotated_rectangle.exterior.coords);d=np.hypot(*np.diff(c,axis=0).T);k=int(d[:2].argmax());a,b,e=c[k],c[k+1],c[k+2];n=max(4,int(d[k]//6))
    for i in range(0,n,2):fj.append(Polygon([a+(b-a)*i/n,a+(b-a)*(i+1)/n,a+(b-a)*(i+1)/n+(e-b),a+(b-a)*i/n+(e-b)]))
fj=U(fj).intersection(can_);malla('cancha',make_valid(can_.difference(fj)),(84,146,62),.13,16);malla('cancha2',make_valid(fj),(104,164,74),.13,16)
for k,(p,n_) in enumerate(AG): # cada espejo de agua a su nivel
    g=make_valid(p.intersection(Z))
    if g.is_empty:continue
    m0=len(sal);malla('agua%d'%k,g,(66,140,150) if p.area>300 else (96,190,214),0,16)
    if len(sal)>m0:n,P,I,C=sal[-1];P[:,1]=n_+(.12 if p.area>300 else .32);sal[-1]=('agua',P,I,C)
ma=[]
for p in cl('canchas'): # líneas de cal de las canchas de fútbol
    if p.area<5500:continue
    R=p.minimum_rotated_rectangle.buffer(-3,join_style=2);c=np.array(R.exterior.coords);d=np.hypot(*np.diff(c,axis=0).T);k=int(d[:2].argmax());a,b,e,f=[c[(k+i)%4] for i in range(4)];u=(b-a)/d[k];v=(e-b)/np.hypot(*(e-b));L,A=d[k],np.hypot(*(e-b));o=a;pt=lambda s,t:tuple(o+u*s+v*t)
    G_=[LineString([pt(0,0),pt(L,0),pt(L,A),pt(0,A),pt(0,0)]),LineString([pt(L/2,0),pt(L/2,A)]),Point(pt(L/2,A/2)).buffer(9.15).exterior]
    for s0,sg in((0,1),(L,-1)):
        for w,h in((40.3,16.5),(18.3,5.5)):G_.append(LineString([pt(s0,A/2-w/2),pt(s0+sg*h,A/2-w/2),pt(s0+sg*h,A/2+w/2),pt(s0,A/2+w/2)]))
    ma+=[g.buffer(.09) for g in G_]
malla('cal',U(ma),(232,236,228),.17,24);ma=[];nod={}
ma=[]
ma=[]
for (n,l),t in zip(VIAS,TIPO_V):
    if not l.intersects(PER.buffer(30)):continue
    for e,s in((l.coords[0],1),(l.coords[-1],-1)):nod.setdefault((round(e[0]),round(e[1])),[]).append((n,l if s==1 else LineString(l.coords[::-1]),t['m']))
    car=max(1,round((t['m']*2-1)/3.3));of=[(k-car/2)*3.3 for k in range(1,car)] or ([0] if t['sentido']!='yes' else [])
    for o in of:
        for s in np.arange(10,l.length-10,6.5):
            a,b=l.interpolate(s),l.interpolate(s+2.4);dx,dz=b.x-a.x,b.y-a.y;m=np.hypot(dx,dz) or 1;ma.append(LineString([(a.x-dz/m*o,a.y+dx/m*o),(b.x-dz/m*o,b.y+dx/m*o)]).buffer(.07,cap_style='flat'))
CEB=[]
for c,L in nod.items():
    if len(L)<3:continue
    for n,l,h in L:
        if l.length<24:continue
        s=next((s for s in np.arange(4,min(22,l.length/2),1.) if ace_.intersection(l.interpolate(s).buffer(h+2)).area>6),None)
        if s is None:continue
        a,b=l.interpolate(s+1),l.interpolate(s+4);dx,dz=(b.x-a.x)/3,(b.y-a.y)/3
        hu=LineString([(a.x-dz*-h,a.y+dx*-h),(a.x-dz*h,a.y+dx*h)]).buffer(2.6)
        if any(abs(X_-a.x)+abs(Z_-a.y)<34 and k.intersects(hu) for X_,Z_,k in CEB):continue # en los cruces de varias calles no se pisan
        CEB.append((a.x,a.y,hu))
        for o in np.arange(-h+.5,h-.3,1.05):
            z_=LineString([(a.x-dz*o,a.y+dx*o),(b.x-dz*o,b.y+dx*o)]).buffer(.25,cap_style='flat')
            if cal_.contains(z_):ma.append(z_)
cp=cal_.buffer(-.05);from shapely import prepare;prepare(cp);malla('marcas',U([m for m in ma if cp.contains(m)]),(226,222,208),.035,40)
F=box(X0,Z0,X0+4*NX,Z0+4*NZ);P=[];I=[]
for i in range(0,NX-8,8):
    for j in range(0,NZ-8,8):
        x,z=X0+4*i,Z0+4*j;c=box(x,z,x+32,z+32)
        if Z.contains(c) or not TIE.buffer(-20).contains(c) or max(float(suelo(a,b)) for a,b in((x,z),(x+32,z),(x+32,z+32),(x,z+32)))<-22.5:continue
        k=len(P);P+=[(a,suelo(a,b)-(.45 if Z.intersects(c) else .05),b) for a,b in((x,z),(x+32,z),(x+32,z+32),(x,z+32))];I+=[[k+2,k+1,k],[k+3,k+2,k]]
sal.append(('fondo',np.array(P),np.array(I),np.tile(np.array([[92,92,98]],'u1'),(len(P),1))))
arb=[(*[float(v) for v in loc([f['geometry']['coordinates']])[0]],f['properties']['altura'],f['properties']['copa']) for f in capa('ssmm_v_sig_arboles')]
# Parque Sudestada: la cubierta y el muelle son piso para manejar; sus mallas las dibuja sudestada.py
for j in range(NZ):
    for i in range(NX):
        if gx[j,i]>-340 or gx[j,i]<-800 or gz[j,i]<-835 or gz[j,i]>-420:continue
        p=Point(gx[j,i],gz[j,i])
        if SUDP.distance(p)<5:FL[j,i]=SUH
        elif PIER.distance(p)<5:FL[j,i]=pier_h(p.x,p.y)
# palmeras de la rambla: copas altas y chicas sobre la vereda
pickle.dump(dict(FL=FL,g=(X0,Z0,NX,NZ),mallas=sal,pal=[],arb=arb,cal=cal_,ace=make_valid(ace_.union(paseo_)),pas=pas,can=can_,tierra=Z,agua=agua_,AG=AG,pis=ten_,man=man_,playa=playa_,roca=roca_,grava=grava_,green=gre_,arena=are_,paseo=paseo_),open('suelo.pkl','wb'));print('seg',round(time.time()-T0),'tri',sum(len(i) for _,_,i,_ in sal),'arb',len(arb))
