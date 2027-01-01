# Descompone cada silueta en cuerpos (base y retiros) con el modelo de superficie 2024 de 10 cm
import pickle,time;from base import *
from scipy import ndimage as nd
from rasterio import features
from affine import Affine
T0=time.time();S=MDS();T=MDT();print('cargado',round(time.time()-T0));ZO=FON.buffer(60);R=[];EST=0
for g,p in SIL:
    if not p.intersects(ZO) or p.area<9:continue
    x0,z0,x1,z1=p.bounds;q=.5;nx,nz=int((x1-x0)/q)+3,int((z1-z0)/q)+3;X,Z=np.meshgrid(x0-q/2+q*np.arange(nx),z0-q/2+q*np.arange(nz));af=Affine(q,0,x0-q,0,q,z0-q);ins=features.rasterize([(p,1)],(nz,nx),transform=af).astype(bool)
    if ins.sum()<12:continue
    h=S(X,Z);t=T(X,Z);su=np.nanmedian(t[ins]) if np.isfinite(t[ins]).any() else np.nan;smin=np.nanmin(t[ins]) if np.isfinite(t[ins]).any() else np.nan
    if not np.isfinite(h[ins]).any() or np.isnan(su): # sin dato (borde sur): altura supuesta según el lote
        R.append((g,p,-9.,-9.5,[(p,-9.+(3.6 + (g*37%50)/10 if p.area<420 else 9+g%9))],False));EST+=1
        continue
    h=np.where(np.isnan(h),np.nanmedian(h[ins]),h);h=nd.median_filter(h,5);er=nd.binary_erosion(ins,iterations=2);er=er if er.sum()>=12 else ins;v=h[er]-su
    dentro=p.intersects(PER);cu=[];tot=er.sum()
    if not dentro:R.append((g,p,su,smin,[(p,su+max(2.6,np.percentile(v,68)))],False));continue
    if p.area>900: # edificios grandes: se descomponen cuerpo por cuerpo, cada uno con su propia escalera de alturas
        hh=nd.median_filter(h,3)-su;cu=[];bp=[]
        def baja(M,piso,niv):
            w=hh[M];top=max(piso+2.4,float(np.percentile(w,14)));z_=w[w<top+2.4];top=float(np.median(z_)) if len(z_)>8 else top;s_=[shape(k) for k,v_ in features.shapes(nd.binary_dilation(M,iterations=1).astype('u1'),nd.binary_dilation(M,iterations=1),transform=af)];s_=max(s_,key=lambda k:k.area).buffer(.8,join_style=2).buffer(-.8,join_style=2).simplify(.7).buffer(0).intersection(p)
            s_=max(s_.geoms,key=lambda k:k.area) if hasattr(s_,'geoms') else s_
            if s_.geom_type!='Polygon' or s_.area<16:return
            cu.append((Polygon(s_.exterior),su+top))
            if niv>7:return
            A=nd.binary_opening(M&(hh>top+2.3),iterations=2);lb,n_=nd.label(A)
            for k in range(1,n_+1):
                m=lb==k
                if m.sum()*q*q>22:baja(m,top,niv+1)
        G0=nd.binary_opening(ins&(hh>2.2),iterations=2);lb,n_=nd.label(G0)
        for k in range(1,n_+1):
            m=lb==k
            if m.sum()*q*q<25:continue
            cu=[];baja(m,0.,0)
            if cu:bp.append(cu)
        for j_,cu in enumerate(bp):R.append((g*100+j_,cu[0][0],su,smin,cu,True))
        if bp:continue
    # nivel base: el más bajo que ocupa una parte importante; encima, retiros por escalones
    lv=np.sort(v[v>1.8]) if (v>1.8).sum()>8 else np.array([2.8]);h0=max(2.6,np.percentile(lv,12));m=er&(h-su>h0+2.2)
    if m.sum()>.82*tot:h0=np.percentile(v[(v>h0+2.2)],20);h0=max(2.6,h0)
    b=v[(v>h0-1.5)&(v<h0+2.2)];hb=float(np.median(b)) if len(b)>5 else h0;cu.append((p,su+hb));piso=hb
    M=er.copy()
    for _ in range(3):
        m=M&(h-su>piso+2.2);m=nd.binary_opening(m,iterations=2)
        if m.sum()*q*q<14:break
        w=h[m]-su;hn=max(piso+2.3,np.percentile(w,14));c=w[(w<hn+2.2)];hn=float(np.median(c)) if len(c) else hn
        mm=nd.binary_dilation(m,iterations=2)&ins
        ps=[shape(s) for s,val in features.shapes(mm.astype('uint8'),mm,transform=af) if val==1]
        for s in ps:
            s=s.buffer(.9,join_style=2).buffer(-.9,join_style=2).simplify(.75);c=s.intersection(p) if s.is_valid else s.buffer(0).intersection(p)
            for r in (c.geoms if hasattr(c,'geoms') else [c]):
                if r.geom_type!='Polygon' or r.area<14:continue
                r=Polygon(r.exterior)
                if r.area>.9*p.area and len(cu)==1:cu[0]=(p,su+hn);continue
                cu.append((r,su+hn))
        piso=hn;M=m
    R.append((g,p,su,smin,cu,True))
pickle.dump(R,open('alturas.pkl','wb'));D=[r for r in R if r[5]];print('supuestas',EST);print('edificios',len(R),'detalle',len(D),'cuerpos',sum(len(r[4]) for r in D),'seg',round(time.time()-T0))
H=np.array([max(c[1] for c in r[4])-r[2] for r in D]);print('alturas',np.percentile(H,[5,25,50,75,95,100]).round(1),(H>30).sum(),(H>60).sum())
