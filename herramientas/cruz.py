import numpy as np,json,base64,io,subprocess,os
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import grey_dilation
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
CI=np.array([0,232,255.]);AM=np.array([255,226,20.]);M='/home/claude/mvd/'
def guarda(im,q,z=None):
    im=Image.fromarray(im.astype('u1'))
    if z:im=im.resize((z,z),Image.LANCZOS)
    f=io.BytesIO();im.save(f,'WEBP',quality=q,method=6);return 'data:image/webp;base64,'+base64.b64encode(f.getvalue()).decode()
masc={}
for n in('ambu','ambuL'):
    d=np.load(f'cruz/{n}.npz');X,C=d['X'],d['C'];T=np.asarray(Image.open(f'cruz/{n}_c.png').convert('RGB')).astype(float);x,y,z,nx,ny,nz=np.moveaxis(X,-1,0);W=np.zeros(T.shape[:2]);Y=W.copy()
    for reg,u,v,Hx,Hy,a in((C&(abs(nz)>.45)&(x>40)&(abs(z)>20),x-56.8,y+.4,11.8,11.2,4.3),(C&(ny>.45)&(x<-68)&(abs(z)<11)&(y>-25),z+.1,x+79.7,8.6,8,2.9)):
        m=.55;cr=((abs(u)<Hx+m)&(abs(v)<a+m))|((abs(u)<a+m)&(abs(v)<Hy+m));lat=Hx>10;cr&=((y>-10.8)&((y>-6.6)|(abs(u)<4.05))) if lat else (x>-86.7);W=np.maximum(W,(reg&cr)*S(18,60,T[...,0]-T[...,1:].max(-1)))
        s=a*.4;cx=Hx-a*.75;cy=Hy-a*.75;sq=((abs(abs(u)-cx)<s)&(abs(v)<s))|((abs(u)<s)&(abs(abs(v)-cy)<s));pass  # cruz lisa, sin cuadrados
    ala=C&(ny>.3)&(x>-76)&(x<-70.5)&(abs(z)>3)&(abs(z)<8)&(W<.5);wa=(ala*S(15,50,T[...,0]-T[...,1:].max(-1)))[...,None];T=T*(1-wa)+np.array([172,168,163.])*wa
    br=np.clip(T[...,0]/165,.25,1.12)[...,None];new=np.where((Y>.5)[...,None],AM,CI)*br;T=T*(1-W[...,None])+np.clip(new,0,255)*W[...,None];Image.fromarray(T.round().astype('u1')).save(f'chk/mod/{n}_c.png');masc[n]=(W,Y);print(n,'texels',int((W>.5).sum()),int((Y>.5).sum()))
d=np.load('cruz/p_reloj.npz');X,C=d['X'],d['C'];T=np.asarray(Image.open('cruz/p_reloj_c.png').convert('RGB')).astype(float);P=X[...,:3];W=np.zeros(T.shape[:2]);r,g,b=np.moveaxis(T,-1,0);sem=C&(r>125)&(g<r*.52)&(b<r*.48)&(r-g>70)
for c,R,N in(((-16.2,46.7,4.3),5.5,(-.6,.2,.6)),((20.1,47.6,-18.3),5.5,(.8,.2,-.5)),((-31.3,-19.6,18.9),5.5,(-.8,.4,.5)),((29.7,8.5,-16.9),5,(.7,.5,-.4)),((27,4.6,6.8),4,(.6,.5,.6))):
    q=C&(np.linalg.norm(P-np.array(c),axis=-1)<R)&(X[...,3:]@np.array(N)>.2);t=cKDTree(P[q&sem]);k=np.zeros_like(q);k[q]=t.query(P[q])[0]<.6;W=np.maximum(W,k*S(35,75,r-g)*S(95,125,r))
br=np.clip(r/190,.3,1.1)[...,None];T=T*(1-W[...,None])+np.clip(CI*br,0,255)*W[...,None];Image.fromarray(T.round().astype('u1')).save('chk/mod/p_reloj_c.png');E=np.asarray(Image.open('cruz/p_reloj_ex.png').convert('RGB')).astype(float);Image.fromarray(np.clip(E+CI*W[...,None]*.5,0,255).astype('u1')).save('chk/mod/p_reloj_ex.png');print('sanadora',int((W>.5).sum()))
J0={f:json.load(open(M+'mod/'+f+'.json')) for f in('ambu','ambu_1')}
subprocess.run(['node','pack.mjs','ambu','ambuL'],check=True);subprocess.run(['node','packp2.mjs'],check=True)
for n,f,s in(('ambu','ambu',''),('ambuL','ambu_1','1')):
    J=json.load(open(M+f'mod/{f}.json'));J['t']={k:'data:image/webp;base64,'+base64.b64encode(open(f'{M}mod/ambu_{k}{s}.webp','rb').read()).decode() for k in 'cno'}
    W,Y=masc[n];e=np.asarray(Image.open(f'chk/mod/{n}_e.png').convert('RGB')).astype(float);R=e.shape[0];k=W.shape[0]//R;w=W.reshape(R,k,R,k).mean((1,3));y=Y.reshape(R,k,R,k).mean((1,3));tin=np.array([0,190,215.])*(1-y[...,None])+np.array([235,190,10.])*y[...,None];q=(grey_dilation(w,3)>.02);e=np.where(q[...,None],tin*np.clip(w,0,1)[...,None],e);J['t']['e']=guarda(np.clip(e,0,255),86,512 if s else None);json.dump(J,open(M+f'mod/{f}.json','w'),separators=(',',':'))
    for k in 'cnoe':os.replace(f'{M}mod/ambu_{k}{s}.webp',f'mod_src/ambu_{k}{s}.webp')
