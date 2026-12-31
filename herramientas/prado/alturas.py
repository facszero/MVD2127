# Alturas del Prado: huellas del modelo de Fernando (LiDAR 2024), emparejadas por identificador con las siluetas de la Intendencia.
import pickle;from base import *
T=MDT();H={f['properties']['gid']:f['properties'] for f in json.load(open(ZIP+'modelo/huellas.geojson'))['features']};ZO=PER.buffer(430);R=[];sin=0
for g,p in SIL:
    if not p.intersects(ZO) or p.area<9:continue
    x0,z0,x1,z1=p.bounds;c=p.representative_point();q=np.array(p.exterior.coords);t=T(np.r_[q[:,0],c.x],np.r_[q[:,1],c.y]);t=t[np.isfinite(t)]
    h=H.get(g,{}).get('altura_m')
    if not len(t):
        if h is None:continue
        t=np.array([H[g]['y_techo']-h]) # fuera de las hojas de terreno: la cota sale del propio modelo
    su=float(np.median(t));sin+=h is None;h=h or (4.2 if p.area<250 else 6.);h=max(2.6,float(h));R.append((g,p,su,float(t.min()),[(p,su+h)],p.intersects(PER)))
pickle.dump(R,open('alturas.pkl','wb'));D=[r for r in R if r[5]];print('edificios',len(R),'detalle',len(D),'sin altura',sin)

q=np.array([(H[g]['y_techo']-H[g]['altura_m'],s) for g,p,s,*_ in R if g in H and H[g].get('y_techo') and H[g].get('altura_m')]);print('dif cota modelo',np.percentile(q[:,0]-q[:,1],[5,50,95]).round(2))
