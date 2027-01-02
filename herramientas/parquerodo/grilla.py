# Mosaico a 20 cm: superficie, terreno y vegetación (NDVI) de la zona
import rasterio,numpy as np,glob,pickle,time
Z,Z2=pickle.load(open('zona.pkl','rb'));b=Z2.buffer(60).bounds;q=.25;x0,y1=np.floor(b[0]),np.ceil(b[3]);nx,ny=int((b[2]-x0)/q),int((y1-b[1])/q)
def mos(pat,paso,ban,tipo):
    A=np.full((len(ban),ny,nx),np.nan if tipo=='f4' else 0,tipo);H=np.zeros((ny,nx),bool)
    ex=x0+q*(np.arange(nx)+.5);no=y1-q*(np.arange(ny)+.5)
    for f in sorted(glob.glob(pat)):
        d=rasterio.open(f);j=np.floor((ex-d.bounds.left)/d.res[0]).astype(int);i=np.floor((d.bounds.top-no)/d.res[1]).astype(int);kj=np.where((j>=0)&(j<d.width))[0];ki=np.where((i>=0)&(i<d.height))[0]
        if not len(kj) or not len(ki):continue
        ia,ib,ja,jb=i[ki].min(),i[ki].max()+1,j[kj].min(),j[kj].max()+1;t=time.time()
        for k,n in enumerate(ban):
            a=d.read(n,window=((ia,ib),(ja,jb)))[np.ix_(i[ki]-ia,j[kj]-ja)];s=np.ix_(ki,kj);o=A[k][s];va=(a>-100)&(a<1000) if tipo=='f4' else d.read(1,window=((ia,ib),(ja,jb)))[np.ix_(i[ki]-ia,j[kj]-ja)]>0
            m=va&(np.isnan(o) if tipo=='f4' else o==0);o[m]=a[m];A[k][s]=o
        print(f,round(time.time()-t))
    return A
S=mos('*_MDS_*.tif',1,[1],'f4')[0];T=mos('*_MDT_*.tif',1,[1],'f4')[0];C=mos('*_RGBI_*.tif',1,[1,2,3,4],'u1')
print('huecos MDS %.3f MDT %.3f RGBI %.3f'%(np.isnan(S).mean(),np.isnan(T).mean(),(C[0]==0).mean()));np.savez('grilla.npz',S=S,T=T,C=C,x0=x0,y1=y1,q=q)
np.savez('alt40.npz',S=S[::2,::2],T=T[::2,::2],x0=x0,y1=y1,q=q*2)
from PIL import Image
k=6;h=np.nan_to_num(S-T)[::k,::k];n=(C[3].astype(float)-C[0])/(C[3].astype(float)+C[0]+1);im=np.zeros(h.shape+(3,),'u1');g=(h/30).clip(0,1)**.6*255;v=n[::k,::k]>.12;im[...,0]=np.where(v,20,g);im[...,1]=np.where(v,60+g*.7,g);im[...,2]=np.where(v,30,g);Image.fromarray(im).save('/tmp/h.png');Image.fromarray(np.moveaxis(C[:3,::k,::k],0,-1)).save('/tmp/c.png');print(im.shape,np.percentile(n[::20,::20],[5,25,50,75,95]).round(2))
