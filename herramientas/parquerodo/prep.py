import pyogrio,pickle,json,numpy as np,rasterio,glob,time
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
from shapely import from_wkb
from shapely.geometry import mapping
Z,Z2=pickle.load(open('zona.pkl','rb'));b=Z2.buffer(160).bounds;f=glob.glob('parc/x/*.shp')[0];print(pyogrio.read_info(f)['fields'],pyogrio.read_info(f)['crs'])
from pyproj import Transformer;from shapely.ops import transform
I=Transformer.from_crs(32721,4326,always_xy=True);D=Transformer.from_crs(4326,32721,always_xy=True);lo=I.transform(b[0],b[1]);hi=I.transform(b[2],b[3])
m,_,g,v=pyogrio.raw.read(f,bbox=(*lo,*hi));G=[transform(D.transform,q) for q in from_wkb(g)];print('parcelas',len(G),[ (n,a[:3]) for n,a in zip(m['fields'],v)][:14])
fe=[dict(type='Feature',geometry=mapping(q),properties={str(n):(str(a[i])) for n,a in zip(m['fields'],v)}) for i,q in enumerate(G)]
json.dump(dict(type='FeatureCollection',features=fe),open('parcelas.json','w'))
import matplotlib;matplotlib.use('Agg')
