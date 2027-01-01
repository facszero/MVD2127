# Suelo de Tres Cruces: grilla de alturas de 4 m y mallas por clase
import pickle,time;from base import *
from shapely import constrained_delaunay_triangles as _cdt,make_valid,contains_xy
from scipy import ndimage as nd
def cdt(p):
    for g in(p,p.simplify(.02).buffer(0),p.buffer(.01).buffer(-.01),p.convex_hull):
        try:return [t for t in _cdt(g).geoms]
        except Exception:pass
    return []
T0=time.time();T=MDT();X0,Z0,NX,NZ=-1160,-1028,616,500
gx,gz=np.meshgrid(X0+4*np.arange(NX),Z0+4*np.arange(NZ));a=np.stack([T(gx+i,gz+j) for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))]);FL=np.nanmedian(np.where(np.isnan(a).all(0),-99,a),0);bad=FL<-90
ii=nd.distance_transform_edt(bad,return_distances=False,return_indices=True);FL=FL[tuple(ii)];sm=nd.gaussian_filter(FL,6);FL=np.where(bad,sm,FL)
# rampas y túneles de 8 de Octubre y de Avenida Italia: por ahora la calle sigue a nivel
TU=[LineString(loc(f['geometry']['coordinates'])) for f in capa('tuneles') if f['properties']['nom_calle']!='S/D'];tu=unary_union(TU)
OC=unary_union([l for n,l in VIAS if '8 DE OCT' in n and l.distance(tu)<4]).intersection(tu.buffer(125));R_=unary_union([tu.buffer(9),OC.buffer(9)]);m=contains_xy(R_,gx,gz)
lim=contains_xy(R_.buffer(9),gx,gz)&~m;from scipy.interpolate import griddata
F2=griddata((gx[lim],gz[lim]),FL[lim],(gx[m],gz[m]),'linear');F2=np.where(np.isnan(F2),griddata((gx[lim],gz[lim]),FL[lim],(gx[m],gz[m]),'nearest'),F2);d_=F2-FL[m];print('túnel: nodos',m.sum(),'relleno máx',d_.max().round(1));FL[m]=np.where(d_>0,F2,FL[m]);s_=nd.gaussian_filter(FL,1.2);FL=np.where(contains_xy(R_.buffer(4),gx,gz),s_,FL)
# Estadio: la cancha es plana y los cuatro pasajes entre tribunas bajan en rampa desde afuera
ES=Point(508,172);yc=float(np.median(T(508+np.arange(-30,31,5),172+np.arange(-30,31,5))));CO=[((8,-66),(24,-142)),((58,30),(146,45)),((-14,78),(-31,142)),((-66,-21),(-143,-42))]
FL=np.where(contains_xy(ES.buffer(82),gx,gz)|contains_xy(ES.buffer(112),gx,gz)&(FL<yc+12),np.minimum(FL,yc),FL);PAS=[]
for (a0,b0),(a1,b1) in CO:
    l=LineString([(508+a0,172+b0),(508+a1,172+b1)]);PAS.append(l);ye=float(np.nanmedian(T(l.coords[1][0]+np.arange(-4,5,2),l.coords[1][1]+np.arange(-4,5,2))));print('pasaje',l.coords[1],round(ye,1),'cancha',round(yc,1))
    M=contains_xy(l.buffer(7.5,cap_style='flat'),gx,gz)
    for i,j in zip(*np.where(M)):s=l.project(Point(gx[i,j],gz[i,j]))/l.length;t=np.clip((s-.12)/.88,0,1);FL[i,j]=yc+(ye-yc)*t*t*(3-2*t)
