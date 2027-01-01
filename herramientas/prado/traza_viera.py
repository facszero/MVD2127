# Desvío de la carrera por adentro del Parque Viera: entra por arriba de la tribuna sur, baja a la cancha y sale por la norte.
# Lee traza_base.npy (salida de traza.py) y escribe traza.npy. El resto de la pista no se mueve.
import runpy;from base import *
from scipy.interpolate import splprep,splev
G=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),'traza.py'),run_name='x');gf,mx,AN=G['gf'],G['mx'],G['AN']
B=np.load('traza_base.npy');T=MDT();cerca=lambda x,z:int(np.argmin(np.hypot(B[:,0]-x,B[:,2]-z)))
i0,i1=cerca(531,-95),cerca(480,-636);assert i0<i1
VIA=[(545,-163),(572,-225),(599,-288),(611,-352),(605,-420),(583,-490),(549,-556)]
ext=25;pts=np.r_[B[i0-ext:i0+1,::2],VIA,B[i1:i1+ext+1,::2]];w=np.r_[np.full(ext+1,8.),np.full(len(VIA),.35),np.full(ext+1,8.)]
tck,_=splprep(pts.T,w=w,s=len(VIA)*1.2);X=np.stack(splev(np.linspace(0,1,8000),tck),1)
a=int(np.argmin(np.hypot(*(X-B[i0,::2]).T)));b=int(np.argmin(np.hypot(*(X-B[i1,::2]).T)));X=X[a:b+1];s=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))];n=round(s[-1]/2);u=np.linspace(0,s[-1],n+1);S=np.stack([np.interp(u,s,X[:,0]),np.interp(u,s,X[:,1])],1)
Q=np.r_[B[:i0,::2],S,B[i1+1:,::2]];g,req,_=G['perfil'](Q,T);k=slice(i0,i0+n+1)
can=(Q[:,0]>572)&(Q[:,0]<648)&(Q[:,1]>-404)&(Q[:,1]<-303)
nec=np.maximum(np.where(can,g+3.9,g+8.4),np.where(req>g+1,req+np.where(can,2.8,4.4),-99))
base=np.interp(np.arange(n+1),[0,n],[B[i0,1],B[i1,1]]);y=np.r_[B[:i0,1],np.zeros(n+1),B[i1+1:,1]];w_=nec.copy();w_[:i0]=y[:i0];w_[i0+n+1:]=y[i0+n+1:];d=np.arange(len(Q))
P_=.215*2;m=slice(i0-40,i0+n+41);r=w_[m].copy();di=np.abs(np.arange(len(r))[:,None]-np.arange(len(r))[None])
for it in range(200):
    e=(r[None]-P_*di).max(1);h=gf(e,9);f=np.maximum(0,nec[m]-h)
    if f[30:-30].max()<.03:break
    r=np.maximum(r,e)+mx(f,11)*.6
t_=np.clip(np.minimum(np.arange(len(h))-28,len(h)-29-np.arange(len(h)))/24,0,1);t_=t_*t_*(3-2*t_);ol=np.r_[B[i0-40:i0,1],np.interp(np.arange(n+1)/n,np.arange(i1-i0+1)/(i1-i0),B[i0:i1+1,1]),B[i1+1:i1+41,1]];y[m]=ol*(1-t_)+h*t_
np.save('traza.npy',np.c_[Q[:,0],y,Q[:,1]]);dd=np.hypot(*np.diff(Q,axis=0).T)
t=np.roll(Q,-3,0)-np.roll(Q,3,0);a_=np.unwrap(np.arctan2(t[:,1],t[:,0]));c=gf(np.abs(np.gradient(a_))/2,4);v2=np.abs(np.diff(y,2))[m]
print('juego m',round((dd.sum()+np.hypot(*(Q[0]-Q[-1])))*1.3),'paso',dd.min().round(2),dd.max().round(2),'radio min zona (juego)',round(1.3/c[m].max()),'pend',np.abs(np.diff(y)[m]/dd[m]).max().round(3),'pend resto',np.abs(np.diff(B[:,1])/2).max().round(3),'quiebre',v2.max().round(3),'resto',np.abs(np.diff(B[:,1],2)).max().round(3),'margen',(y-nec)[m].min().round(2),'sobre cancha',(y-g)[can].min().round(1),'juego en cancha',round(can.sum()*2.6))
