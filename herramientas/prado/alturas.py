# Alturas del Prado: huellas del modelo de Fernando (LiDAR 2024), emparejadas por identificador con las siluetas de la Intendencia.
import pickle;from base import *
T=MDT();H={f['properties']['gid']:f['properties'] for f in json.load(open(ZIP+'modelo/huellas.geojson'))['features']};ZO=PER.buffer(430);R=[];sin=0
for g,p in SIL:
    if not p.intersects(ZO) or p.area<9:continue
    x0,z0,x1,z1=p.bounds;c=p.representative_point();q=np.array(p.exterior.coords);t=T(np.r_[q[:,0],c.x],np.r_[q[:,1],c.y]);t=t[np.isfinite(t)]
    if not len(t):continue
    su=float(np.median(t));h=H.get(g,{}).get('altura_m');sin+=h is None;h=h or (4.2 if p.area<250 else 6.);h=max(2.6,float(h));R.append((g,p,su,float(t.min()),[(p,su+h)],p.intersects(PER)))
pickle.dump(R,open('alturas.pkl','wb'));D=[r for r in R if r[5]];print('edificios',len(R),'detalle',len(D),'sin altura',sin)
