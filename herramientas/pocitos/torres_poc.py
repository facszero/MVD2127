# Torres residenciales de 2127: ocupan lotes de casas y edificios comunes en unas pocas manzanas y superan al World Trade Center (129 m).
# Se define antes de vestir los edificios: saca del catastro los lotes que ocupa cada torre.
from shapely.affinity import rotate as _ro,translate as _tr
from shapely import maximum_inscribed_circle
SITIOS=[(1331,-1169,176,'aletas'),(1527,-1215,148,'gemela'),(1238,-1036,158,'espiral'),(1031,-1243,186,'jardines'),(1183,-1240,142,'terrazas'),(988,-1088,152,'aletas'),(1702,-1723,164,'jardines'),(-62,15,150,'espiral'),(3,-210,166,'gemela')]
_mz=[p for f in capa('cb_v_sig_manzanas_materializadas') for p in polis(f['geometry'])];TORRES=[];_fuera=set()
for x0,z0,alt_,est in SITIOS:
    m=min(_mz,key=lambda p:p.distance(Point(x0,z0)) if p.contains(Point(x0,z0)) else 1e6+p.centroid.distance(Point(x0,z0)));r=m.minimum_rotated_rectangle.exterior.coords;e_=max(zip(r,r[1:]),key=lambda k:np.hypot(k[0][0]-k[1][0],k[0][1]-k[1][1]));an=np.degrees(np.arctan2(e_[1][1]-e_[0][1],e_[1][0]-e_[0][0]))
    js=[k for k,r_ in enumerate(AL) if r_[5] and r_[1].intersects(m)];mej=None;ad=m.buffer(-5.5)
    for dx in range(-60,61,4):
        for dz in range(-60,61,4):
            c=Point(m.centroid.x+dx,m.centroid.y+dz);P_=_ro(box(c.x-19,c.y-15,c.x+19,c.y+15),an,origin=c)
            if not ad.contains(P_) or P_.distance(circ)<16:continue
            q_=P_.buffer(1.5);T_=[k for k in js if AL[k][1].intersects(q_)];hh=[max(c_[1] for c_ in AL[k][4])-AL[k][2] for k in T_]
            if any(AL[k][0] in EMB for k in T_) or max(hh,default=0)>26:continue
            v=sum(AL[k][1].area*h for k,h in zip(T_,hh))+m.boundary.distance(P_)*260 # pocos lotes y cerca de la calle
            if mej is None or v<mej[0]:mej=(v,c.x,c.y,P_,T_)
    if not mej:print('sin lugar',x0,z0);continue
    _fuera|={AL[k][0] for k in mej[4]};TORRES.append(dict(x=mej[1],z=mej[2],an=an,h=alt_,est=est,base=orient(mej[3]),lotes=unary_union([AL[k][1] for k in mej[4]])))
AL=[r for r in AL if r[0] not in _fuera];print('torres',len(TORRES),'lotes que dejan lugar',len(_fuera))
