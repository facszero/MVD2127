import json,gzip,struct,numpy as np
import os
CV=os.environ.get('MODELO_CV','/home/claude/zip/cv3/MODELO_CIUDAD_VIEJA/');CE=os.environ.get('MODELO_CENTRO','/home/claude/zip/MODELO_CENTRO/')
def J(p):return json.load(open(p))
def glb(p):
    B=open(p,'rb').read();n=struct.unpack('<I',B[12:16])[0];j=json.loads(B[20:20+n]);b=B[28+n:]
    ty={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'};nc={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    def ac(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c=nc[a['type']];t=np.dtype(ty[a['componentType']])
        o=v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride',0) or t.itemsize*c
        r=np.lib.stride_tricks.as_strided(np.frombuffer(b,'u1',a['count']*s-(s-t.itemsize*c),o),(a['count'],t.itemsize*c),(s,1)) if a['count'] else np.zeros((0,t.itemsize*c),'u1')
        x=np.frombuffer(r.tobytes(),t).reshape(-1,c)
        return x/np.iinfo(t).max if a.get('normalized') else x
    out=[]
    for q in j['nodes']:
        if 'mesh' in q:
            for p_ in j['meshes'][q['mesh']]['primitives']:
                d={k:ac(v) for k,v in p_['attributes'].items()};out.append((q.get('name'),d['POSITION'].astype(float)+np.array(q.get('translation',[0,0,0])),ac(p_['indices']).reshape(-1,3).astype(int),d,q))
    return out
def stream(b):
    d=J(b+'fuente_visor/dsF.json');B0=gzip.open(b+'fuente_visor/streamF.gz').read()
    for m in d['meta']:
        z,D,lod,X,Q,o,A,k=m[:8];q=np.frombuffer(B0,'<u2',X*3,k).reshape(-1,3);uv=np.frombuffer(B0,'<u2',X*2,k+6*X).reshape(-1,2);c=np.frombuffer(B0,'u1',X*3,k+10*X).reshape(-1,3)
        I=np.frombuffer(B0,'<u2' if X<65536 else '<u4',Q,(k+13*X+3)&-4).astype(int).reshape(-1,3)
        yield dict(z=z,s=D,lod=lod,p=np.array(o)+q*np.array(A)/65535,uv=uv,c=c,I=I)
def alt(P,I,pts):
    # altura de la superficie más alta en cada punto (x,z)
    from collections import defaultdict
    T=P[I];lo=np.floor(T[:,:,[0,2]].min(1)/10).astype(int);hi=np.floor(T[:,:,[0,2]].max(1)/10).astype(int);g=defaultdict(list)
    for t in range(len(T)):
        for a in range(lo[t,0],hi[t,0]+1):
            for b in range(lo[t,1],hi[t,1]+1): g[a,b].append(t)
    r=np.full(len(pts),np.nan)
    for n,(x,z) in enumerate(pts):
        L=g.get((int(np.floor(x/10)),int(np.floor(z/10))))
        if not L: continue
        V=T[L];a,b,c=V[:,0],V[:,1],V[:,2];D=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2]);ok=abs(D)>1e-9;D=np.where(ok,D,1)
        u=((b[:,2]-c[:,2])*(x-c[:,0])+(c[:,0]-b[:,0])*(z-c[:,2]))/D;v=((c[:,2]-a[:,2])*(x-c[:,0])+(a[:,0]-c[:,0])*(z-c[:,2]))/D;w=1-u-v
        k=ok&(u>-1e-4)&(v>-1e-4)&(w>-1e-4)
        if k.any(): r[n]=(u*a[:,1]+v*b[:,1]+w*c[:,1])[k].max()
    return r
