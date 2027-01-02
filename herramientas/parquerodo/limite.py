# Límite de Parque Rodó: barrio, Bulevar Artigas de vereda a vereda, rambla y punta del faro
import pickle,json,numpy as np
from shapely.geometry import *
from shapely.ops import unary_union,linemerge,polygonize
P,NT,W,R=pickle.load(open('/home/claude/w/rodo/osm.pkl','rb'));g,n1,n2,punta,pc,tierra,bul=pickle.load(open('/home/claude/w/rodo/z.pkl','rb'));B,V=pickle.load(open('/home/claude/w/rodo/b.pkl','rb'))
pts=lambda i:[P[a] for a in W[i][0] if a in P]
ar=bul.intersection(box(576000,6134450,577000,6136905)) # el bulevar llega hasta la altura de Canelones
bar=B['Parque Rodó'];jj=unary_union(V['Juan D. Jackson']);print('artigas bounds',ar.bounds)
# lado oeste: eje de Jackson; norte: eje de Guaná/Canelones
sur=Polygon([(575380,6136120),(575400,6136180),(576440,6136200),(576600,6134440),(576700,6134420),(577080,6134560),(577080,6133380),(576200,6133380),(575300,6134300)])
Z=unary_union([bar.buffer(11,join_style=2),jj.intersection(box(575400,6136120,575700,6136905)).buffer(13),g,ar.buffer(46,cap_style=2),Polygon([(576560,6134380),(576560,6134570),(576650,6134505),(576745,6134560),(576800,6134605),(576890,6134560),(576900,6134380)]),sur]).intersection(tierra)
# hacia el este de Artigas no se pasa de la vereda, salvo en la punta
Z=Z.buffer(-9).buffer(9)
if Z.geom_type!='Polygon':Z=max(Z.geoms,key=lambda a:a.area)
Z=Polygon(Z.exterior).intersection(tierra.buffer(-1.5));Z=Z if Z.geom_type=='Polygon' else max(Z.geoms,key=lambda a:a.area);Z=Polygon(Z.exterior).simplify(.8)
Z2=Z.buffer(118).intersection(tierra);Z2=Z2 if Z2.geom_type=='Polygon' else max(Z2.geoms,key=lambda a:a.area);Z2=Polygon(Z2.exterior)
print('km2',round(Z.area/1e6,2),round(Z2.area/1e6,2),[round(v) for v in Z.bounds],[round(v) for v in Z2.bounds],len(Z.exterior.coords))
pickle.dump((Z,Z2),open('zona.pkl','wb'));pickle.dump(tierra,open('tierra.pkl','wb'))
json.dump(dict(limite=[[round(a,1) for a in c] for c in Z.exterior.coords],fondo=[[round(a,1) for a in c] for c in Z2.exterior.coords]),open('zona.json','w'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(figsize=(13,19))
for i,(r,t) in W.items():
    q=pts(i)
    if len(q)<2:continue
    if 'building' in t and len(q)>3:ax.fill(*zip(*q),fc='#a9b6c4')
    elif 'highway' in t:ax.plot(*zip(*q),color='#999' if t.get('name') else '#ccc',lw=.7)
    elif t.get('natural') in('beach','water','bare_rock','scrub','wood','shingle','sand'):ax.fill(*zip(*q),fc={'water':'#48c','beach':'#ec9','sand':'#ec9'}.get(t['natural'],'#9a8'),alpha=.6)
ax.plot(*Z.exterior.xy,'r',lw=2);ax.plot(*Z2.exterior.xy,'b--',lw=1)
I=[]
for i,(r,t) in W.items():
    q=pts(i)
    if len(q)>3 and (t.get('name') or t.get('natural') or t.get('leisure') or t.get('man_made') or t.get('historic') or t.get('tourism') or t.get('attraction')) and 'highway' not in t and Z.contains(Polygon(q).centroid):
        c=Polygon(q).centroid;I.append((round(c.x-576200),round(6135300-c.y),round(Polygon(q).area),{k:v for k,v in t.items() if k in('name','building','natural','leisure','man_made','historic','tourism','attraction','amenity','sport','landuse','building:levels','height','surface')}))
        if t.get('name'):ax.text(c.x,c.y,t['name'][:22],fontsize=6)
for a in sorted(I,key=lambda a:-a[2]):print(*a)
ax.set_xlim(Z2.bounds[0],Z2.bounds[2]);ax.set_ylim(Z2.bounds[1],Z2.bounds[3]);ax.set_aspect('equal');f.tight_layout();f.savefig('/tmp/z.png',dpi=62)
