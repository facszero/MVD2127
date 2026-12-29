# Empaqueta la ciudad real en coordenadas de juego (x1.3): mapa/centro.json + mapa/centro_*.webp
import numpy as np, json, base64, gzip, cv2, os, sys
from dec import *
from ruta3 import h, su
OFF=np.array([450,-21.2,-280.]); OUT='/home/claude/mvd2127/mapa'; os.makedirs(OUT,exist_ok=True); E=1.3; HW=10.5
Q=np.load('Q.npy'); C=Q[:,[0,2]]; Yt=Q[:,1]; r=Q[:,3:5]
from scipy.spatial import cKDTree
K=cKDTree(C)
def dentro(p):
    d,i=K.query(p[:,[0,2]]); q=p[:,[0,2]]-C[i]; lat=np.abs((q*r[i]).sum(1)); dy=p[:,1]-Yt[i]
    return (d<(HW+4)/E)&(lat<(HW+3.6)/E)&(dy>-3.4/E)&(dy<10)
zz=lambda d:((d.astype(np.int64)<<1)^(d.astype(np.int64)>>63))
def p16(q):
    d=np.diff(q.astype(np.int64).T,axis=1,prepend=0).ravel(); d=((d+32768)&65535)-32768; z=zz(d).astype(np.uint16); return np.r_[(z&255).astype(np.uint8),(z>>8).astype(np.uint8)]
rec=[];recf=[];out=[];meta=[];tot=0;info=[]
def poner(z,k,lod,p,uv,c,I,q=None):
    lo=p.min(0);A=np.maximum(p.max(0)-lo,1e-3); q=np.round((p-lo)/A*65535).astype(np.uint16)
    cc=np.diff(c.astype(np.int64).T,axis=1,prepend=0)&255; zi=zz(np.diff(I.astype(np.int64),prepend=0)).astype(np.uint32)
    out.extend([p16(q),p16(uv) if uv is not None else np.zeros(0,np.uint8),cc.astype(np.uint8).ravel(),(zi&255).astype(np.uint8),((zi>>8)&255).astype(np.uint8),((zi>>16)&255).astype(np.uint8)])
    meta.append([z,k,lod,len(p),len(I),((lo-OFF)*E).round(3).tolist(),(A*E).round(3).tolist(),0 if uv is None else 1])
for m in mallas():
    z,k,l=m['zona'],m['k'],m['lod']; p=m['p'];I=m['I'].reshape(-1,3)
    lo,hi=p.min(0),p.max(0)
    if z!=4:
        q=np.clip(C,lo[[0,2]],hi[[0,2]]); dm=np.hypot(*(q-C).T).min()
        if dm>330 : continue
        if l==0 and dm>120 and any(a[0]==z and a[1]==k and a[2]==1 for a in raw['meta']): continue
    if z!=4:
        T=p[I]; T=T.reshape(-1,3); de=(dentro(T)|dentro(T)).reshape(-1,3).any(1)|dentro(p[I].mean(1)); 
        if de.any(): info.append((z,k,l,int(de.sum()),round(float((p[I][de].max((0,1))[1])),1)))
        I=I[~de]
    if k=='mob' and z in(5,7): # semáforos y franjas de la versión actual: los reemplaza la calle de 2127
        t=I[:,0]; ti=(m['uv'][t,0]/65535*8).astype(int)+8*(m['uv'][t,1]/65535*8).astype(int); v=(ti==40)|(ti==47)
        if len(p)==34158: v|=(t>=25578)&(t<26774)
        I=I[~v]
    if z!=4 and l==0 and de.any(): rec.append((m,m['I'].reshape(-1,3)[de]))
    I=I.ravel(); u,inv=np.unique(I,return_inverse=True)
    if len(u)==0: continue
    poner(z,k,l,p[u],m['uv'][u],m['c'][u],inv)
print('recortes',info)
import ruta  # malla del terreno
for i,m in enumerate(J['meshes'] if False else ruta.J['meshes']):
    pr=m['primitives'][0];p=ruta.acc(pr['attributes']['POSITION']).astype(float);c=ruta.acc(pr['attributes']['COLOR_0']);a=ruta.J['accessors'][pr['attributes']['COLOR_0']]
    if c.dtype!=np.uint8: c=np.round(np.clip(c.astype(float)/(65535 if c.dtype==np.uint16 else 1),0,1)*255)
    I=ruta.acc(pr['indices']).ravel(); poner(3,['calzada','aceras','plazas','marcas'][i],0,p,None,c[:,:3].astype(np.uint8),I)
# capa 2127 (fuente_visor/futuro.js): 8 = atlas de carteles y torres, 9 = pintura lisa, 10 = proyecciones que giran
F=json.load(open('futuro.json')); viv=[]; nq=0
for m in F:
    p=np.array(m['p'],float).reshape(-1,3); c=np.array(m['c'],np.uint8).reshape(-1,3); I=np.array(m['i']); uv=None if m['uv'] is None else np.round(np.clip(np.array(m['uv']).reshape(-1,2),0,1)*65535).astype(np.uint16)
    if m['live']: viv.append(((np.array(m['pos'])-OFF)*E).round(2).tolist()); poner(10,'vivo%d'%(len(viv)-1),0,p*m['esc']+OFF,uv,c,I); continue
    q=p.reshape(-1,4,3); G_=np.linspace(0,1,7); A=np.stack([(q[:,0]*(1-a)+q[:,1]*a)*(1-e)+(q[:,3]*(1-a)+q[:,2]*a)*e for a in G_ for e in G_],1)
    d,i=K.query(A[:,:,[0,2]].reshape(-1,2)); f=A.reshape(-1,3); lat=np.abs(((f[:,[0,2]]-C[i])*r[i]).sum(1)); dy=f[:,1]-Yt[i]
    x=((lat<(HW+3.3)/E)&(d<11)&(dy>-2.9/E)&(dy<3))|((lat<(HW+.6)/E)&(d<11)&(dy>=3)&(dy<12)); x=x.reshape(len(q),-1).any(1); nq+=int(x.sum())
    if x.any(): recf.append((p,uv,c,I.reshape(-1,6)[x].ravel()))
    J_=I.reshape(-1,6)[~x].ravel(); 
    if not len(J_): continue
    u,inv=np.unique(J_,return_inverse=True); poner(8 if uv is not None else 9,'f%d'%len(meta),0,p[u],None if uv is None else uv[u],c[u],inv)
# 11 y 12 = lo que se saca para la pista (árboles, toldos); el manejo libre lo vuelve a mostrar
for m,T_ in rec:
    u,inv=np.unique(T_.ravel(),return_inverse=True); poner(11,'r%d'%len(meta),0,m['p'][u],m['uv'][u],m['c'][u],inv)
for p,uv,c,T_ in recf:
    u,inv=np.unique(T_,return_inverse=True); poner(12 if uv is not None else 13,'r%d'%len(meta),0,p[u],None if uv is None else uv[u],c[u],inv)
print('capa 2127: cuadros quitados',nq,'vivos',viv)
b=gzip.compress(np.concatenate(out).tobytes(),9,mtime=0)
json.dump({'v':1,'vivos':viv,'meta':meta,'b':base64.b64encode(b).decode()},open(OUT+'/centro.json','w'),separators=(',',':'))
print('MB',len(b)/1e6,'mallas',len(meta),'tri L0',sum(a[4] for a in meta if a[2]==0)//3,'tri L1',sum(a[4] for a in meta if a[2]==1)//3)
