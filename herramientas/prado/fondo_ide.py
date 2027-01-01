# Ciudad de fondo donde las capas de la Intendencia se cortan (borde norte): plantas sacadas de alturas e infrarrojo de la IDE sobre el parcelario de Catastro
import pyogrio;from retiros import *
from shapely import from_wkb
from shapely.ops import transform
import pyproj,warnings;warnings.filterwarnings('ignore');_TR=pyproj.Transformer.from_crs(4326,32721,always_xy=True)
from shapely import affinity as Af
ANILLO=430;PARC=os.environ.get('PARCELARIO','/home/claude/datos/tcr/parc/x/PaisUrbano.shp')
ZO=PER.buffer(ANILLO).difference(PER);ya=[(g,p) for g,p in SIL if p.intersects(ZO.buffer(5))];tya=STRtree([p for _,p in ya])
n=40.;celdas=[box(x,z,x+n,z+n) for x in np.arange(PER.bounds[0]-ANILLO,PER.bounds[2]+ANILLO,n) for z in np.arange(PER.bounds[1]-ANILLO,-900,n)];FALTA=unary_union([c for c in celdas if c.intersects(ZO) and not len(tya.query(c.buffer(45),predicate='intersects'))]).intersection(ZO).buffer(20).intersection(ZO)
print('zona sin fondo, ha',round(FALTA.area/1e4))
I_=pyproj.Transformer.from_crs(32721,4326,always_xy=True);b=FALTA.bounds;lo=I_.transform(b[0]+ESTE,NORTE-b[3]);hi=I_.transform(b[2]+ESTE,NORTE-b[1]);_,_,g,_=pyogrio.raw.read(PARC,bbox=(*lo,*hi),columns=[])
PA=[]
for k in from_wkb(g):
    k=transform(lambda x,y:(lambda e,n:(np.asarray(e)-ESTE,NORTE-np.asarray(n)))(*_TR.transform(x,y)),k).buffer(0)
    PA+=[r for r in (k.geoms if hasattr(k,'geoms') else [k]) if r.geom_type=='Polygon' and r.area>12 and FALTA.contains(r.representative_point())]
print('parcelas',len(PA));S,C=Hoja('MDS'),Hoja('RGB');_n,_r=Hoja('MDT'),MDT()
def T_(X,Z):a=_n(X,Z);a[(a<-50)|(a>500)]=np.nan;return np.where(np.isnan(a),_r(X,Z)+COTA,a)
R=[];arb=[]
for j,p in enumerate(PA):
    X,Z,af=grilla(p,2);ins=features.rasterize([(p.buffer(.2),1)],X.shape,transform=af).astype(bool);h=S(X,Z);t=T_(X,Z)
    if np.isnan(h[ins]).mean()>.4 or np.isnan(t).all():continue
    h=np.nan_to_num(h-np.where(np.isnan(t),np.nanmedian(t),t));veg=verde(C,X,Z,h)&(h>1.4);ed=nd.binary_opening((h>2.2)&~veg&ins,iterations=1);ed=nd.binary_closing(ed,iterations=2)&ins;su=float(np.nanmedian(t[ins]))-COTA
    if ed.sum()*q*q>12:
        c=np.array(p.minimum_rotated_rectangle.exterior.coords);d=np.hypot(*np.diff(c,axis=0).T);k=int(d.argmax());an=np.arctan2(*(c[k+1]-c[k])[::-1])
        L=[p.simplify(.2)] if p.area<1200 and ed.sum()>.9*ins.sum() else list(poli(ed,af,p,.9,.6))
        for s in L:
            if s.area<14:continue
            if p.area<4000: # se endereza con la parcela
                w=Af.rotate(s,-an,origin=(0,0),use_radians=True);o=w.minimum_rotated_rectangle;s=Af.rotate(w if s.area/o.area<.8 else box(*w.bounds),an,origin=(0,0),use_radians=True).intersection(p);s=max(s.geoms,key=lambda a:a.area) if hasattr(s,'geoms') else s
                if s.geom_type!='Polygon' or s.area<14:continue
            m=features.rasterize([(s,1)],X.shape,transform=af).astype(bool)&ed
            if m.sum()<12:continue
            R.append((7000000+len(R),Polygon(s.exterior),su,su-.5,[(Polygon(s.exterior),su+float(np.clip(np.percentile(h[m],62),2.6,60)))],False))
    hv=nd.gaussian_filter(np.where(veg,h,0),1.5);mx=(hv==nd.maximum_filter(hv,9))&(hv>3)&ins
    arb+=[(float(X[a,b]),float(Z[a,b]),float(min(h[max(0,a-1):a+2,max(0,b-1):b+2].max(),24))) for a,b in zip(*np.where(mx))]
pickle.dump(dict(ed=R,arb=arb,falta=FALTA),open('fondo_ide.pkl','wb'));H=[r[4][0][1]-r[2] for r in R];print('edificios de fondo',len(R),'árboles',len(arb),'alturas',np.percentile(H,[5,50,95,100]).round(1))
