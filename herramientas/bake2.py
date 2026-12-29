import sys,glob,numpy as np,xatlas
from scipy.spatial import cKDTree
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
id,pat=sys.argv[1:3];o='chk/mod/hi_'+id
f=lambda k,c:np.fromfile(f'{o}.{k}.f32','f4').reshape(-1,c)
P=f('P',3).reshape(-1,3,3);N=f('N',3).reshape(-1,3,3);U=f('U',2).reshape(-1,3,2);T=cKDTree(P.mean(1),leafsize=24,balanced_tree=False,compact_nodes=False)
b=pat[:-4];g=lambda s,m:np.asarray(Image.open(b+s).convert(m))
tx={'c':g('.png','RGB'),'m':g('_metallic.png','L')[...,None],'r':g('_roughness.png','L')[...,None]}
if glob.glob(b+'_emission.png'):tx['ex']=g('_emission.png','RGB')
import os
for L,R in (((0,int(os.environ['RS'])),) if 'RS' in os.environ else ((0,2048),(1,1024))):
    p=f(f'p{L}',3);I=np.fromfile(f'{o}.i{L}.u32','u4').reshape(-1,3)
    a=xatlas.Atlas();a.add_mesh(p,I);co=xatlas.ChartOptions();co.max_cost=4;co.normal_deviation_weight=1.2;po=xatlas.PackOptions();po.resolution=R;po.padding=4 if R>1500 else 2;po.bilinear=True;a.generate(co,po);vm,F,uv=a[0]
    p=p[vm];tri=p[F];fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);vn=np.zeros_like(p)
    for k in range(3):np.add.at(vn,F[:,k],fn)
    vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
    X=np.zeros((R,R,3),'f4');G=np.zeros((R,R,3),'f4');C=np.zeros((R,R),bool);q=uv[F]*R
    for t in range(len(F)):
        A=q[t];x0,y0=np.maximum(np.floor(A.min(0)-1),0).astype(int);x1,y1=np.minimum(np.ceil(A.max(0)+1),R).astype(int)
        d=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[2,0]-A[0,0])*(A[1,1]-A[0,1])
        if abs(d)<1e-9:continue
        xx,yy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5);w1=((xx-A[0,0])*(A[2,1]-A[0,1])-(A[2,0]-A[0,0])*(yy-A[0,1]))/d;w2=((A[1,0]-A[0,0])*(yy-A[0,1])-(xx-A[0,0])*(A[1,1]-A[0,1]))/d;w0=1-w1-w2;e=-.8/max(1,abs(d)**.5);m=(w0>=e)&(w1>=e)&(w2>=e)
        if not m.any():continue
        W=np.stack([w0[m],w1[m],w2[m]],1).astype('f4');yi=yy[m].astype(int);xi=xx[m].astype(int);X[yi,xi]=W@tri[t];G[yi,xi]=W@vn[F[t]];C[yi,xi]=1
    Y=X[C];gn=G[C];out={k:np.zeros((R,R,v.shape[2]),'u1') for k,v in tx.items()};on=np.zeros((R,R,3),'f4');res={k:[] for k in tx};rn=[]
    for s in range(0,len(Y),200000):
        y=Y[s:s+200000];K=8;_,ix=T.query(y,k=K,workers=2);A=P[ix];ab=A[:,:,1]-A[:,:,0];ac=A[:,:,2]-A[:,:,0];ap=y[:,None]-A[:,:,0]
        d00=(ab*ab).sum(2);d01=(ab*ac).sum(2);d11=(ac*ac).sum(2);d20=(ap*ab).sum(2);d21=(ap*ac).sum(2);dn=d00*d11-d01*d01+1e-12
        v=np.clip((d11*d20-d01*d21)/dn,0,1);w=np.clip((d00*d21-d01*d20)/dn,0,1);z=np.maximum(v+w,1);v/=z;w/=z;W=np.stack([1-v-w,v,w],2);c=(A*W[...,None]).sum(2);dist=np.linalg.norm(c-y[:,None],axis=2)
        nn=(N[ix]*W[...,None]).sum(2);dist+=(((nn*gn[s:s+200000][:,None]).sum(2))<0)*3.0
        j=dist.argmin(1);r=np.arange(len(y));u=(U[ix[r,j]]*W[r,j][...,None]).sum(1);rn.append(nn[r,j])
        for k,t in tx.items():
            h,wd=t.shape[:2];res[k].append(t[np.clip(((1-u[:,1])%1*h).astype(int),0,h-1),np.clip((u[:,0]%1*wd).astype(int),0,wd-1)])
    n=np.concatenate(rn);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;n=np.stack([n[:,2],n[:,1],-n[:,0]],1);im=np.full((R,R,3),128,'u1');im[C]=np.round((n*.5+.5)*255)
    n_=id+('' if L==0 else 'L');ff='chk/mod/'+n_
    for k in tx:
        out[k][C]=np.concatenate(res[k]);z=out[k];Image.fromarray(z if z.shape[2]==3 else z[...,0]).save(ff+{'c':'_c.png','m':'_m.png','r':'_r.png','ex':'_ex.png'}[k])
    Image.fromarray(im).save(ff+'_n.png')
    V=np.concatenate([p,vn,uv[:,:1],1-uv[:,1:]],1).astype('f4');open(ff+'.0.raw','wb').write(np.array([len(V),F.size],'u4').tobytes()+V.tobytes()+F.astype('u4').tobytes());print(n_,len(V),len(F),C.mean(),flush=True)
