# Cuerpos y retiros de cada edificio del Prado con la superficie de 10 cm de la IDE (vuelo anterior al del modelo de Fernando).
# La altura general sigue siendo la del modelo (LiDAR 2024); si no coincide con la IDE, el edificio cambió y queda como estaba.
import pickle,glob,time,collections;from base import *
from scipy import ndimage as nd
from rasterio import features
from affine import Affine
T0=time.time();DI=os.environ.get('IDE_PRADO',B+'ide/');q=.5
class Hoja: # mosaico de hojas .npz en metros locales
    def __init__(s,k):s.L=[(np.load(f),) for f in sorted(glob.glob(DI+'*_'+k+'.npz'))];s.L=[(d['A'],float(d['l']),float(d['t']),float(d['res'])) for d, in s.L]
    def __call__(s,X,Z,c=None):
        r=np.full(X.shape,np.nan,'f4')
        for A,l,t,e in s.L:
            j=np.floor((X+ESTE-l)/e).astype(int);i=np.floor((t-(NORTE-Z))/e).astype(int);H,W=A.shape[-2:]
            if j.max()<0 or i.max()<0 or j.min()>=W or i.min()>=H:continue
            k=(i>=0)&(j>=0)&(i<H)&(j<W)&np.isnan(r);v=(A if c is None else A[c])[i[k],j[k]].astype('f4');r[k]=v
        return r
def grilla(p,m=0):
    x0,z0,x1,z1=p.bounds;nx,nz=int((x1-x0)/q)+3+2*m,int((z1-z0)/q)+3+2*m;x0-=m*q;z0-=m*q;X,Z=np.meshgrid(x0-q/2+q*np.arange(nx),z0-q/2+q*np.arange(nz));return X,Z,Affine(q,0,x0-q,0,q,z0-q)
def poli(M,af,p,s=.8,t=.7):
    o=[shape(k) for k,v in features.shapes(M.astype('u1'),M,transform=af)]
    for k in o:
        k=k.buffer(s,join_style=2).buffer(-s,join_style=2).simplify(t).buffer(0).intersection(p)
        for r in (k.geoms if hasattr(k,'geoms') else [k]):
            if r.geom_type=='Polygon':yield Polygon(r.exterior)
from shapely import affinity as Af
def derecho(r,p): # el retiro se endereza con el edificio y se lleva hasta la pared si queda a menos de 1,2 m
    c=np.array(p.minimum_rotated_rectangle.exterior.coords);d=np.hypot(*np.diff(c,axis=0).T);k=int(d.argmax());an=np.arctan2(*(c[k+1]-c[k])[::-1]);w=Af.rotate(r,-an,origin=(0,0),use_radians=True);b=w.bounds;B_=box(*b)
    if w.area/B_.area<.7:return r
    P_=Af.rotate(p,-an,origin=(0,0),use_radians=True);m=P_.bounds;e=[b[0]-(1.2 if b[0]-m[0]<1.2 else 0),b[1]-(1.2 if b[1]-m[1]<1.2 else 0),b[2]+(1.2 if m[2]-b[2]<1.2 else 0),b[3]+(1.2 if m[3]-b[3]<1.2 else 0)];o=Af.rotate(box(*e).intersection(P_),an,origin=(0,0),use_radians=True);o=max(o.geoms,key=lambda a:a.area) if hasattr(o,'geoms') else o
    return Polygon(o.exterior).simplify(.15) if o.geom_type=='Polygon' and o.area>12 else r
