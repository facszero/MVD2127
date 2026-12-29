# Trazado del Centro contra el mapa de alturas reales. Unidades: metros reales; el juego usa x1.3
import numpy as np, json, cv2, sys
from dec import raw
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
E=1.3; HW=11; SEMI=(HW+3)/E
H=np.load('H.npy'); X0,Z0=-700,-800
# suelo real: grilla + malla de calzada
import dec
J,B=dec.glb()
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']];n={'VEC3':3,'VEC4':4,'SCALAR':1,'VEC2':2}[a['type']]
    o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); w=np.dtype(t).itemsize*n
    if st and st!=w: return np.lib.stride_tricks.as_strided(np.frombuffer(B,np.uint8)[o:],(a['count'],w),(st,1)).copy().view(t).reshape(-1,n)
    return np.frombuffer(B,t,a['count']*n,o).reshape(-1,n)
G=np.full(H.shape,np.nan,np.float32)
for m in J['meshes'][:3]:
    p=m['primitives'][0];P=acc(p['attributes']['POSITION']);I=acc(p['indices']).reshape(-1,3)
    for t in P[I]:
        cv2.fillConvexPoly(G,np.round(t[:,[0,2]]-[X0,Z0]).astype(np.int32),float(t[:,1].mean()))
np.save('G.npy',G)
