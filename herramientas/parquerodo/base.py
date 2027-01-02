# Parque Rodó y punta del faro: datos base en metros locales (x este, z sur)
import json,glob,os,pickle,numpy as np
from shapely.geometry import Polygon,Point,LineString,box,shape,MultiPolygon
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
D_=os.environ.get('DATOS_ROD','/home/claude/datos/rodo/');B=D_+'capas/';ESTE,NORTE,COTA=576150.,6135250.,21.1353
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
def _r(k):G=np.load(D_+'alt40.npz');return Raster(G[k],float(G['x0']),float(G['y1']),float(G['q']))
MDT=lambda:_r('T')
MDS=lambda:_r('S')
_z=pickle.load(open(D_+'zona.pkl','rb'));PER=Polygon(loc(_z[0].exterior.coords)).simplify(1.);FON=Polygon(loc(_z[1].exterior.coords))
TIE=pickle.load(open(D_+'tierra.pkl','rb'));_l=lambda g:Polygon(loc(g.exterior.coords),[loc(h.coords) for h in g.interiors])
TIE=unary_union([_l(p).buffer(0) for p in (TIE.geoms if hasattr(TIE,'geoms') else [TIE])])
# Parque Sudestada: marco propio (u a lo largo, v hacia el sur), cubierta y muelle
SUC=np.array([-640.,-560.]);_g=np.radians(35);SUU=np.array([np.cos(_g),-np.sin(_g)]);SUV=np.array([np.sin(_g),np.cos(_g)]);SUH=-14.9
def sP(u,v):return tuple(float(k) for k in SUC+SUU*u+SUV*v)
def sPol(L):return Polygon([sP(u,v) for u,v in L])
SUO_=LineString([(-45,0),(45,0)]).buffer(85,quad_segs=14);SUO=sPol(SUO_.exterior.coords)
SUANX=sPol([(-90,-86),(-150,-86),(-150,-34),(-90,-34)]);SUDP=Polygon(unary_union([SUO,SUANX]).exterior)
PIERL=LineString([(-356.5,-816.),(-480,-745),sP(108,-50)]);PIER=PIERL.buffer(5.2,cap_style='flat',join_style=2)
def pier_h(x,z): # sube desde la vereda en los primeros 70 m
    t=np.clip(PIERL.project(Point(x,z))/70,0,1);return -16.9+(SUH+16.9)*t*t*(3-2*t)
PER=Polygon(unary_union([PER,SUDP,PIERL.buffer(5.2,cap_style='square',join_style=2)]).exterior)
