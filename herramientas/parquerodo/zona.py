import pickle,numpy as np
from shapely.geometry import *
from shapely.ops import polygonize,unary_union,linemerge
P,NT,W,R=pickle.load(open('/home/claude/w/rodo/osm.pkl','rb'))
L=lambda i:LineString([P[a] for a in W[i][0] if a in P])
B={}
for i,(m,t) in R.items():
    if t.get('name') in('Parque Rodó','Punta Carretas','Palermo','Cordón','Pocitos') and t.get('place')=='neighborhood' or t.get('border_type')=='neighborhood' or t.get('boundary')=='neighborhood':
        if t.get('name') in('Parque Rodó','Punta Carretas','Palermo','Cordón','Pocitos'):
            g=unary_union([L(r) for k,r,_ in m if k=='way' and r in W and len([1 for a in W[r][0] if a in P])>1]);q=list(polygonize(g));B[t['name']]=unary_union(q) if q else None
            print(t['name'],len(m),sum(r in W for k,r,_ in m if k=='way'),round(B[t['name']].area/1e6,2) if q else 'abierto',[round(v) for v in g.bounds])
for i,t in NT.items():
    if 'aro' in t.get('name','') or t.get('man_made')=='lighthouse':print('nodo',t.get('name'),t.get('man_made'),np.round(P[i]))
for i,(r,t) in W.items():
    if t.get('man_made')=='lighthouse' or 'Punta Brava' in t.get('name',''):print('via',t,np.round(np.mean([P[a] for a in r if a in P],0)))
V={}
for i,(r,t) in W.items():
    if 'highway' in t and t.get('name') and len([a for a in r if a in P])>1:V.setdefault(t['name'],[]).append(L(i))
for n in('Bulevar General Artigas','Julio Herrera y Reissig','Juan D. Jackson','Juan Manuel Blanes','Canelones','Avenida 18 de Julio','Guaná','Charrúa','José Ellauri','Bulevar España','Avenida Sarmiento','Rambla Wilson','Rambla Mahatma Gandhi','Rambla República Argentina','Salto','Lorenzo Carnelli','Avenida Gonzalo Ramírez','21 de Setiembre'):
    if n in V:print(n,[round(v) for v in unary_union(V[n]).bounds])
pickle.dump((B,V),open('/home/claude/w/rodo/b.pkl','wb'))
if B.get('Parque Rodó'):print(np.round(np.array(B['Parque Rodó'].simplify(25).exterior.coords)).astype(int).tolist())
