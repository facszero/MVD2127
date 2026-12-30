# Costura norte: une Cerrito y Piedras con el Centro por Paysandú, Cerro Largo, Florida y Andes.
# Entrega el área EXT, sus ejes, la grilla de suelo (del paquete del Centro) y los edificios que se vuelven a vestir.
import os,json,gzip,base64
from fuentes import *
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from pyproj import Transformer
OUTJ=os.environ.get('SALIDA','/home/claude/mvd2127')
_o=J(CV+'fuente_visor/dsF.json')['orig'];_T=Transformer.from_crs(4326,32721,always_xy=True)
_l=lambda q:(lambda e,n:(e-_o['este_m'],_o['norte_m']-n))(*_T.transform(*q[:2]))
# ejes de calle de © OpenStreetMap contributors, en metros locales; los extremos coinciden con los de Ciudad Vieja
EJ=[('CERRO LARGO',[(-240,-436),(-88,-490)]),('PAYSANDU',[(-182,-352.5),(-91,-389),(-80.5,-410)]),('PAYSANDU',[(-80.5,-410),(-71,-416.5),(22,-424)]),('FLORIDA',[(-88,-490),(-80.5,-410)]),('FLORIDA',[(-80.5,-410),(-74,-311)]),('ANDES',[(22,-424),(30.5,-319)])]
AREA=Polygon([(-240,-436),(-88,-490),(-80.5,-416.5),(22,-424),(30.5,-319),(-74,-311),(-150,-300),(-200,-345)])
G0=(-272,-560,95,70) # x0, z0, columnas, filas cada 4 m
def triangulos(zona):
    C=json.load(open(OUTJ+'/mapa/centro.json'));B=np.frombuffer(gzip.decompress(base64.b64decode(C['b'])),'u1');k=0;un=lambda z:(z>>1)^-(z&1);R=[]
    for zo,cl,lo,n,m,oo,A,uv in C['meta']:
        def lee(c):
            nonlocal k
            a=B[k:k+n*c].astype(np.int64)|(B[k+n*c:k+2*n*c].astype(np.int64)<<8);k+=2*n*c;return (np.cumsum(un(a.reshape(c,n)),1)&65535).T
        q=lee(3)
        if uv:lee(2)
        k+=3*n;z=B[k:k+m].astype(np.int64)|(B[k+m:k+2*m].astype(np.int64)<<8)|(B[k+2*m:k+3*m].astype(np.int64)<<16);k+=3*m
        if zo==zona:R.append(((np.array(oo)+q*np.array(A)/65535)/1.3+np.array([450,-21.2,-280.]))[np.cumsum(un(z)).reshape(-1,3)])
    return np.concatenate(R)
if os.path.exists('/tmp/norte.npy'):FN=np.load('/tmp/norte.npy')
else:
    t=triangulos(3);t=t[(t[:,:,2].min(1)<-270)&(t[:,:,0].min(1)<120)];gx,gz=np.meshgrid(G0[0]+4*np.arange(G0[2]),G0[1]+4*np.arange(G0[3]));FN=alt(t.reshape(-1,3),np.arange(len(t)*3).reshape(-1,3),np.c_[gx.ravel(),gz.ravel()]).reshape(G0[3],G0[2])
    if np.isnan(FN).any():
        from scipy.ndimage import distance_transform_edt as dt
        i=dt(np.isnan(FN),return_distances=False,return_indices=True);FN=FN[tuple(i)]
    np.save('/tmp/norte.npy',FN)
def suelo_n(x,z):
    u=min(max((x-G0[0])/4,0),G0[2]-1.001);v=min(max((z-G0[1])/4,0),G0[3]-1.001);i,j=int(u),int(v);a,b=u-i,v-j
    return (FN[j,i]*(1-a)+FN[j,i+1]*a)*(1-b)+(FN[j+1,i]*(1-a)+FN[j+1,i+1]*a)*b
def preparar(ejes,PER):
    nod=[c for l in ejes for c in(l.coords[0],l.coords[-1])];L=[]
    for n,c in EJ:
        c=[min(nod,key=lambda k:np.hypot(k[0]-a[0],k[1]-a[1])) if min(np.hypot(k[0]-a[0],k[1]-a[1]) for k in nod)<9 else a for a in c]
        L.append((n,LineString(c)))
    return L,unary_union([AREA]+[l.buffer(9.2,cap_style='square',join_style='mitre') for _,l in L]).buffer(.5).buffer(-.5)
def edificios(EXT,PER,tiene):
    R=[]
    for f in J(CE+'base_urbana/huellas.geojson')['features']:
        p_=f['properties']
        if p_['zona']!='C' or p_['gid'] in tiene:continue
        for a in ([f['geometry']['coordinates']] if f['geometry']['type']=='Polygon' else f['geometry']['coordinates']):
            q=Polygon([_l(k) for k in a[0]]).buffer(0)
            if q.geom_type=='Polygon' and q.area>12 and q.distance(EXT)<16 and not PER.contains(q.centroid) and q.centroid.y<-296 and q.centroid.x<62:
                R.append((p_['gid'],p_['altura_m'],q))
    return R
if __name__=='__main__':
    PER=Polygon(J(CV+'reemplaza_centro.json')['poligono_suelo']).buffer(0);ej=[LineString([_l(q) for q in f['geometry']['coordinates']]) for f in J(CV+'base_urbana/ejes.geojson')['features'] if f['geometry']['type']=='LineString']
    L,X=preparar(ej,PER);R=edificios(X,PER,set());print(X.geom_type,X.bounds,[(n,[tuple(round(v,1) for v in c) for c in l.coords]) for n,l in L],len(R),R[:3]);print(np.isnan(FN).sum(),FN[::14,::14].round(1));print('edificio sobre calle',[(g,round(q.intersection(l.buffer(4)).area)) for g,h,q in R for n,l in L if q.intersects(l.buffer(4))])
