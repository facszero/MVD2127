import json,base64,io,numpy as np,sys
from PIL import Image
from scipy.spatial import cKDTree
UM=float(sys.argv[1]);M='/home/claude/mvd/mod/';rg=np.random.default_rng(1)
def dec(J):
    g=J['g'];f=lambda k,t:np.frombuffer(base64.b64decode(g[k]),t);return f('p','<i2').reshape(-1,3),f('n','i1').reshape(-1,3),f('u','<u2').reshape(-1,2),f('i','<u2').reshape(-1,3).astype(int)
def tex(J):
    s=J['t']['c'];s=s.split(',')[1] if s.startswith('data:') else s;return np.asarray(Image.open(io.BytesIO(base64.b64decode(s))).convert('RGB')).astype('f4')
for id in 'taxi patrullero omnibus vespa chevette escort fiat r5 indio mehari gol lechero'.split():
    F=json.load(open(M+id+'.json'));L=json.load(open('/tmp/mod1/'+id+'_1.json'));E=np.array(F['ext'])/32767
    P,Nn,U,I=dec(F);A=np.linalg.norm(np.cross((P[I[:,1]]-P[I[:,0]].astype(float))*E,(P[I[:,2]]-P[I[:,0]].astype(float))*E),axis=1);n=500000
    t=rg.choice(len(I),n,p=A/A.sum());r=rg.random((n,2));fl=r.sum(1)>1;r[fl]=1-r[fl];w=np.c_[1-r.sum(1),r]
    ip=lambda X:np.einsum('ij,ijk->ik',w,X[I[t]].astype(float))
    S=ip(P)*E;SU=ip(U)/65535;SN=ip(Nn);SN/=np.linalg.norm(SN,axis=1)[:,None]+1e-9;k=.04
    T=tex(L);H=T.shape[0];sm=lambda u:T[np.clip((u[...,1]*H).astype(int),0,H-1),np.clip((u[...,0]*H).astype(int),0,H-1)]
    # flipY: decidir la orientación que hace coincidir completo y liviano
    TF=tex(F);h=TF.shape[0];sf=lambda u:TF[np.clip((u[...,1]*h).astype(int),0,h-1),np.clip((u[...,0]*h).astype(int),0,h-1)]
    p,nn,u,i=dec(L);u=u.astype(float)/65535;fy=lambda q:np.stack([q[...,0],1-q[...,1]],-1)
    K=cKDTree(np.c_[S,SN*k]);W=np.array([[1/3]*3,[.6,.2,.2],[.2,.6,.2],[.2,.2,.6],[.45,.45,.1],[.1,.45,.45],[.45,.1,.45],[.8,.1,.1],[.1,.8,.1],[.1,.1,.8]])
    pt=p[i].astype(float)*E;fn=np.cross(pt[:,1]-pt[:,0],pt[:,2]-pt[:,0]);ar=np.linalg.norm(fn,axis=1);fn/=ar[:,None]+1e-12
    Q=np.einsum('qk,tkc->tqc',W,pt);q=np.c_[Q.reshape(-1,3),np.repeat(fn,len(W),0)*k];_,z=K.query(q,workers=-1);RU=SU[z].reshape(len(i),len(W),2)
    c0=np.abs(sf(RU)-sm(np.einsum('qk,tkc->tqc',W,u[i]))).max(-1).mean();c1=np.abs(sf(fy(RU))-sm(fy(np.einsum('qk,tkc->tqc',W,u[i])))).max(-1).mean();o=(lambda x:x) if c0<=c1 else fy
    ref=sf(o(RU));err=lambda uv:np.abs(ref-sm(o(np.einsum('qk,tkc->tqc',W,uv)))).max(-1)
    e0=err(u[i]);
    cor=pt*.97+pt.mean(1)[:,None]*.03;_,z=K.query(np.c_[cor.reshape(-1,3),np.repeat(fn,3,0)*k],workers=-1);uv1=SU[z].reshape(-1,3,2);e1=err(uv1)
    md=np.argmin(np.abs(ref[:,:,None]-ref[:,None]).max(-1).sum(2),1);uv2=np.repeat(RU[np.arange(len(i)),md][:,None],3,1);e2=err(uv2)
    f=lambda e:np.maximum(e-22,0).mean(1);s0,s1,s2=f(e0),f(e1),f(e2)+1.5;ch=(s0>UM)&(np.minimum(s1,s2)<s0*.35);nu=np.where((s1<=s2)[:,None,None],uv1,uv2)
    b=np.where(ch)[0];pa=p;na=nn;ua=np.round(u*65535).astype('<u2');ii=i.copy();ii[b]=len(p)+np.arange(len(b)*3).reshape(-1,3)
    pa=np.r_[p,p[i[b]].reshape(-1,3)];na=np.r_[nn,nn[i[b]].reshape(-1,3)];ua=np.r_[ua,np.round(np.clip(nu[b],0,1)*65535).astype('<u2').reshape(-1,2)]
    us,inv=np.unique(ii.ravel(),return_inverse=True);assert len(us)<65535
    B=lambda a,t:base64.b64encode(np.ascontiguousarray(a).astype(t).tobytes()).decode();L['g']={'p':B(pa[us],'<i2'),'n':B(na[us],'i1'),'u':B(ua[us],'<u2'),'i':B(inv,'<u2')}
    json.dump(L,open(M+id+'_1.json','w'),separators=(',',':'));fin=np.where(ch,np.minimum(s1,s2),s0);print(id,'triángulos corregidos',len(b),'de',len(i),'área mala %.2f%% -> %.2f%%'%(100*ar[s0>6].sum()/ar.sum(),100*ar[fin>6].sum()/ar.sum()))
