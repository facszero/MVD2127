# Separa las piezas del viaducto de Agraciada y mide la altura del tablero
import pickle,numpy as np;from shapely.geometry import LineString,Point;from shapely import contains_xy
VIA=LineString([(x+850,z-80) for x,z in [[-1413.81,-320.22],[-1258.68,-178.55],[-1224.52,-147.77],[-1178.01,-106.13],[-1132.12,-71.33],[-1070.18,-21.02]]])
def piezas(P):
    Z=VIA.buffer(9.5,cap_style='flat');r=[]
    for p in P:
        c=p['p'].reshape(-1,3);k=contains_xy(Z,c[:,0],c[:,2]).reshape(-1,3).all(1)
        if k.any():r.append((p,k))
    return r
if __name__=='__main__':
    P=pickle.load(open('zip.pkl','rb'))['G'][-1];V=piezas(P);T=np.concatenate([p['p'][k] for p,k in V]);print('piezas',len(V),'tri',len(T),'y',T[...,1].min(),T[...,1].max());print('texturas',{(p['map'],p['n']) for p,k in V if p['map'] is not None})
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(n,axis=1);h=abs(n[:,1])>.8*ar;H=T[h&(ar>8)];print('horizontales grandes',len(H),H[:6].round(1).tolist())
    out=[]
    for s in np.arange(0,VIA.length+.1,6):
        c=VIA.interpolate(s);d=np.hypot(T[...,0].mean(1)-c.x,T[...,2].mean(1)-c.y);k=d<7;out.append((c.x,c.y,float(np.percentile(T[k][...,1],92)) if k.any() else np.nan))
    print(np.round([o[2] for o in out],1));pickle.dump(out,open('viaducto.pkl','wb'))
