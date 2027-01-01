# Plantas de edificios, manzanas, veredas y árboles sin la Intendencia: alturas e infrarrojo de la IDE + parcelario de Catastro + calles de OSM
import numpy as np,json,pickle,time
from scipy import ndimage as nd
from rasterio import features
from affine import Affine
from shapely.geometry import shape,mapping,Polygon,Point,LineString,MultiPolygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
T0=time.time();G=np.load('grilla.npz');x0,y1,q=float(G['x0']),float(G['y1']),float(G['q']);Z,Z2=pickle.load(open('zona.pkl','rb'));af=Affine(q,0,x0,0,-q,y1)
T=G['T'];bad=np.isnan(T[::5,::5]);ii=nd.distance_transform_edt(bad,return_distances=False,return_indices=True);t5=T[::5,::5][tuple(ii)];k_=np.isnan(T);T=np.where(k_,np.kron(t5,np.ones((5,5),'f4'))[:T.shape[0],:T.shape[1]],T).astype('f4');del k_
H=np.nan_to_num(G['S']-T).astype('f4');del T;H=nd.median_filter(H,3)
c_=G['C'];ND=(c_[3].astype('f4')-c_[0])/(c_[3].astype('f4')+c_[0]+1);del c_;ND=nd.uniform_filter(ND,5)
m1=nd.uniform_filter(H,7);rs=nd.uniform_filter(H*H,7);rs-=m1*m1;del m1;rs=nd.uniform_filter((rs>.55**2).astype('f4'),15)
UMB=float(__import__('os').environ.get('UMB','.10'));veg=(ND>UMB)&(H>1.2);veg|=(ND>UMB*.55)&(rs>.75)&(H>1.5);veg=nd.binary_opening(veg,iterations=2)
ed=(H>2.1)&~veg;del ND,rs;ed=nd.binary_opening(ed,iterations=3);ed=nd.binary_closing(ed,iterations=4)
parc=[]
for f in json.load(open('parcelas.json'))['features']:
    g=shape(f['geometry']).buffer(0)
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.geom_type=='Polygon' and p.area>12:parc.append((int(f['properties']['PADRON']),f['properties']['REGIMEN'],p))
def regular(p,ref):
    """saca dientes de píxel y endereza según el lado mayor de la parcela"""
    c=np.array(ref.minimum_rotated_rectangle.exterior.coords);d=np.hypot(*np.diff(c,axis=0).T);k=int(d.argmax());an=np.arctan2(*(c[k+1]-c[k])[::-1])
    from shapely import affinity as A
    r=A.rotate(p,-an,origin=(0,0),use_radians=True).simplify(.45).buffer(.8,join_style=2).buffer(-1.5,join_style=2).buffer(.7,join_style=2)
    for s in (r.geoms if hasattr(r,'geoms') else [r]):
        if s.geom_type!='Polygon' or s.area<9:continue
        P=np.array(s.exterior.coords)[:-1];n=len(P)
        # cada lado casi paralelo a los ejes de la parcela se alinea
        if n>=4:
            for _ in range(2):
                for i in range(n):
                    a,b=P[i],P[(i+1)%n];dx,dy=abs(b-a)
                    if dx>.01 and dy/dx<.2:m=(a[1]+b[1])/2;P[i,1]=P[(i+1)%n,1]=m
                    elif dy>.01 and dx/dy<.2:m=(a[0]+b[0])/2;P[i,0]=P[(i+1)%n,0]=m
        s=Polygon(P).buffer(0).simplify(.2)
        for t in (s.geoms if hasattr(s,'geoms') else [s]):
            if t.geom_type=='Polygon' and t.area>9:yield A.rotate(Polygon(t.exterior),an,origin=(0,0),use_radians=True)
