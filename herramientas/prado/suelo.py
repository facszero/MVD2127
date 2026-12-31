# Suelo del Prado: terreno de 4 m, calzada, veredas, parque, senderos, Miguelete y puentes
import pickle,time,gzip;from base import *
from shapely import constrained_delaunay_triangles as cdt,make_valid,contains_xy
from shapely.affinity import translate
from scipy import ndimage as nd
from rasterio import features
from affine import Affine
T0=time.time();T=MDT();X0,Z0,NX,NZ=-1720,-2720,1010,1130
gx,gz=np.meshgrid(X0+4*np.arange(NX),Z0+4*np.arange(NZ));a=np.stack([T(gx+i,gz+j) for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))]);FL=np.nanmedian(np.where(np.isnan(a).all(0),-99,a),0);bad=FL<-90
# esquina norte sin hoja de terreno: se interpola con la cota de cada huella del modelo
from scipy.interpolate import griddata
_A=[(r[1].representative_point().x,r[1].representative_point().y,r[2]) for r in pickle.load(open('alturas.pkl','rb')) if r[1].centroid.y<-1950];_j,_i=np.nonzero(~bad&(gz<-1900)&(gz>-1996));_A=np.array(_A+[(gx[j,i],gz[j,i],FL[j,i]) for j,i in zip(_j[::9],_i[::9])]);_k=bad&(gz<-1950)
_v=griddata(_A[:,:2],_A[:,2],(gx[_k],gz[_k]),'linear');_n=griddata(_A[:,:2],_A[:,2],(gx[_k],gz[_k]),'nearest');_s=np.where(_k,0.,FL);_s[_k]=np.where(np.isnan(_v),_n,_v);FL=np.where(_k,nd.gaussian_filter(np.where(_k|~bad,_s,np.nanmedian(_n)),2.5),FL);bad&=~_k
ii=nd.distance_transform_edt(bad,return_distances=False,return_indices=True);FL=FL[tuple(ii)];FL=nd.gaussian_filter(FL,.6)
U=lambda L:make_valid(unary_union([p.buffer(0) for p in L]));Z=PER.buffer(120);cl=lambda n:[p for f in capa(n) for p in polis(f['geometry']) if p.intersects(Z)]
def suelo(x,z):
    u=np.clip((np.asarray(x)-X0)/4,0,NX-1.001);v=np.clip((np.asarray(z)-Z0)/4,0,NZ-1.001);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j
    return (FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b
polis_=lambda g:[p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon']
# agua: máscara del modelo de Fernando (1 m)
g=np.frombuffer(gzip.decompress(open(ZIP+'explorador/ocupacion.gz','rb').read()),'u1').reshape(3800,3400);m=nd.binary_opening(g==254,iterations=1)
agua=U([shape(s).simplify(1.) for s,v in features.shapes(m.astype('u1'),m,transform=Affine(1,0,-2300+850,0,1,-2300-80)) if v==1 and shape(s).area>60]).buffer(1.5).buffer(-1.5);print('trozos de agua',[round(p.area) for p in polis_(agua)]);agua=make_valid(agua.buffer(17).buffer(-17)).intersection(Z)
veh=[(n,l) for (n,l),t in zip(VIAS,TIPO_V) if t not in('SENDA','PEATONAL','PASAJE PEATONAL','CIRCULACION INTERNA PEATONAL') and l.intersects(Z)];sen_=[(n,l) for (n,l),t in zip(VIAS,TIPO_V) if t in('SENDA','PEATONAL','PASAJE PEATONAL','CIRCULACION INTERNA PEATONAL') and l.intersects(Z)]
AN=lambda n:5.2 if n.startswith(('AV ','CNO ','LUCAS','RBLA')) else 4.2
# puentes: la calle cruza el arroyo recta, sin bajar al cauce
PUE=[]
for n,l in veh+sen_:
    c=l.intersection(agua.buffer(1))
    for s in (c.geoms if hasattr(c,'geoms') else [c]):
        if s.geom_type!='LineString' or s.length<3 or s.length>70:continue
        d0,d1=sorted((l.project(Point(s.coords[0])),l.project(Point(s.coords[-1]))));e0,e1=max(0,d0-9),min(l.length,d1+9);p0,p1=l.interpolate(e0),l.interpolate(e1);y0,y1=float(suelo(p0.x,p0.y)),float(suelo(p1.x,p1.y));w=AN(n)+1.6 if (n,l) in veh else 2.6;PUE.append(dict(l=[(p0.x,p0.y),(p1.x,p1.y)],y=(y0,y1),w=w,n=n))
FN=FL.copy()
for b in PUE:
    q=LineString(b['l']);z_=q.buffer(b['w']+3,cap_style='flat');x0,zz0,x1,z1=z_.bounds;i0,i1=int((x0-X0)//4),int((x1-X0)//4)+2;j0,j1=int((zz0-Z0)//4),int((z1-Z0)//4)+2
    for j in range(j0,j1):
        for i in range(i0,i1):
            pt=Point(X0+4*i,Z0+4*j)
            if z_.contains(pt):t=q.project(pt)/q.length;FN[j,i]=b['y'][0]*(1-t)+b['y'][1]*t
FL=FN
esp=[(f['properties'],p) for f in capa('cb_v_sig_espacios_publicos') for p in polis(f['geometry']) if p.intersects(Z)];pasto=U([p for q,p in esp]).simplify(.3)
AN_N=[p for p in ACE_N if p.intersects(Z)];ace=U(cl('cb_v_sig_aceras')+AN_N).simplify(.22);man=U(cl('cb_v_sig_manzanas_materializadas')+[Polygon(p.exterior).buffer(-.5) for p in AN_N]).simplify(.3);tierra=Z.buffer(1)
azip=U([p for f in json.load(open(ZIP+'modelo/aceras.geojson'))['features'] for p in [__import__('shapely').geometry.shape(f['geometry'])]]) if 0 else None
import pyproj;TR=pyproj.Transformer.from_crs(4326,32721,always_xy=True)
def llp(g):
    for q in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
        r=[np.stack(TR.transform(*np.asarray(h,float)[:,:2].T),1) for h in q];p=Polygon([(e-ESTE,NORTE-n) for e,n in r[0]],[[(e-ESTE,NORTE-n) for e,n in h] for h in r[1:]]).buffer(0)
        for s in (p.geoms if hasattr(p,'geoms') else [p]):
            if s.area>1 and s.intersects(Z):yield s
apar=U([p for f in json.load(open(ZIP+'modelo/aceras.geojson'))['features'] for p in llp(f['geometry'])]).simplify(.2)
sal=[];FM=nd.minimum_filter(FL,9)
def malla(nombre,g,col,dy=0.,paso=16,var=0,plano=None):
    P=[];I=[];C=[];rg=np.random.default_rng(3);partes=[p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.05]
    gr=[]
    for p in partes: # las piezas enormes se parten primero en cuadros de 192 m: recortar la entera en cada celda es lentísimo
        x0,z0,x1,z1=p.bounds
        if max(x1-x0,z1-z0)<400:gr.append(p);continue
        for i in range(int(np.floor(x0/192)),int(np.floor(x1/192))+1):
            for j in range(int(np.floor(z0/192)),int(np.floor(z1/192))+1):
                c=p.intersection(box(i*192,j*192,(i+1)*192,(j+1)*192));gr+=[r for r in (c.geoms if hasattr(c,'geoms') else [c]) if r.geom_type=='Polygon' and r.area>.03]
    for p in gr:
        x0,z0,x1,z1=p.bounds
        for i in range(int(np.floor(x0/paso)),int(np.floor(x1/paso))+1):
            for j in range(int(np.floor(z0/paso)),int(np.floor(z1/paso))+1):
                c=p.intersection(box(i*paso,j*paso,(i+1)*paso,(j+1)*paso))
                for r in (c.geoms if hasattr(c,'geoms') else [c]):
                    if r.geom_type!='Polygon' or r.area<.03:continue
                    k=1+rg.uniform(-var,var)
                    for s in cdt(r).geoms:
                        q=np.array(s.exterior.coords)[:3]
                        if (q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])>0:q=q[::-1]
                        I.append([len(P),len(P)+1,len(P)+2]);P.extend((x,z) for x,z in q);C.extend([tuple(min(255,v*k) for v in col)]*3)
    if not P:return
    P=np.array(P);y=suelo(P[:,0],P[:,1])+dy
    if nombre=='debajo':y=FM[np.clip(np.round((P[:,1]-Z0)/4),0,NZ-1).astype(int),np.clip(np.round((P[:,0]-X0)/4),0,NX-1).astype(int)]+dy
    if nombre=='agua':y=AY(P)
    sal.append((nombre,np.c_[P[:,0],y,P[:,1]],np.array(I),np.array(C).astype('u1')));print(nombre,len(I),round(time.time()-T0))
r_=lambda g,*m:make_valid(g.intersection(Z).difference(U(list(m)))) if m else make_valid(g.intersection(Z))
AY_=nd.gaussian_filter(np.where(contains_xy(agua.buffer(3),gx,gz),nd.percentile_filter(FL,20,7),0),2)/np.maximum(nd.gaussian_filter(contains_xy(agua.buffer(3),gx,gz).astype(float),2),1e-3)
def AY(P):i=np.clip(np.round((P[:,0]-X0)/4),0,NX-1).astype(int);j=np.clip(np.round((P[:,1]-Z0)/4),0,NZ-1).astype(int);return AY_[j,i]+.12
FL=np.where(contains_xy(agua.buffer(-1.5),gx,gz)&(FN==FN),np.minimum(FL,AY_-.7),FL)
for b in PUE: # el rebaje del cauce no toca el tablero
    q=LineString(b['l']);z_=q.buffer(b['w']+3,cap_style='flat');k=contains_xy(z_,gx,gz);FL=np.where(k,FN,FL)
RV=U([l.buffer(AN(n),cap_style='round') for n,l in veh]);RS=U([l.buffer(1.7) for n,l in sen_]);TAB=U([LineString(b['l']).buffer(b['w']-1.2,cap_style='flat') for b in PUE])
par=make_valid(pasto.buffer(0));rv=r_(RV,ace) ;manz=r_(man,ace,par);acez=r_(ace.union(apar.intersection(par.buffer(3)).difference(RV.buffer(-.2))));cal=r_(Z,manz,par,ace).union(r_(RV.intersection(par.buffer(1)),ace));cal=make_valid(cal);acez=make_valid(acez.difference(cal));pas=r_(par,cal,acez);senda=make_valid(RS.intersection(pas));aguaz=agua;pas=make_valid(pas.difference(senda))
malla('debajo',Z,(84,84,90),-.3,24);EJ=U([l.buffer(10) for n,l in veh]);malla('calzada',make_valid(cal.intersection(EJ)),(76,75,75),0,16);ORI=make_valid(cal.difference(EJ).intersection(agua.buffer(38).union(box(-4000,-4000,4000,NORTE_Z))));malla('ribera',ORI,(104,126,68),0,10,.05);malla('explanada',make_valid(cal.difference(EJ).difference(ORI)),(126,122,110),0,16);malla('manzanas',manz,(116,128,94),.08,24,.035)
bo=make_valid(acez.buffer(0).difference(acez.buffer(-.28,join_style=2)));malla('aceras',make_valid(acez.buffer(-.28,join_style=2)),(158,146,124),.12,24,.03);malla('cordones',make_valid(bo.intersection(cal.buffer(.4,quad_segs=1))),(190,184,170),.13,48);malla('manzanas2',make_valid(bo.difference(cal.buffer(.4,quad_segs=1))),(158,146,124),.12,48)
malla('pasto',make_valid(pas),(106,142,66),.08,12,.055);malla('senderos',senda,(196,160,112),.11,14,.04);malla('agua',aguaz,(70,110,112),0,10)
ma=[];nod={};CEB=[]
for n,l in veh:
    if not l.intersects(PER.buffer(30)):continue
    for e,s in((l.coords[0],1),(l.coords[-1],-1)):nod.setdefault((round(e[0]),round(e[1])),[]).append((n,l if s==1 else LineString(l.coords[::-1])))
    for s in np.arange(10,l.length-10,6.5):
        a,b=l.interpolate(s),l.interpolate(s+2.4);dx,dz=b.x-a.x,b.y-a.y;m=np.hypot(dx,dz) or 1;ma.append(LineString([(a.x,a.y),(b.x,b.y)]).buffer(.08,cap_style='flat'))
for c,L in nod.items():
    if len(L)<3:continue
    for n,l in L:
        if l.length<24:continue
        s=next((s for s in np.arange(5,min(22,l.length/2),1.) if acez.distance(l.interpolate(s))<6.5 and acez.intersection(l.interpolate(s).buffer(9)).area>14),None)
        if s is None:continue
        k_=l.interpolate(s+2.5)
        if any(np.hypot(k_.x-u,k_.y-v)<12 for u,v in CEB):continue # una sola cebra por cruce de calzada
        CEB.append((k_.x,k_.y))
        a,b=l.interpolate(s+1),l.interpolate(s+4);dx,dz=(b.x-a.x)/3,(b.y-a.y)/3
        for o in np.arange(-6.3,6.4,1.05):
            z_=LineString([(a.x-dz*o,a.y+dx*o),(b.x-dz*o,b.y+dx*o)]).buffer(.25,cap_style='flat')
            if cal.contains(z_):ma.append(z_)
mk=U([m for m in ma if cal.contains(m)]);malla('marcas',mk,(226,222,208),.035,40)
F=box(X0,Z0,X0+4*NX,Z0+4*NZ);P=[];I=[]
for i in range(0,NX-8,8):
    for j in range(0,NZ-8,8):
        x,z=X0+4*i,Z0+4*j;c=box(x,z,x+32,z+32)
        if Z.contains(c):continue
        k=len(P);P+=[(a,float(suelo(a,b))-(.4 if Z.intersects(c) else .05),b) for a,b in((x,z),(x+32,z),(x+32,z+32),(x,z+32))];I+=[[k+2,k+1,k],[k+3,k+2,k]]
sal.append(('fondo',np.array(P),np.array(I),np.tile(np.array([[96,104,82]],'u1'),(len(P),1))));print('fondo',len(I))
tz=np.array(json.load(open(ZIP+'explorador/entorno.json'))['trees']);arb=[(float(x+DX),float(z+DZ),float(h)) for x,y,z,h in tz if PER.buffer(60).contains(Point(x+DX,z+DZ))]
pickle.dump(dict(FL=FL,g=(X0,Z0,NX,NZ),mallas=sal,arb=arb,cal=make_valid(cal.difference(agua.difference(RV))),ace=acez,pas=make_valid(par),tierra=tierra,agua=agua,pue=PUE,sen=senda),open('suelo.pkl','wb'));print('puentes',[(b['n'],round(LineString(b['l']).length)) for b in PUE],'arboles',len(arb),'rango',FL.min().round(1),FL.max().round(1),'seg',round(time.time()-T0))
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    fg,ax=plt.subplots(figsize=(24,26))
    for n,p,i,c in sal:
        if n in('fondo','debajo'):continue
        ax.add_collection(__import__('matplotlib.collections',fromlist=['x']).PolyCollection(p[i][:,:,[0,2]],facecolors=c[i[:,0]]/255.,edgecolors='none'))
    ax.plot(*PER.exterior.xy,'m-');ax.set_xlim(-1340,1940);ax.set_ylim(1400,-2330);ax.set_aspect('equal');plt.tight_layout();plt.savefig('/tmp/suelop.png',dpi=70)
