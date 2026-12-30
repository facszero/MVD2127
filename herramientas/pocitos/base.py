# Pocitos: datos base en metros locales (x este, z sur). Origen elegido para que el barrio quede centrado en el juego.
import os,json,glob,numpy as np,rasterio
from shapely.geometry import Polygon,Point,LineString,box,shape,MultiPolygon
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
B=os.environ.get('DATOS_POC','/home/claude/datos/poc/');ESTE,NORTE,COTA=577500.,6135720.,21.1353
capa=lambda n:json.load(open(B+n+'.json'))['features']
def loc(c):c=np.asarray(c,float)[...,:2];return np.stack([c[...,0]-ESTE,NORTE-c[...,1]],-1)
def polis(g):
    for q in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
        p=Polygon(loc(q[0]),[loc(h) for h in q[1:]]).buffer(0)
        for r in (p.geoms if hasattr(p,'geoms') else [p]):
            if r.area>1:yield r
VIAS=[(f['properties']['nom_calle'],LineString(loc(f['geometry']['coordinates']))) for f in capa('cb_v_sig_vias')]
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
MDT=lambda:raster([B+'mdt%d.tif'%k for k in(4,5,6,3,7,8)]+['/home/claude/datos/J29C4O2_MDT_Remesa_01_MVD.tif'])
MDS=lambda:raster(sorted(glob.glob(B+'mds/*.tif'))+glob.glob('/home/claude/datos/mds/*.tif'),5)
PER=Polygon([(-60,262),(-150,60),(-262,-200),(-212,-330),(-262,-440),(-215,-600),(-120,-770),(50,-985),(165,-1120),(330,-1190),(700,-1235),(850,-1190),(1000,-1130),(1150,-1085),(1290,-1010),(1312,-900),(1310,-760),(1300,-640),(1160,-630),(1070,-745),(1040,-770),(900,-790),(800,-795),(620,-630),(500,-470),(400,-320),(350,-150),(345,20),(420,80),(590,90),(605,130),(570,200),(430,262)])
