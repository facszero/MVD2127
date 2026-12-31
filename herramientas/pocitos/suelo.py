# Suelo de Pocitos: grilla de alturas de 4 m y mallas por clase (calzada, veredas, playa, rocas, plazas, marcas)
import pickle,time;from base import *;from lugares import W as OW,N as ON,NT
from shapely import constrained_delaunay_triangles as cdt,make_valid
from scipy import ndimage as nd
T0=time.time();T=MDT();X0,Z0,NX,NZ=-960,-2120,780,660
gx,gz=np.meshgrid(X0+4*np.arange(NX),Z0+4*np.arange(NZ));a=np.stack([T(gx+i,gz+j) for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))]);FL=np.nanmedian(np.where(np.isnan(a).all(0),-99,a),0)
U=lambda L:make_valid(unary_union([p.buffer(0) for p in L]));Z=PER.buffer(120);cl=lambda n:[p for f in capa(n) for p in polis(f['geometry']) if p.intersects(Z)]
esp=[(f['properties'],p) for f in capa('cb_v_sig_espacios_publicos') for p in polis(f['geometry']) if p.intersects(Z)]
playa=U([p for q,p in esp if q['nombre_espacio']=='POCITOS' or q['tipo_espacio_dto']=='PLAYA']);pasto=U([p for q,p in esp if q['tipo_espacio_dto']!='PLAYA']).simplify(.25);rocas=U(cl('cb_RocasRambla')).simplify(.5);ram=U(cl('cb_AceraRambla')).simplify(.2);ace=U(cl('cb_v_sig_aceras')).simplify(.22);man=U(cl('cb_v_sig_manzanas_materializadas')).simplify(.3);cal=U([l.buffer(8) for n,l in VIAS if l.intersects(Z)])
tierra=U([playa,pasto,rocas,ram,ace,man,cal]).buffer(9).buffer(-9);tierra=U([Polygon(p.exterior) for p in (tierra.geoms if hasattr(tierra,'geoms') else [tierra]) if p.area>400])
tierra=tierra.difference(U([p for p in (lambda d:d.geoms if hasattr(d,'geoms') else [d])(tierra.difference(tierra.buffer(-3).buffer(3.6))) if p.geom_type=='Polygon' and p.area>25 and p.centroid.x>1850 and p.centroid.y<-925]).buffer(.3)) # los muelles angostos van aparte, sobre pilotes
# fuera de los datos: se copia el valor más cercano; el agua baja para que asome solo el río del juego
bad=FL<-90;ii=nd.distance_transform_edt(bad,return_distances=False,return_indices=True);FL=FL[tuple(ii)]
from shapely import contains_xy
agua=(FL<-COTA+.12)&~contains_xy(tierra.buffer(-3),gx,gz);agua|=(gx>1690)&(gz<-820)&(FL<-COTA+1.6)&~contains_xy(tierra.buffer(1.5),gx,gz);FL=np.where(agua,-23.,FL)
def suelo(x,z):
    u=np.clip((np.asarray(x)-X0)/4,0,NX-1.001);v=np.clip((np.asarray(z)-Z0)/4,0,NZ-1.001);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j
    return (FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b
sal=[]
FM=nd.minimum_filter(FL,9)
def malla(nombre,g,col,dy=0.,paso=16,var=0):
    P=[];I=[];C=[];rg=np.random.default_rng(3);partes=[p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.05]
    for p in partes:
        x0,z0,x1,z1=p.bounds;ent=p.area
        for i in range(int(np.floor(x0/paso)),int(np.floor(x1/paso))+1):
            for j in range(int(np.floor(z0/paso)),int(np.floor(z1/paso))+1):
                c=p.intersection(box(i*paso,j*paso,(i+1)*paso,(j+1)*paso))
                for r in (c.geoms if hasattr(c,'geoms') else [c]):
                    if r.geom_type!='Polygon' or r.area<.03:continue
                    k=1+rg.uniform(-var,var)
                    for s in cdt(r).geoms:
                        q=np.array(s.exterior.coords)[:3];
                        if (q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])>0:q=q[::-1]
                        I.append([len(P),len(P)+1,len(P)+2]);P.extend((x,z) for x,z in q);C.extend([tuple(min(255,v*k) for v in col)]*3)
    if not P:return
    P=np.array(P);y=suelo(P[:,0],P[:,1])+dy
    if nombre=='debajo':y=FM[np.clip(np.round((P[:,1]-Z0)/4),0,NZ-1).astype(int),np.clip(np.round((P[:,0]-X0)/4),0,NX-1).astype(int)]+dy # va por debajo de todo aunque el terreno se curve
    sal.append((nombre,np.c_[P[:,0],y,P[:,1]],np.array(I),np.array(C).astype('u1')));print(nombre,len(I),round(time.time()-T0))