def suelo(x,z):
    u=np.clip((np.asarray(x)-X0)/4,0,NX-1.001);v=np.clip((np.asarray(z)-Z0)/4,0,NZ-1.001);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j
    return (FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b
U=lambda L:make_valid(unary_union([p.buffer(0) for p in L]));Z=FON.buffer(20);cl=lambda n:[p for f in capa(n) for p in polis(f['geometry']) if p.intersects(Z)]
pasto=U(cl('cb_v_sig_espacios_publicos')).simplify(.2);ace=U(cl('cb_v_sig_aceras')).simplify(.12);man=U(cl('cb_v_sig_manzanas_materializadas')).simplify(.12);cal=U(cl('calzada')).simplify(.1);can=U(cl('canchas'));PI=[(f['properties']['sport'],p) for f in capa('pistas') for p in polis(f['geometry'])];agua=U(cl('agua'));pis=U([p for _,p in PI])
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
pasj=unary_union([l.buffer(3.4,cap_style='flat') for l in PAS]);cal_=r_(cal);cal_=make_valid(cal_.union(pasj));can_=r_(can,cal_);pis_=r_(pis,cal_);agua_=r_(agua);pas=r_(pasto,cal_,can_,pis_,agua_);man_=r_(man,pas,cal_,can_ if 0 else can_);ace_=r_(Z,cal_,pas,man_,can_,pis_,agua_)
fi=ace_.difference(ace_.buffer(-.75).buffer(.95));ace_=make_valid(ace_.difference(fi));cal_=make_valid(unary_union([cal_,fi.intersection(cal_.buffer(1.2)).difference(man_.buffer(.05)).buffer(.02)]));rs_=make_valid(Z.difference(unary_union([cal_,pas,man_,can_,pis_,agua_])));ace_=rs_
EJ=U([l.buffer(13) for n,l in VIAS if l.intersects(Z)]+[pasj]);malla('debajo',Z,(84,84,90),-.35,24);malla('calzada',cal_.intersection(EJ),(76,75,75),0,12);malla('explanada',cal_.difference(EJ),(98,97,94),0,16);malla('manzanas',man_,(120,119,108),.1,16,var=.03)
bo=ace_.buffer(0).difference(ace_.buffer(-.28,join_style=2));malla('aceras',ace_.buffer(-.28,join_style=2),(150,144,138),.12,14,var=.03);ck=cal_.buffer(.4,quad_segs=1);malla('cordones',bo.intersection(ck),(188,184,178),.13,24);malla('manzanas2',bo.difference(ck),(150,144,138),.12,24)
sen=U([LineString(loc(f['geometry']['coordinates'])).buffer(1.5) for f in capa('senderos') if f['properties']['t']!='steps']);malla('pasto',make_valid(pas.difference(sen)),(98,132,70),.1,12,.09);malla('senderos',make_valid(sen.intersection(pas)),(182,112,86),.12,14)
# canchas con franjas de corte; la pista de atletismo es azul y el velódromo, cemento
fj=[];
for p in cl('canchas'):
    c=np.array(orient(p.minimum_rotated_rectangle).exterior.coords) if 0 else np.array(p.minimum_rotated_rectangle.exterior.coords);d=np.hypot(*np.diff(c,axis=0).T);k=int(d[:2].argmax());a,b,e=c[k],c[k+1],c[k+2];n=max(4,int(d[k]//6))
    for i in range(0,n,2):fj.append(Polygon([a+(b-a)*i/n,a+(b-a)*(i+1)/n,a+(b-a)*(i+1)/n+(e-b),a+(b-a)*i/n+(e-b)]))
fj=U(fj).intersection(can_);malla('cancha',make_valid(can_.difference(fj)),(84,146,62),.13,16);malla('cancha2',make_valid(fj),(104,164,74),.13,16)
for s,p in PI:malla('pista_'+s,make_valid(p.intersection(pis_)),(24,104,196) if s=='running' else (196,190,178),.14,14)
malla('agua',agua_,(70,150,170),.35,16)
ma=[]
for p in cl('canchas'): # líneas de cal de las canchas de fútbol
    if p.area<6000:continue
    R=p.minimum_rotated_rectangle.buffer(-3,join_style=2);c=np.array(R.exterior.coords);d=np.hypot(*np.diff(c,axis=0).T);k=int(d[:2].argmax());a,b,e,f=[c[(k+i)%4] for i in range(4)];u=(b-a)/d[k];v=(e-b)/np.hypot(*(e-b));L,A=d[k],np.hypot(*(e-b));o=a;pt=lambda s,t:tuple(o+u*s+v*t)
    G_=[LineString([pt(0,0),pt(L,0),pt(L,A),pt(0,A),pt(0,0)]),LineString([pt(L/2,0),pt(L/2,A)]),Point(pt(L/2,A/2)).buffer(9.15).exterior]
    for s0,sg in((0,1),(L,-1)):
        for w,h in((40.3,16.5),(18.3,5.5)):G_.append(LineString([pt(s0,A/2-w/2),pt(s0+sg*h,A/2-w/2),pt(s0+sg*h,A/2+w/2),pt(s0,A/2+w/2)]))
    ma+=[g.buffer(.09) for g in G_]
malla('cal',U(ma),(232,236,228),.17,24);ma=[];nod={}
for s,p in PI:
    for k in range(1,7):
        if s=='running':
            q=p.exterior.parallel_offset if 0 else Polygon(p.exterior).buffer(-k*1.15)
            if q.geom_type=='Polygon' and not q.is_empty:ma.append(q.exterior.buffer(.05).intersection(p))
if ma:malla('andarivel',U(ma),(236,238,240),.16,24)
ma=[]
for (n,l),t in zip(VIAS,TIPO_V):
    if not l.intersects(PER.buffer(30)):continue
    for e,s in((l.coords[0],1),(l.coords[-1],-1)):nod.setdefault((round(e[0]),round(e[1])),[]).append((n,l if s==1 else LineString(l.coords[::-1]),t['m']))
    car=max(1,round((t['m']*2-1)/3.3));of=[(k-car/2)*3.3 for k in range(1,car)] or ([0] if t['sentido']!='yes' else [])
    for o in of:
        for s in np.arange(10,l.length-10,6.5):
            a,b=l.interpolate(s),l.interpolate(s+2.4);dx,dz=b.x-a.x,b.y-a.y;m=np.hypot(dx,dz) or 1;ma.append(LineString([(a.x-dz/m*o,a.y+dx/m*o),(b.x-dz/m*o,b.y+dx/m*o)]).buffer(.07,cap_style='flat'))
for c,L in nod.items():
    if len(L)<3:continue
    for n,l,h in L:
        if l.length<24:continue
        s=next((s for s in np.arange(4,min(22,l.length/2),1.) if ace_.intersection(l.interpolate(s).buffer(h+2)).area>6),None)
        if s is None:continue
        a,b=l.interpolate(s+1),l.interpolate(s+4);dx,dz=(b.x-a.x)/3,(b.y-a.y)/3
        for o in np.arange(-h+.5,h-.3,1.05):
            z_=LineString([(a.x-dz*o,a.y+dx*o),(b.x-dz*o,b.y+dx*o)]).buffer(.25,cap_style='flat')
            if cal_.contains(z_):ma.append(z_)
cp=cal_.buffer(-.05);from shapely import prepare;prepare(cp);malla('marcas',U([m for m in ma if cp.contains(m)]),(226,222,208),.035,40)
F=box(X0,Z0,X0+4*NX,Z0+4*NZ);P=[];I=[]
for i in range(0,NX-8,8):
    for j in range(0,NZ-8,8):
        x,z=X0+4*i,Z0+4*j;c=box(x,z,x+32,z+32)
        if Z.contains(c):continue
        k=len(P);P+=[(a,suelo(a,b)-(.45 if Z.intersects(c) else .05),b) for a,b in((x,z),(x+32,z),(x+32,z+32),(x,z+32))];I+=[[k+2,k+1,k],[k+3,k+2,k]]
sal.append(('fondo',np.array(P),np.array(I),np.tile(np.array([[92,92,98]],'u1'),(len(P),1))))
arb=[(*[float(v) for v in loc([f['geometry']['coordinates']])[0]],f['properties']['altura'],f['properties']['copa']) for f in capa('ssmm_v_sig_arboles')]
pickle.dump(dict(FL=FL,g=(X0,Z0,NX,NZ),mallas=sal,pal=[],arb=arb,cal=cal_,ace=ace_,pas=pas,can=can_,tierra=Z,pasajes=PAS,yc=yc,agua=agua_,pis=pis_,man=man_),open('suelo.pkl','wb'));print('seg',round(time.time()-T0),'tri',sum(len(i) for _,_,i,_ in sal),'arb',len(arb))
