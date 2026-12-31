# Lleva los edificios importantes del modelo de Fernando al formato del juego: malla fina, malla liviana, muros de choque y atlas de carteles.
import pickle,io,base64,collections,numpy as np,fast_simplification as fs
from base import *;from viaducto import piezas,VIA
from scipy import ndimage as nd;from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
from rasterio import features;from affine import Affine;from PIL import Image
from shapely.geometry import shape
Z=pickle.load(open('zip.pkl','rb'));SU=pickle.load(open('suelo.pkl','rb'));FL=SU['FL'];gX,gZ,gNX,gNZ=SU['g']
def suelo(x,z):
    u=np.clip((np.asarray(x)-gX)/4,0,gNX-1.001);v=np.clip((np.asarray(z)-gZ)/4,0,gNZ-1.001);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j
    return (FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b
# carteles
usa=sorted({p['map'] for v in Z['G'].values() for p in v if p['map'] is not None}-{0,1,9});S=2048;A=Image.new('RGB',(S,S));UV={};gr=[];x=0
def im(t):return Image.open(io.BytesIO(base64.b64decode(Z['tex'][t]['u'].split(',')[1]))).convert('RGB')
for t in usa:
    a=im(t)
    if a.size[1]>a.size[0]:a=a.resize((256,512));A.paste(a,(x,0));UV[t]=(x,0,256,512);x+=256
    else:gr.append((t,a))
i=j=0
for t,a in gr:
    w,h=256,64;y=512+j*h
    if y+h>S:raise SystemExit('no entran')
    A.paste(a.resize((w,h),Image.LANCZOS),(i*w,y));UV[t]=(i*w,y,w,h);i+=1
    if i==8:i=0;j+=1
A.save('carteles.png');print('carteles',len(UV))
# grupos
N=[];CA=[];ras={};MU=[];VIAD=[]
def normales(p):n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);return n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
def limpio(p,c):
    ar=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);k=ar>2e-4;return p[k],c[k]
def comp(p):
    q=np.round(p.reshape(-1,3)*100).astype(np.int64);_,iv=np.unique(q,axis=0,return_inverse=True);iv=iv.ravel().reshape(-1,3);n=iv.max()+1;g=coo_matrix((np.ones(len(iv)*2),(np.r_[iv[:,0],iv[:,1]],np.r_[iv[:,1],iv[:,2]])),(n,n));_,L=connected_components(g,False);return L[iv[:,0]]
def liviana(p,c):
    # saca lo chico y reduce el resto, color por color
    L=comp(p);m=L.max()+1;lo=np.full((m,3),1e9);hi=-lo
    for k in range(3):np.minimum.at(lo,L,p[:,k]);np.maximum.at(hi,L,p[:,k])
    d=np.linalg.norm(hi-lo,axis=1);k=d[L]>(3.2 if len(p)>8000 else 2.2);p,c=p[k],c[k]
    # sólo se simplifican piezas densas y curvas; las paredes planas quedan enteras
    if not len(p):return p,c
    L=comp(p);n=np.bincount(L);P=[p[n[L]<=140]];C=[c[n[L]<=140]]
    for q in np.nonzero(n>140)[0]:
        a=p[L==q];cc=c[L==q].mean((0,1));v,f=np.unique(np.round(a.reshape(-1,3),3),axis=0,return_inverse=True)
        try:v,f=fs.simplify(v.astype('f4'),f.reshape(-1,3).astype('i4'),.6);a=v[f]
        except Exception:pass
        P.append(a);C.append(np.tile(cc,(len(a),3,1)))
    return np.concatenate(P),np.concatenate(C)