ZT=tierra.intersection(Z);r_=lambda g,*m:make_valid(g.intersection(ZT).difference(U(list(m)))) if m else make_valid(g.intersection(ZT))
rocas_=r_(rocas);playa_=r_(playa,rocas,ram);pas=r_(pasto,rocas,playa,ram);ace_=r_(ace,pasto,playa,ram);man_=r_(man,ace,pasto,ram);ram_=r_(ram);cal_=r_(ZT,rocas,playa,pasto,ram,ace,man)
malla('debajo',ZT,(84,84,90),-.3,24);EJ=U([l.buffer(11) for n,l in VIAS if l.intersects(Z)]);malla('calzada',cal_.intersection(EJ),(76,75,75),0,16);malla('explanada',cal_.difference(EJ),(128,124,114),0,16);malla('manzanas',man_,(120,119,108),.1,24,var=.03)
bo=ace_.buffer(0).difference(ace_.buffer(-.28,join_style=2));malla('aceras',ace_.buffer(-.28,join_style=2),(150,144,138),.12,24,var=.03);malla('cordones',bo.intersection(cal_.buffer(.4,quad_segs=1)),(188,184,178),.13,48)
malla('manzanas2',bo.difference(cal_.buffer(.4,quad_segs=1)),(150,144,138),.12,48)
malla('playa',playa_,(226,204,160),0,16,.03);malla('rocas',rocas_,(112,100,90),.1,8,.16)
sen=U([LineString([ON[a] for a in nd_ if a in ON]).buffer(1.7) for nd_,t in OW.values() if t.get('highway') in('footway','path','pedestrian','steps') and len([a for a in nd_ if a in ON])>1 and LineString([ON[a] for a in nd_ if a in ON]).intersects(pas)])
malla('pasto',make_valid(pas.difference(sen)),(98,132,70),.1,14,.09);malla('senderos',make_valid(sen.intersection(pas)),(182,112,86),.12)
# vereda de la rambla: franjas de baldosa clara y rosada, como el piso real
A=[];Bn=[]
for p in (ram_.geoms if hasattr(ram_,'geoms') else [ram_]):
    if p.geom_type!='Polygon':continue
    x0,z0,x1,z1=p.bounds
    for l in [l for n,l in VIAS if 'RBLA' in n and l.distance(p)<30]:
        for k,s in enumerate(np.arange(0,l.length,3.)):
            a,b=l.interpolate(s),l.interpolate(min(l.length,s+3.02));dx,dz=b.x-a.x,b.y-a.y;m=np.hypot(dx,dz)
            if m<.5:continue
            nx,nz=-dz/m*60,dx/m*60;q=Polygon([(a.x-nx,a.y-nz),(b.x-nx,b.y-nz),(b.x+nx,b.y+nz),(a.x+nx,a.y+nz)]).buffer(0)
            if k%2:A.append(q)
ya=ram_;fr=[]
for q in A:
    if q.intersects(ya):
        c=ya.intersection(q)
        if c.area>1:fr.append(c.buffer(-.02))
fr=U(fr) if fr else Polygon();print('franjas',len(A));malla('rambla',make_valid(ram_.difference(fr)),(206,190,180),.12);malla('rambla2',fr,(176,112,104),.12)
# marcas: eje cortado y cebras en las esquinas
ma=[];nod={}
for n,l in VIAS:
    if not l.intersects(PER.buffer(30)):continue
    for e,s in((l.coords[0],1),(l.coords[-1],-1)):nod.setdefault((round(e[0]),round(e[1])),[]).append((n,l if s==1 else LineString(l.coords[::-1])))
    of=[-1.75,1.75] if 'RBLA' in n else [0]
    for o in of:
        for s in np.arange(12,l.length-12,6.5):
            a,b=l.interpolate(s),l.interpolate(s+2.4);dx,dz=b.x-a.x,b.y-a.y;m=np.hypot(dx,dz) or 1;ma.append(LineString([(a.x-dz/m*o,a.y+dx/m*o),(b.x-dz/m*o,b.y+dx/m*o)]).buffer(.08,cap_style='flat'))
