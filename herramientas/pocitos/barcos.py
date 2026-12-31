# Barcos y muelles del Puertito del Buceo: manchas claras sobre el agua en la ortofoto
import pickle;from base import *
from orto import crop
from scipy import ndimage as nd
SU=pickle.load(open('suelo.pkl','rb'));x0,z0,rx,rz=1865,-1140,165,235;s=1650;k=2*rx/s;im=np.asarray(crop(x0,z0,rx,s,rz)).astype(float);h,w=im.shape[:2]
X=x0-rx+(np.arange(w)+.5)*k;Z=z0-rz+(np.arange(h)+.5)*k;xx,zz=np.meshgrid(X,Z)
from shapely import contains_xy
V=im.max(2);sat=V-im.min(2);tm=SU['tierra'];thin=tm.difference(tm.buffer(-3).buffer(3.5));tierra=tm.buffer(-3).buffer(4)
ag=~contains_xy(tierra,xx,zz)&(V>5);m=ag&(V>150)&(sat<60);m=nd.binary_opening(m,iterations=1);lb,n=nd.label(nd.binary_closing(m,iterations=1));B=[]
for q,sl in enumerate(nd.find_objects(lb),1):
    j,i=np.nonzero(lb[sl]==q);a=len(j)*k*k
    if a<3.2 or a>90:continue
    c=np.stack([i*k,j*k],1);mu=c.mean(0);u,sv,vt=np.linalg.svd(c-mu,full_matrices=False);p=(c-mu)@vt.T;L=np.ptp(p[:,0])+k;A=np.ptp(p[:,1])+k
    if L<3.5 or L>22 or A>7 or L/A<1.5:continue
    B.append([round(float(v),2) for v in(X[sl[1].start]+mu[0],Z[sl[0].start]+mu[1],np.arctan2(vt[0,1],vt[0,0]),min(L,16),min(A,4.6))])
print('barcos',len(B),im.shape);M=[p for p in(thin.geoms if hasattr(thin,'geoms') else [thin]) if p.geom_type=='Polygon' and p.area>25 and p.centroid.x>1840 and p.centroid.y<-930];print([(round(p.area),[round(v) for v in p.bounds]) for p in M])
json.dump(dict(barcos=B,muelles=[[[round(x,1),round(z,1)] for x,z in p.minimum_rotated_rectangle.exterior.coords[:-1]] for p in M]),open('puerto.json','w'))
from PIL import Image,ImageDraw
g=Image.fromarray(im.astype('u1'));d=ImageDraw.Draw(g)
for x,z,a,L,A in B:c=((x-x0+rx)/k,(z-z0+rz)/k);d.line([c[0]-np.cos(a)*L/2/k,c[1]-np.sin(a)*L/2/k,c[0]+np.cos(a)*L/2/k,c[1]+np.sin(a)*L/2/k],fill='red',width=3)
g.resize((825,1175)).save('/tmp/bar.jpg')
