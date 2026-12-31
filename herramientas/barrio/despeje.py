# Busca geometría que invada la pista: compara el eje dibujado con todos los triángulos del paquete
import sys,json,gzip,base64,re,numpy as np
MAPA=sys.argv[1] if len(sys.argv)>1 else 'cv';LAT=float(sys.argv[2]) if len(sys.argv)>2 else 13.2 # mapa y medio ancho libre en unidades de juego
from scipy.spatial import cKDTree
B0='/home/claude/mvd2127/';R=np.array(json.loads(re.search(r'RUTA = (\[\[.*?\]\]);',open(B0+'js/'+MAPA+'.js').read()).group(1)))
C=np.concatenate([R,R[:1]]);S=np.concatenate([a+(b-a)*np.linspace(0,1,8,False)[:,None] for a,b in zip(C,C[1:])]);t=np.roll(S,-2,0)-np.roll(S,2,0);r=np.stack([-t[:,2],t[:,0]],1);r/=np.linalg.norm(r,axis=1)[:,None];K=cKDTree(S[:,[0,2]])
import glob;un=lambda z:(z>>1)^-(z&1);tot=0
for F in sorted(glob.glob(B0+'mapa/'+MAPA+'.json')+glob.glob(B0+'mapa/'+MAPA+'_*.json')):
  J=json.load(open(F));B=np.frombuffer(gzip.decompress(base64.b64decode(J['b'])),'u1');k=0
  for zo,cl,lo,n,m,o,A,uv in J['meta']:
      def lee(c):
          global k
          a=B[k:k+n*c].astype(np.int64)|(B[k+n*c:k+2*n*c].astype(np.int64)<<8);k+=2*n*c;return (np.cumsum(un(a.reshape(c,n)),1)&65535).T
      q=lee(3)
      if uv:lee(2)
      k+=3*n;z=B[k:k+m].astype(np.int64)|(B[k+m:k+2*m].astype(np.int64)<<8)|(B[k+2*m:k+3*m].astype(np.int64)<<16);k+=3*m;T=(np.array(o)+q*np.array(A)/65535)[np.cumsum(un(z)).reshape(-1,3)]
      W=np.array([[i,j,6-i-j] for i in range(7) for j in range(7-i)])/6.;P=np.einsum('wk,tkc->twc',W,T).reshape(-1,3);d,i=K.query(P[:,[0,2]]);lat=abs(((P[:,[0,2]]-S[i][:,[0,2]])*r[i]).sum(1));dy=P[:,1]-S[i][:,1];f=(d<14.5)&(((lat<LAT)&(dy>-.4)&(dy<8))|((lat<8)&(dy>-2.7)&(dy<=-.4)))
      if f.any():
          g=np.where(f)[0];e=P[g[dy[g].argmax()]];tot+=len(np.unique(g//len(W)));print(zo,cl,lo,'tri',len(np.unique(g//len(W))),'dy max',dy[g].max().round(1),'lat',lat[g].min().round(1),'en',(e/1.3+[450,-21.2,-280]).round(0))
print('triangulos que invaden',tot)
