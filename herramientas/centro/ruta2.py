import numpy as np, json, cv2
from scipy.ndimage import gaussian_filter1d
E=1.3;HW=11;SEMI=(HW+3)/E+.4
H=np.load('H.npy');G=np.load('G.npy');X0,Z0=-700,-800
# None = a nivel de calle; número = vuela sobre azoteas
P=json.load(open('puntos.json')) if __name__=='__main__' else [p[:2] for p in json.load(open('puntos3.json'))]
def spline(P,closed=True,m=60):
    P=np.array(P,float);n=len(P);o=[]
    for i in range(n):
        a,b,c,d=[P[(i+k)%n] for k in(-1,0,1,2)]
        t0=0;t1=t0+np.linalg.norm(b-a)**.5;t2=t1+np.linalg.norm(c-b)**.5;t3=t2+np.linalg.norm(d-c)**.5
        t=np.linspace(t1,t2,m,endpoint=False)[:,None]
        A1=(t1-t)/(t1-t0)*a+(t-t0)/(t1-t0)*b;A2=(t2-t)/(t2-t1)*b+(t-t1)/(t2-t1)*c;A3=(t3-t)/(t3-t2)*c+(t-t2)/(t3-t2)*d
        B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2;B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3
        o.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
    q=np.concatenate(o);q=np.vstack([q,q[:1]]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];L=s[-1];N=round(L/2);u=np.arange(N)*L/N
    return np.c_[np.interp(u,s,q[:,0]),np.interp(u,s,q[:,1])],L
def g(a,q): return a[np.clip(np.round(q[:,1]-Z0).astype(int),0,a.shape[0]-1),np.clip(np.round(q[:,0]-X0).astype(int),0,a.shape[1]-1)]
Q,L=spline(P); N=len(Q); st=L/N
def per(a,k): return np.roll(a,k,0)
t=per(Q,-1)-per(Q,1);t/=np.linalg.norm(t,axis=1)[:,None];r=np.c_[-t[:,1],t[:,0]]
k=gaussian_filter1d(np.einsum('ij,ij->i',per(t,-1)-per(t,1),r)/(2*st),6,mode='wrap')/E
suelo=gaussian_filter1d(np.nan_to_num(g(G,Q),nan=0),10,mode='wrap')
D=np.arange(-SEMI,SEMI+.1,.5); Hm=np.stack([g(H,Q+r*d) for d in D],1); mx=Hm.max(1)
if __name__=='__main__':
    print('L juego',round(L*E),'N',N)
    for i in range(0,N,12):
        # holgura lateral a la altura de calle+6
        def lado(s):
            for d in np.arange(0,40,.5):
                q=Q[i:i+1]+r[i:i+1]*d*s
                if g(H,q)[0]>suelo[i]+9: return d
            return 40
        print(i,Q[i].round().astype(int),'suelo',suelo[i].round(1),'max',mx[i].round(1),'izq/der',lado(-1),lado(1),'R',round(1/max(abs(k[i]),1e-4)))
    im=cv2.imread('mapa.png')
    for s in(-1,1): cv2.polylines(im,[np.round(Q+r*SEMI*s-[X0,Z0]).astype(np.int32)],True,(255,255,255),1)
    cv2.imwrite('ruta.png',im[200:950,350:2000])