SI=[]
for pad,reg,p in parc:
    if not p.intersects(Z2.buffer(150)):continue
    a,b,c,d=p.bounds;i0,i1=max(0,int((y1-d)/q)-2),min(H.shape[0],int((y1-b)/q)+3);j0,j1=max(0,int((a-x0)/q)-2),min(H.shape[1],int((c-x0)/q)+3)
    if i1-i0<4 or j1-j0<4:continue
    t=Affine(q,0,x0+j0*q,0,-q,y1-i0*q);ins=features.rasterize([(p.buffer(.15),1)],(i1-i0,j1-j0),transform=t).astype(bool);m=ed[i0:i1,j0:j1]&ins;ar=ins.sum()*q*q
    if m.sum()*q*q<10:continue
    if p.area<1200 and m.sum()*q*q>.93*ar:SI.append((pad,p.simplify(.1)));continue
    for g,v in features.shapes(m.astype('u1'),m,transform=t):
        g=Polygon(shape(g).exterior)
        if g.area<10:continue
        for r in regular(g,p if p.area<4000 else g):
            r=r.intersection(p.buffer(.1))
            for s in (r.geoms if hasattr(r,'geoms') else [r]):
                if s.geom_type=='Polygon' and s.area>9:SI.append((pad,Polygon(s.exterior)))
print('plantas',len(SI),'dentro',sum(Z.contains(p.representative_point()) for _,p in SI),round(time.time()-T0))
# control contra siluetas de la Intendencia en la esquina que ya estaba bajada (sudeste)
IM=[shape(f['geometry']).buffer(0) for f in json.load(open('/home/claude/datos/poc/cb_v_sig_siluetas_mvd.json'))['features'] if f['geometry']];K=box(577990,6137640,578185,6138070);A=unary_union([g for g in IM if g.intersects(K)]).intersection(K);B=unary_union([p for _,p in SI if p.intersects(K)]).intersection(K)
print('control: IMM',round(A.area),'m2, derivado',round(B.area),'coinciden',round(A.intersection(B).area),'IoU',round(A.intersection(B).area/A.union(B).area,3),'falta',round(A.difference(B).area/A.area,3),'sobra',round(B.difference(A).area/B.area,3))
# árboles: máximos suaves de la copa
hv=np.where(veg,H,0);hs=nd.gaussian_filter(hv,4);arb=[]
mx=(hs==nd.maximum_filter(hs,size=19))&(hs>2.4)
for i,j in zip(*np.where(mx)):
    r=0;
    for k in range(3,40):
        if veg[max(0,i-k):i+k+1:max(1,k),max(0,j-k):j+k+1:max(1,k)].mean()<.7:break
        r=k*q
    h=float(H[max(0,i-4):i+5,max(0,j-4):j+5].max())
    if h<32:arb.append((x0+(j+.5)*q,y1-(i+.5)*q,h,max(1.2,r)))
ti=STRtree([p for _,p in SI]);arb=[a for a in arb if not len(ti.query(Point(a[:2]),predicate='within'))]
print('árboles',len(arb),'dentro',sum(Z.contains(Point(a[:2])) for a in arb),round(time.time()-T0))
pickle.dump(dict(sil=SI,arb=arb,parc=parc),open('deriva.pkl','wb'));np.savez_compressed('mascaras.npz',veg=veg,ed=ed)
from PIL import Image,ImageDraw
k=3;im=Image.fromarray(np.moveaxis(G['C'][:3,::k,::k],0,-1)).convert('RGB');dr=ImageDraw.Draw(im,'RGBA');px=lambda c:[((x-x0)/q/k,(y1-y)/q/k) for x,y in c]
for _,p in SI:dr.polygon(px(p.exterior.coords),fill=(255,60,60,60),outline=(255,60,60,255))
for a in arb:X,Y=px([a[:2]])[0];R=max(2,a[3]/q/k);dr.ellipse((X-R,Y-R,X+R,Y+R),outline=(60,255,90,255))
for g in IM:
    if g.intersects(K) and g.geom_type=='Polygon':dr.line(px(g.exterior.coords),fill=(255,240,0,255))
im.save('/tmp/der.png');print(im.size)
