import numpy as np
from PIL import Image
def ras(raw,R):  # posición y normal por texel
    b=open(raw,'rb').read();n,m=np.frombuffer(b,'<u4',2);V=np.frombuffer(b,'<f4',n*8,8).reshape(-1,8);I=np.frombuffer(b,'<u4',m,8+n*32).reshape(-1,3).astype(int)
    X=np.zeros((R,R,6),'f4');C=np.zeros((R,R),bool);q=np.stack([V[:,6],1-V[:,7]],1)*R
    for t in I:
        A=q[t];x0,y0=np.maximum(np.floor(A.min(0)-1),0).astype(int);x1,y1=np.minimum(np.ceil(A.max(0)+1),R).astype(int);d=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[2,0]-A[0,0])*(A[1,1]-A[0,1])
        if abs(d)<1e-9 or x1<=x0 or y1<=y0:continue
        xx,yy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5);a=((xx-A[0,0])*(A[2,1]-A[0,1])-(A[2,0]-A[0,0])*(yy-A[0,1]))/d;c=((A[1,0]-A[0,0])*(yy-A[0,1])-(xx-A[0,0])*(A[1,1]-A[0,1]))/d;w=1-a-c;e=-1/max(1,abs(d)**.5);k=(w>=e)&(a>=e)&(c>=e)
        yi=yy[k].astype(int);xi=xx[k].astype(int);X[yi,xi]=np.stack([w[k],a[k],c[k]],1)@V[t][:,:6];C[yi,xi]=1
    return X,C
def vista(X,C,T,d,up,lo,hi,S=900,dep=None):  # proyección ortográfica de los texels: u,v en unidades del modelo
    d=np.array(d,float);d/=np.linalg.norm(d);x=np.cross(up,d);x/=np.linalg.norm(x);y=np.cross(d,x);P=X[C];c=T[C];f=P[:,3:]@d>.15;P=P[f];c=c[f];u=P[:,:3]@x;v=P[:,:3]@y;z=P[:,:3]@d;k=(u>lo[0])&(u<hi[0])&(v>lo[1])&(v<hi[1]);u,v,z,c=u[k],v[k],z[k],c[k];s=S/max(hi[0]-lo[0],hi[1]-lo[1]);o=np.argsort(z);im=np.zeros((int((hi[1]-lo[1])*s)+3,int((hi[0]-lo[0])*s)+3,3),'u1')
    a=((u-lo[0])*s).astype(int)[o];b=((hi[1]-v)*s).astype(int)[o]
    for i in range(3):
        for j in range(3):im[b+j-0 if j else b,a+i]=c[o]
    return im