for c,L in nod.items():
    if len(L)<3:continue
    for n,l in L:
        if l.length<24:continue
        s=next((s for s in np.arange(5,min(22,l.length/2),1.) if ace_.distance(l.interpolate(s))<6.5 and ace_.intersection(LineString([l.interpolate(s),l.interpolate(s)]).buffer(9)).area>14),None)
        if s is None:continue
        a,b=l.interpolate(s+1),l.interpolate(s+4);dx,dz=(b.x-a.x)/3,(b.y-a.y)/3
        for o in np.arange(-6.3,6.4,1.05):
            z_=LineString([(a.x-dz*o,a.y+dx*o),(b.x-dz*o,b.y+dx*o)]).buffer(.25,cap_style='flat')
            if cal_.contains(z_):ma.append(z_)
mk=U([m for m in ma if cal_.contains(m)]);malla('marcas',mk,(226,222,208),.035,40)
# fondo: tierra lejana, gruesa
F=box(X0,Z0,X0+4*NX,Z0+4*NZ).difference(Z.buffer(-.5));P=[];I=[]
hh=suelo(gx,gz)
for i in range(0,NX-8,8):
    for j in range(0,NZ-8,8):
        x,z=X0+4*i,Z0+4*j;c=box(x,z,x+32,z+32);y=[suelo(a,b) for a,b in((x,z),(x+32,z),(x+32,z+32),(x,z+32))]
        if max(y)<-22.9:continue
        if Z.contains(c):continue
        k=len(P);P+=[(a,h-(.35 if Z.intersects(c) else .05),b) for (a,b),h in zip(((x,z),(x+32,z),(x+32,z+32),(x,z+32)),y)];I+=[[k+2,k+1,k],[k+3,k+2,k]]
sal.append(('fondo',np.array(P),np.array(I),np.tile(np.array([[92,92,98]],'u1'),(len(P),1))));print('fondo',len(I))
# palmeras: máximos del modelo de superficie en la rambla y la plaza, lejos de los edificios
S=MDS();q=1.;xa,za=np.meshgrid(np.arange(150,1985,q),np.arange(-1810,262,q));h=S(xa,za)-T(xa,za);h=np.nan_to_num(h);h=nd.gaussian_filter(h,1.1);mx=(h==nd.maximum_filter(h,9))&(h>2.6)&(h<16);TS=STRtree([p for _,p in SIL]);zona=U([ram_.buffer(3),pas]).intersection(PER);pal=[]
for i,j in zip(*np.where(mx)):
    p=Point(xa[i,j],za[i,j])
    if zona.contains(p) and not (p.x>1690 and -1000<p.y<-815) and not len(TS.query(p,predicate='dwithin',distance=3)):pal.append((p.x,p.y,float(min(11,max(5,h[i,j]*1.35)))))
arb=[]
for f in capa('ssmm_v_sig_arboles'):
    x,z=loc(f['geometry']['coordinates'])
    if PER.contains(Point(x,z)):arb.append((float(x),float(z),float(f['properties']['altura'] or 5),f['properties']['nom_comun'] or ''))
print('palmeras',len(pal),'arboles',len(arb))
pickle.dump(dict(FL=FL,g=(X0,Z0,NX,NZ),mallas=sal,pal=pal,arb=arb,playa=playa_,cal=cal_,ace=ace_,ram=ram_,pas=pas,tierra=tierra,rocas=rocas_),open('suelo.pkl','wb'));print('seg',round(time.time()-T0))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fg,ax=plt.subplots(figsize=(17,20))
for n,p,i,c in sal:
    if n=='fondo':continue
    ax.add_collection(__import__('matplotlib.collections',fromlist=['x']).PolyCollection(p[i][:,:,[0,2]],facecolors=c[i[:,0]]/255.,edgecolors='none'))
ax.plot([a for a,_,_ in pal],[b for _,b,_ in pal],'k.',ms=4);ax.plot([a[0] for a in arb],[a[1] for a in arb],'g.',ms=2);ax.plot(*PER.exterior.xy,'m-');ax.set_xlim(1000,2020);ax.set_ylim(-600,-1830);ax.set_aspect('equal');plt.tight_layout();plt.savefig('/tmp/suelo.png',dpi=70)
