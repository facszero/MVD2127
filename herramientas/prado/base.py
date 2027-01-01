# Prado: datos base en metros locales (x este, z sur). Origen elegido para que el barrio quede centrado en el juego.
import json,glob,numpy as np,rasterio
from shapely.geometry import Polygon,Point,LineString,box,shape,MultiPolygon
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
import os;from perimetro import *
B=os.environ.get('DATOS_PRADO','/home/claude/datos/prado/');ZIP=os.environ.get('MODELO_PRADO','/home/claude/zip/prado/')
capa=lambda n:json.load(open(B+n+'.json'))['features']
def loc(c):c=np.asarray(c,float)[...,:2];return np.stack([c[...,0]-ESTE,NORTE-c[...,1]],-1)
def polis(g):
    for q in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
        p=Polygon(loc(q[0]),[loc(h) for h in q[1:]]).buffer(0)
        for r in (p.geoms if hasattr(p,'geoms') else [p]):
            if r.area>1:yield r
VIAS=[];TIPO_V=[]
for f in capa('cb_v_sig_vias'):
    g=f['geometry']
    for c in ([g['coordinates']] if g['type']=='LineString' else g['coordinates']):VIAS.append((f['properties']['nom_calle'] or 'S/D',LineString(loc(c))));TIPO_V.append(f['properties']['tipo'])
SIL=[(f['properties']['gid'],p) for f in capa('cb_v_sig_siluetas_mvd') for p in polis(f['geometry'])]
class Raster:
    def __init__(s,fs):s.D=[(d:=rasterio.open(f),d.read(1)) for f in fs]
    def __call__(s,x,z): # altura absoluta - cota
        x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float));r=np.full(x.shape,np.nan);e=x+ESTE;n=NORTE-z
        for d,a in s.D:
            i=((d.bounds.top-n)/d.res[1]).astype(int);j=((e-d.bounds.left)/d.res[0]).astype(int);k=(i>=0)&(j>=0)&(i<a.shape[0])&(j<a.shape[1])&np.isnan(r);v=a[i[k],j[k]].astype(float);v[v<-100]=np.nan;r[k]=v
        return r-COTA
def raster(fs,paso=1):
    R=Raster.__new__(Raster);R.D=[]
    class D:pass
    for f in fs:
        d=rasterio.open(f);a=d.read(1)[paso//2::paso,paso//2::paso];q=D();q.bounds=d.bounds;q.res=(d.res[0]*paso,d.res[1]*paso);R.D.append((q,a.copy()))
    return R
def MDT(): # hojas de 1 m; las del borde norte vienen reducidas en ide/*_MDT.npz
    R=raster(sorted(glob.glob(B+'mdt_*.tif')))
    for f in sorted(glob.glob(os.environ.get('IDE_PRADO',B+'ide/')+'*_MDT.npz')):
        d=np.load(f);a=d['A'];q=type('D',(),{})();r=float(d['res']);l,t=float(d['l']),float(d['t']);q.res=(r,r);q.bounds=rasterio.coords.BoundingBox(l,t-r*a.shape[0],l+r*a.shape[1],t);R.D.append((q,a))
    return R

# al norte de z=-1250 las capas de la Intendencia bajadas se cortan: huellas, veredas y ejes salen del modelo de Fernando
import pyproj;_TR=pyproj.Transformer.from_crs(4326,32721,always_xy=True);NORTE_Z=-1250
def polll(g):
    for q in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
        r=[np.stack(_TR.transform(*np.asarray(h,float)[:,:2].T),1) for h in q];p=Polygon(loc(r[0]),[loc(h) for h in r[1:]]).buffer(0)
        yield from (s for s in (p.geoms if hasattr(p,'geoms') else [p]) if s.geom_type=='Polygon' and s.area>1)
modelo=lambda n:json.load(open(ZIP+'modelo/'+n+'.geojson'))['features']
_hay={g for g,_ in SIL};HUE=[(f['properties'],p) for f in modelo('huellas') for p in polll(f['geometry'])];SIL+=[(q['gid'],p) for q,p in HUE if q['gid'] not in _hay]
_ya={(n,round(l.interpolate(.5,normalized=True).x/6),round(l.interpolate(.5,normalized=True).y/6)) for n,l in VIAS}
for f in modelo('ejes'):
    g=f['geometry']
    for c in ([g['coordinates']] if g['type']=='LineString' else g['coordinates']):
        l=LineString(loc(np.stack(_TR.transform(*np.asarray(c,float)[:,:2].T),1)));m=l.interpolate(.5,normalized=True)
        if m.y<NORTE_Z-60:VIAS.append((f['properties']['nom_calle'] or 'S/D',l));TIPO_V.append(f['properties']['tipo'])
ACE_N=[p for f in modelo('aceras') for p in polll(f['geometry']) if p.centroid.y<NORTE_Z]
