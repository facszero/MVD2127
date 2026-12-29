# mapa sin árboles ni mobiliario + centrado en calle + perfil de altura => ruta.json (unidades de juego)
import numpy as np, json, cv2, os
from dec import *
X0,Z0=-700,-800;E=1.3;HW=10.5;SEMI=(HW+3)/E;MG=.35
if not os.path.exists('H2.npy'):
    H=np.full((1300*2,2400*2),-99,np.float32);T=[]
    for m in mallas():
        if m['lod'] or m['zona']==4 or m['k'] in('mob','fabini','libertador','plaza','paz'): continue
        T.append(m['p'][m['I']].reshape(-1,3,3))
    T=np.concatenate(T);T=T[np.argsort(T[:,:,1].max(1))]
    for t in T: cv2.fillConvexPoly(H,np.round((t[:,[0,2]]-[X0,Z0])*2).astype(np.int32),float(t[:,1].max()))
    np.save('H2.npy',H)
H=np.load('H2.npy');G=np.load('G.npy')
import ruta2 as R; from scipy.ndimage import gaussian_filter1d as gf
def h(q): return H[np.clip(np.round((q[...,1]-Z0)*2).astype(int),0,H.shape[0]-1),np.clip(np.round((q[...,0]-X0)*2).astype(int),0,H.shape[1]-1)]
A=json.load(open('puntos3.json'));Q,L=R.spline([p[:2] for p in A]);N=len(Q);st=L/N
pr=lambda a,k:np.roll(a,k,0)
# marca de calle por cercanía al punto de control
cal=np.array([A[np.argmin([np.hypot(q[0]-p[0],q[1]-p[1]) for p in A])][2]=='c' for q in Q])
for it in range(6):
    t=pr(Q,-1)-pr(Q,1);t/=np.linalg.norm(t,axis=1)[:,None];r=np.c_[-t[:,1],t[:,0]]
    su=gf(np.nan_to_num(R.g(G,Q)),10,mode='wrap'); d=np.arange(0,16,.25);des=np.zeros(N)
    lib=[]
    for s in(-1,1):
        o=h(Q[:,None]+r[:,None]*d[None,:,None]*s)>su[:,None]+8; lib.append(np.where(o.any(1),d[o.argmax(1)],16))
    li,ld=lib
    if it==5: break
    w=int(8/st); mn=lambda a:np.min([pr(a,k) for k in range(-w,w+1)],0)
    des=np.where(cal,np.clip((mn(ld)-mn(li))/2,-3,3),0); Q=Q+r*gf(des,12/st,mode='wrap')[:,None]*.8
k=gf(np.einsum('ij,ij->i',pr(t,-1)-pr(t,1),r)/(2*st),6,mode='wrap')/E
D=np.arange(-SEMI-MG,SEMI+MG+.1,.25);mx=h(Q[:,None]+r[:,None]*D[None,:,None]).max(1);mx=np.max([pr(mx,k) for k in range(-2,3)],0)
base=su+np.interp(0,[0],[6.2]); req=np.where((mx>su+8)&~(cal&(np.minimum(li,ld)>SEMI)),mx+2.6/E+2.2,base)
dd=np.arange(N)*st;dist=np.abs(dd[:,None]-dd[None]);dist=np.minimum(dist,L-dist);PEN=.25
y=(req[None]-PEN*np.maximum(0,dist-10)).max(1); y=gf(y,16/st,mode='wrap')
for _ in range(30):
    f=req-y; 
    if f.max()<.02: break
    y+=gf(np.maximum(f,0),14/st,mode='wrap')*1.6
if __name__=='__main__':
    print('largo juego',round(L*E),'pend máx',np.abs(np.diff(y)/st).max().round(3),'falta altura',(req-y).max().round(2),'R mín',round(1/np.abs(k).max()))
    b=cal&(np.minimum(li,ld)<SEMI)&(y-2<mx); print('roza en',[(Q[i].round().astype(int).tolist(),li[i],ld[i],mx[i].round(1),y[i].round(1)) for i in np.where(b)[0][::4]])
    for i in range(0,N,25): print(i,Q[i].round().astype(int),'calle' if cal[i] else 'azotea','suelo',su[i].round(1),'techo',mx[i].round(1),'pista',y[i].round(1),'lib',li[i],ld[i],'R',round(1/max(abs(k[i]),1e-4)))
    n=round(L*E/12);u=np.arange(n)*N/n;f=lambda a:np.interp(u,np.arange(N+1),np.r_[a,a[0]])
    P=np.c_[f(Q[:,0]),f(y),f(Q[:,1])]*E; json.dump(P.round(1).tolist(),open('ruta.json','w')); np.save('Q.npy',np.c_[Q[:,0],y,Q[:,1],r,su,cal,li,ld])
    im=cv2.imread('mapa.png')
    for s in(-1,1): cv2.polylines(im,[np.round(Q+r*SEMI*s-[X0,Z0]).astype(np.int32)],True,(255,255,255),1)
    cv2.imwrite('ruta.png',im[200:950,350:2000])