def cuerpos(p,hh,ins,af): # alturas sobre el suelo: [(planta, altura)], el primero es la base
    er=nd.binary_erosion(ins,iterations=2);er=er if er.sum()>=12 else ins;v=hh[er];tot=er.sum();gr=p.area>900
    lv=np.sort(v[v>1.8]) if (v>1.8).sum()>8 else np.array([2.8]);h0=max(2.6,np.percentile(lv,12));m=er&(hh>h0+2.2)
    if m.sum()>.82*tot:h0=max(2.6,np.percentile(v[v>h0+2.2],20))
    b=v[(v>h0-1.5)&(v<h0+2.2)];hb=float(np.median(b)) if len(b)>5 else h0;cu=[(p,hb)];piso=hb;M=er.copy()
    for _ in range(5 if gr else 3):
        m=nd.binary_opening(M&(hh>piso+2.2),iterations=2)
        if m.sum()*q*q<14:break
        w=hh[m];hn=max(piso+2.3,np.percentile(w,14));c=w[w<hn+2.2];hn=float(np.median(c)) if len(c) else hn
        for r in poli(nd.binary_dilation(m,iterations=2)&ins,af,p,.9,.75):
            if r.area<14:continue
            if r.area>.9*p.area and len(cu)==1:cu[0]=(p,hn);continue
            r=derecho(r,p)
            if r.area>.9*p.area and len(cu)==1:cu[0]=(p,hn);continue
            cu.append((r,hn))
        piso=hn;M=m
    return cu
_V=pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'verde.pkl'),'rb'))
def verde(C,X,Z,h): # vegetación según color y rugosidad; modelo ajustado en Tres Cruces, donde hay infrarrojo (acierta 86 %, 7 % de falsos)
    f=lambda a:nd.uniform_filter(a,3);r,g,b=[f(np.nan_to_num(C(X,Z,k))) for k in(0,1,2)];h=np.nan_to_num(h);s=r+g+b+1;m=nd.uniform_filter(h,5);ru=np.sqrt(np.maximum(nd.uniform_filter(h*h,5)-m*m,0));rs=nd.uniform_filter(np.minimum(ru,3),5)
    return _V.predict_proba(np.c_[(r/s).ravel(),(g/s).ravel(),np.log(s).ravel(),np.log1p(ru).ravel(),np.log1p(rs).ravel()])[:,1].reshape(X.shape)>.5
if __name__=='__main__':
    S,T_,C=Hoja('MDS'),MDT(),Hoja('RGB');AL=pickle.load(open('alturas.pkl','rb'));OUT={};c=collections.Counter();dif=[]
    for g,p,su,smin,cu,det in AL:
        if not det or p.area<30:continue
        X,Z,af=grilla(p);ins=features.rasterize([(p,1)],X.shape,transform=af).astype(bool)
        if ins.sum()<20:continue
        h=S(X,Z)-COTA
        if np.isnan(h[ins]).mean()>.1:c['sin dato']+=1;continue
        veg=verde(C,X,Z,h)&(h-su>1.5);H=cu[0][1]-su;hh=np.where(np.isnan(h),np.nanmedian(h[ins]),h)-su
        if (veg&ins).sum()>.45*ins.sum():c['bajo árboles']+=1;continue
        k=veg|~ins # copas sobre el techo y lo de afuera: toman el techo más cercano
        i=nd.distance_transform_edt(k,return_distances=False,return_indices=True);hh=nd.median_filter(hh[tuple(i)],5);v=hh[ins]
        cs=cuerpos(p,hh,ins,af);top=max(a[1] for a in cs);med=float(np.percentile(v,60));dif.append((H,med,top))
        if not(top>H-2.6 and min(a[1] for a in cs)<H+2.6) or abs(np.median(v)-H)>max(3.2,.3*H) and abs(top-H)>max(3.2,.3*H):c['cambió']+=1;continue
        if len(cs)==1:c['una sola altura']+=1;continue
        c['con retiros']+=1;OUT[g]=[(a,round(b+.6,2)) for a,b in cs] # el modelo mide unos 60 cm más (pretiles)
    pickle.dump(OUT,open('retiros.pkl','wb'));d=np.array(dif);print(dict(c),'cuerpos',sum(map(len,OUT.values())),'seg',round(time.time()-T0));print('modelo - IDE (p60)',np.percentile(d[:,0]-d[:,1],[5,25,50,75,95]).round(2),'modelo - tope',np.percentile(d[:,0]-d[:,2],[5,25,50,75,95]).round(2))