def sale(k,L,cat):
    p=np.concatenate([q['p'] for q in L]);c=np.concatenate([q['c'] for q in L])
    p,c=limpio(p,c)
    if not len(p):return
    # por sector de 130 x 170 m
    ce=p.mean(1);sx=(ce[:,0]//130).astype(int);sz=(ce[:,2]//170).astype(int)
    if len(p)<20000 and cat!='via':sx[:]=int(np.median(sx));sz[:]=int(np.median(sz))
    for a,b in {(int(u),int(v)) for u,v in zip(sx,sz)}:
        q=(sx==a)&(sz==b);N.append((k,a,b,0,p[q],c[q]));pl,cl=liviana(p[q],c[q]) if cat!='via' else (p[q],c[q]);N.append((k,a,b,1,pl,cl))
def cart(L):
    for q in L:
        x,y,w,h=UV[q['map']];u=q['u'].copy();u=np.stack([(x+1+np.clip(u[...,0],0,1)*(w-2))/S,(y+1+(1-np.clip(u[...,1],0,1))*(h-2))/S],-1);CA.append((q['p'],u))
RS=.5;rx,rz=-1400,-2400;RN=(int(3400/RS),int(3900/RS));TOP=np.full((RN[1],RN[0]),-99.,'f4');TR=Affine(RS,0,rx,0,RS,rz)
def raster_(p,v,fn=np.maximum):
    o=np.argsort(v);sh=[(Polygon(t[:,[0,2]]),float(h)) for t,h in zip(p[o],v[o]) if abs((t[1,0]-t[0,0])*(t[2,2]-t[0,2])-(t[2,0]-t[0,0])*(t[1,2]-t[0,2]))>.02]
    return sh
SAC=[]
def postes(LV): # las columnas de alumbrado del tablero llegarían a la pista: se sacan (el borde encendido las reemplaza)
    V=pickle.load(open('viaducto.pkl','rb'));vy=np.array([v[2] for v in V]);R=[];m=0
    for q in LV:
        L=comp(q['p']);t=np.full(L.max()+1,-1e9);np.maximum.at(t,L,q['p'][...,1].max(1));c=np.zeros((len(t),2));n=np.bincount(L)
        for k in(0,1):c[:,k]=np.bincount(L,q['p'][...,(0,2)[k]].mean(1))/n
        d=np.array([np.interp(VIA.project(Point(*k)),np.arange(len(vy))*6.,vy) for k in c]);ok=(t<d+4.)[L];m+=(~ok).sum();R.append(dict(p=q['p'][ok],c=q['c'][ok]))
    print('columnas del viaducto quitadas, tri',m);return [r for r in R if len(r['p'])]
for k,L in Z['G'].items():
    if k<0:
        V=piezas(L);idv={id(p) for p,_ in V};LV=[dict(p=p['p'][m],c=p['c'][m]) for p,m in V if p['map'] is None];cart([dict(p=p['p'][m],u=p['u'][m],map=p['map']) for p,m in V if p['map'] in UV]);LV=postes(LV);sale(-1,LV,'via');VT=np.concatenate([q['p'] for q in LV]);resto=[]
        for p in L:
            if id(p) in idv:continue
            d=np.ptp(p['p'].reshape(-1,3),axis=0)
            if p['map'] in UV:cart([p]);continue
            if max(d[0],d[2])>55 or p['op']<.9 or p['map'] is not None or abs(p['c'].reshape(-1,3).mean(0)-[52,70,71]).max()<3:continue
            m=p['p'].reshape(-1,3).mean(0)
            if any(LineString(b['l']).distance(Point(m[0],m[2]))<22 for b in SU['pue']):continue # el puente ya trae su baranda
            resto.append(p)
        cel=collections.defaultdict(list)
        for p in resto:m=p['p'].reshape(-1,3).mean(0);cel[int(m[0]//130),int(m[2]//170)].append(p)
        for c_,l in cel.items():sale(-2,l,'suelto')
        print('sueltas usadas',len(resto),'viaducto',len(VT));continue
    cart([p for p in L if p['map'] in UV]);l=[p for p in L if p['map'] is None or p['map']==9]
    # los vidrios de otras texturas y las superficies transparentes van con su color plano
    l=[p for p in l if p['op']>.2]
    if l:sale(k,l,'hito')
    if not l:continue
    p=np.concatenate([q['p'] for q in l]);g=suelo(p[...,0],p[...,2]);r=p[...,1]-g;x0,z0=p[...,0].min(),p[...,2].min();x1,z1=p[...,0].max(),p[...,2].max()
    if x1-x0>420 or z1-z0>420:print('grupo ancho',k,round(x1-x0),round(z1-z0))
    i0=max(0,int((x0-rx)/RS)-1);j0=max(0,int((z0-rz)/RS)-1);W_=int((x1-x0)/RS)+4;H_=int((z1-z0)/RS)+4;T=Affine(RS,0,rx+i0*RS,0,RS,rz+j0*RS)
    alto=r.max(1);sh=[]
    for t,h,m in zip(p,alto,r.min(1)):
        if h<1.1:continue
        q=t[:,[0,2]];pg=Polygon(q);pg=pg if pg.area>.02 else LineString([q[np.argmin(q@[1,.01])],q[np.argmax(q@[1,.01])]]) if np.ptp(q,0).max()>.05 else None
        if pg is not None:sh.append((pg,float(h),float(m)))
    if not sh:continue
    sh.sort(key=lambda s:s[1]);R=features.rasterize([(a,h) for a,h,m in sh],(H_,W_),transform=T,all_touched=True,dtype='float32');b=[(a,1) for a,h,m in sh if m<1.0 and h>1.3];B_=features.rasterize(b,(H_,W_),transform=T,all_touched=True,dtype='uint8') if b else np.zeros((H_,W_),'uint8')
    s0,s1=slice(j0,j0+H_),slice(i0,i0+W_);sub=TOP[s0,s1];sub[...]=np.maximum(sub,R[:sub.shape[0],:sub.shape[1]])
    # huecos cerrados de menos de 900 m2 bajo techo cuentan como macizos
    ce=nd.binary_closing(np.pad(B_,2),iterations=1)[2:-2,2:-2]|(B_>0);L_,n=nd.label(~ce);ok=ce.copy()
    if n:
        ar=nd.sum(np.ones_like(L_),L_,range(1,n+1));tc=nd.mean(R>1.8,L_,range(1,n+1));bo=set(np.unique(np.r_[L_[0],L_[-1],L_[:,0],L_[:,-1]]))
        for q in range(1,n+1):
            if q not in bo and ar[q-1]*RS*RS<2500 and tc[q-1]>.6:ok|=L_==q
    ok=nd.binary_opening(ok,iterations=0) if 0 else ok
    for s,v in features.shapes(ok.astype('uint8'),ok,transform=T):
        g_=shape(s)
        if g_.area<1.5:continue
        g_=g_.simplify(.45)
        for h_ in polis_(g_) if 0 else [g_]:
            if h_.geom_type!='Polygon' or h_.is_empty:continue
            c_=h_.representative_point();m=features.rasterize([(h_,1)],(H_,W_),transform=T)>0;al=float(np.percentile(R[m],90)) if m.any() else 3.;y=float(suelo(c_.x,c_.y))
            # con hueco interior (tribunas): se parte para que quede transitable por dentro
            if h_.interiors and sum(Polygon(i_).area for i_ in h_.interiors)>30:
                bx=h_.bounds;st=12
                for a in np.arange(bx[0],bx[2],st):
                    for b_ in np.arange(bx[1],bx[3],st):
                        t=h_.intersection(box(a,b_,a+st,b_+st))
                        for u in (t.geoms if hasattr(t,'geoms') else [t]):
                            if u.geom_type=='Polygon' and u.area>1.2:MU.append((y-1,y+al,list(Polygon(u.exterior).simplify(.3).exterior.coords[:-1])))
            else:MU.append((y-1,y+al,list(h_.exterior.coords[:-1])))
# pilas y estribos del viaducto: donde la estructura llega al suelo
r=VT[...,1]-suelo(VT[...,0],VT[...,2]);sh=[]
for t,h,m in zip(VT,r.max(1),r.min(1)):
    if m<1 and h>1.6:
        q=t[:,[0,2]];g_=MultiPoint(q).convex_hull if 0 else Polygon(q).buffer(.15);sh.append(g_ if g_.area>.05 else LineString(q).buffer(.2))
U=unary_union(sh);nv=0
for g_ in (U.geoms if hasattr(U,'geoms') else [U]):
    if g_.area<.6:continue
    c_=g_.representative_point();d=VIA.interpolate(VIA.project(c_));y=float(suelo(c_.x,c_.y));H=float(VT[np.argmin(np.hypot(VT[:,0,0]-c_.x,VT[:,0,2]-c_.y)),:,1].max());g_=Polygon(g_.exterior).simplify(.3);bx=g_.bounds
    if max(bx[2]-bx[0],bx[3]-bx[1])>14:
        for a in np.arange(bx[0],bx[2],10):
            for b_ in np.arange(bx[1],bx[3],10):
                t=g_.intersection(box(a,b_,a+10,b_+10))
                for u in (t.geoms if hasattr(t,'geoms') else [t]):
                    if u.geom_type=='Polygon' and u.area>.6:MU.append((y-1,max(y+2,H),list(u.exterior.coords[:-1])));nv+=1
    else:MU.append((y-1,max(y+2,H),list(g_.exterior.coords[:-1])));nv+=1
# siluetas comunes tapadas por un edificio del modelo
RE=set(json.load(open(ZIP+'reemplazos.json')));AL=pickle.load(open('alturas.pkl','rb'));Q=set()
for g,p,su,sm,cu,det in AL:
    if not det:continue
    x0,z0,x1,z1=p.bounds;i0,j0=int((x0-rx)/RS),int((z0-rz)/RS);w,h=int((x1-x0)/RS)+2,int((z1-z0)/RS)+2
    if i0<0 or j0<0:continue
    m=features.rasterize([(p,1)],(h,w),transform=Affine(RS,0,rx+i0*RS,0,RS,rz+j0*RS))>0;s=TOP[j0:j0+h,i0:i0+w];m=m[:s.shape[0],:s.shape[1]]
    if m.any() and (s[m]>2).mean()>.35 or g in RE:Q.add(g)
t0=sum(len(n[4]) for n in N if n[3]==0);t1=sum(len(n[4]) for n in N if n[3]==1);print('mallas',len(N),'tri fino',t0,'liviano',t1,'muros',len(MU),'viaducto',nv,'siluetas quitadas',len(Q),'carteles tri',sum(len(c[0]) for c in CA))
pickle.dump(dict(N=N,CA=CA,MU=MU,Q=Q,TOP=TOP,ras=(RS,rx,rz)),open('hitos.pkl','wb'))
