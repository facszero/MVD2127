# Tres Cruces y Parque Batlle: datos base en metros locales (x este, z sur)
import json,glob,os,pickle,numpy as np
from shapely.geometry import Polygon,Point,LineString,box,shape,MultiPolygon
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
D_=os.environ.get('DATOS_TCR','/home/claude/datos/tcr/');B=D_+'capas/';ESTE,NORTE,COTA=576900.,6138500.,21.1353
capa=lambda n:json.load(open(B+n+'.json'))['features']
def loc(c):c=np.asarray([k[:2] for k in c] if np.ndim(c[0]) else c,float)[...,:2];return np.stack([c[...,0]-ESTE,NORTE-c[...,1]],-1)
def polis(g):
    for q in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates'] if g['type']=='MultiPolygon' else []):
        p=Polygon(loc(q[0]),[loc(h) for h in q[1:]]).buffer(0)
        for r in (p.geoms if hasattr(p,'geoms') else [p]):
            if r.area>1:yield r
VIAS=[(f['properties']['nom_calle'],LineString(loc(f['geometry']['coordinates']))) for f in capa('cb_v_sig_vias')];TIPO_V=[f['properties'] for f in capa('cb_v_sig_vias')]
SIL=[(f['properties']['gid'],p) for f in capa('cb_v_sig_siluetas_mvd') for p in polis(f['geometry'])]
class Raster:
    def __init__(s,a,x0,y1,q):s.a,s.x0,s.y1,s.q=a,x0,y1,q
    def __call__(s,x,z):
        x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float));i=((s.y1-NORTE+z)/s.q).astype(int);j=((x+ESTE-s.x0)/s.q).astype(int);k=(i>=0)&(j>=0)&(i<s.a.shape[0])&(j<s.a.shape[1]);r=np.full(x.shape,np.nan);r[k]=s.a[i[k],j[k]];return r-COTA
def _r(k):G=np.load(D_+'alt40.npz');return Raster(G[k],float(G['x0']),float(G['y1']),.4)
MDT=lambda:_r('T')
MDS=lambda:_r('S')
_z=pickle.load(open(D_+'zona.pkl','rb'));PER=Polygon(loc(_z[0].exterior.coords)).simplify(1.);FON=Polygon(loc(_z[1].exterior.coords))
_ac=lambda u,v:(-860.6025+.10706*u-.99425*v,-245.2508+.99425*u+.10706*v) # marco de Acevedo Díaz
PER=PER.union(Polygon([_ac(-9,-3),(_ac(236,-3)),_ac(236,7),_ac(-9,7)])).buffer(.5,join_style=2).buffer(-.5,join_style=2);PER=Polygon(PER.exterior).simplify(.3) # la calle entera, de vereda a vereda, entre Nicaragua y Goes
