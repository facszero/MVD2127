# Versión lejana de los edificios del modelo: sólo piezas de más de 5 m y caras visibles a 700 m
import numpy as np;from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
def grandes(p,c):
    if not len(p):return p,c
    q=np.round(p.reshape(-1,3)*100).astype(np.int64);_,iv=np.unique(q,axis=0,return_inverse=True);iv=iv.ravel().reshape(-1,3);n=iv.max()+1;g=coo_matrix((np.ones(len(iv)*2),(np.r_[iv[:,0],iv[:,1]],np.r_[iv[:,1],iv[:,2]])),(n,n));_,L=connected_components(g,False);L=L[iv[:,0]];m=L.max()+1;lo=np.full((m,3),1e9);hi=-lo
    for k in range(3):np.minimum.at(lo,L,p[:,k]);np.maximum.at(hi,L,p[:,k])
    ar=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2;k=(np.linalg.norm(hi-lo,axis=1)[L]>5)&(ar>1.2)&(np.bincount(L)[L]<400);return p[k],c[k]
