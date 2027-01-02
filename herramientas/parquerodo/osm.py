import xml.etree.ElementTree as ET,collections,re
from pyproj import Transformer
T=Transformer.from_crs(4326,32721,always_xy=True)
r=ET.parse('/home/claude/datos/tcr/osm.xml').getroot();N={n.get('id'):T.transform(float(n.get('lon')),float(n.get('lat'))) for n in r.iter('node')}
W=[];nb=0;nh=0
for w in r.iter('way'):
    t={k.get('k'):k.get('v') for k in w.iter('tag')};p=[N[x.get('ref')] for x in w.iter('nd') if x.get('ref') in N]
    W.append((t,p))
    if 'building' in t:nb+=1;nh+=('height' in t or 'building:levels' in t)
print('edificios',nb,'con altura',nh,'vias',sum('highway' in t for t,_ in W))
for k in('Hocquart','Caseros','Garibaldi','Italia','Artigas','18 de Julio','Acevedo','8 de Octubre','Goes','Ferrer Serra','Miguelete','Salvador'):
    c=collections.defaultdict(list)
    for t,p in W:
        if 'highway' in t and k.lower() in t.get('name','').lower():c[t['name']]+=p
    for n,p in c.items():xs=[a for a,_ in p];ys=[b for _,b in p];print('%-38s x %d..%d y %d..%d'%(n,min(xs),max(xs),min(ys),max(ys)))
print('=====')
from shapely.geometry import LineString,Point,Polygon,MultiPoint
from shapely.ops import unary_union,linemerge,nearest_points
def C(*ks):return unary_union([LineString(p) for t,p in W if 'highway' in t and len(p)>1 and t.get('name') in ks])
S=dict(h=C('Hocquart'),m=C('Monte Caseros'),g=C('Avenida General José Garibaldi'),i=C('Avenida Italia'),b=C('Bulevar General Artigas'),d=C('Avenida 18 de Julio'),a=C('Acevedo Díaz'))
V=[]
for u,v in('ah','hm','mg','gi','ib','bd','da'):
    x=S[u].intersection(S[v].buffer(12)) if S[u].distance(S[v])<12 else None
    p=x.centroid if x is not None else nearest_points(S[u],S[v])[0];V.append((p.x,p.y));print(u+v,round(p.x),round(p.y),'sep',round(S[u].distance(S[v])))
# caminos por cada calle entre vertices
import networkx as nx
def cam(k,A,B):
    G=nx.Graph()
    for l in (S[k].geoms if hasattr(S[k],'geoms') else [S[k]]):
        c=list(l.coords)
        for p,q in zip(c,c[1:]):G.add_edge(p,q,weight=Point(p).distance(Point(q)))
    n=list(G);f=lambda P:min(n,key=lambda z:(z[0]-P[0])**2+(z[1]-P[1])**2)
    # unir huecos chicos
    for p in n:
        for q in n:
            d=((p[0]-q[0])**2+(p[1]-q[1])**2)**.5
            if 0<d<45 and not G.has_edge(p,q):G.add_edge(p,q,weight=d*1.5)
    return nx.shortest_path(G,f(A),f(B),weight='weight')
R=[]
for k,i in zip('hmgibda',range(7)):
    A,B=V[i],V[(i+1)%7]
    try:R+=cam(k,A,B)
    except Exception as e:print('recto',k,type(e).__name__);R+=[A,B]
Z=Polygon(R).buffer(0);Z2=Z.buffer(115);print('area km2',Z.area/1e6,'con borde',Z2.area/1e6,[round(v) for v in Z2.bounds])
import pickle;pickle.dump((Z,Z2),open('/home/claude/datos/tcr/zona.pkl','wb'))
print('edificios OSM dentro',sum('building' in t and len(p)>3 and Z.contains(Polygon(p).centroid) for t,p in W))
for t,p in W:
    if t.get('name') and len(p)>3 and not 'highway' in t:
        q=Polygon(p).centroid
        if Z2.contains(q):print('D' if Z.contains(q) else 'b',t['name'],{k:t[k] for k in('building','amenity','leisure','historic','height','building:levels') if k in t})
ET_=r
for n in r.iter('node'):
    t={k.get('k'):k.get('v') for k in n.iter('tag')}
    if 'name' in t and ('historic' in t or 'tourism' in t):
        q=Point(N[n.get('id')])
        if Z2.contains(q):print('N','D' if Z.contains(q) else 'b',t['name'],t.get('historic'),t.get('tourism'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(figsize=(11,11));
for t,p in W:
    if 'building' in t:ax.fill(*zip(*p),color='#9ab')
    elif 'highway' in t:ax.plot(*zip(*p),color='#888',lw=.6)
ax.plot(*Z.exterior.xy,'r',lw=2);ax.plot(*Z2.exterior.xy,'b--',lw=1)
for k,n in zip('hmgibda',['Hocquart','Monte Caseros','Garibaldi','Av. Italia','Bv. Artigas','18 de Julio','Acevedo Díaz']):
    l=S[k].intersection(Z2);
    if not l.is_empty:c=l.interpolate(.5,normalized=True) if l.geom_type=='LineString' else l.centroid;ax.text(c.x,c.y,n,color='r',weight='bold')
ax.set_aspect('equal');a,b,c,d=Z2.bounds;ax.set_xlim(a-150,c+150);ax.set_ylim(b-150,d+150);f.savefig('/home/claude/datos/tcr/zona.png',dpi=90)
