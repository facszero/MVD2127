# Lee la maqueta del ZIP "MODELO CENTRO": fuente_visor/dsF.json, fuente_visor/streamF.gz y centro_terreno_calles.glb
import numpy as np, json, struct, gzip, os
Z=os.environ.get('MODELO_CENTRO','/home/claude/zip/MODELO_CENTRO')
raw=json.load(open(Z+'/fuente_visor/dsF.json')); B0=gzip.open(Z+'/fuente_visor/streamF.gz').read()
def mallas():
    for b,D,lod,X,Q,o,A,k in raw['meta']:
        q=np.frombuffer(B0,'<u2',X*3,k).reshape(-1,3); uv=np.frombuffer(B0,'<u2',X*2,k+6*X).reshape(-1,2); c=np.frombuffer(B0,np.uint8,X*3,k+10*X).reshape(-1,3)
        I=np.frombuffer(B0,'<u2' if X<65536 else '<u4',Q,(k+13*X+3)&-4).astype(np.int64)
        yield dict(zona=b,k=D,lod=lod,o=np.array(o),A=np.array(A),q=q,uv=uv,c=c,I=I,p=np.array(o)+q*np.array(A)/65535)
def glb():
    B=open(Z+'/centro_terreno_calles.glb','rb').read(); n=struct.unpack('<I',B[12:16])[0]; J=json.loads(B[20:20+n]); return J,B[28+n:]
