exec(open('osm.py').read().split("# caminos por cada calle")[0].replace("print(","(lambda *a,**k:None)("))
import builtins,json,pickle,networkx as nx
print=builtins.print
S.update(r=C('Avenida Doctor Américo Ricaldoni'),l=C('Lord Ponsomby'),c=C('Avenida Centenario'),q=C('General Las Heras'),n=C('Avenida Doctor Alfredo Navarro'))
def cam(k,A,B):
    G=nx.Graph()
    for l in (S[k].geoms if hasattr(S[k],'geoms') else [S[k]]):
        c=list(l.coords)
        for p,q in zip(c,c[1:]):G.add_edge(p,q,weight=Point(p).distance(Point(q)))
    n=list(G);f=lambda P:min(n,key=lambda z:(z[0]-P[0])**2+(z[1]-P[1])**2)
    for p in n:
        for q in n:
            d=((p[0]-q[0])**2+(p[1]-q[1])**2)**.5
            if 0<d<60 and not G.has_edge(p,q):G.add_edge(p,q,weight=d*1.5+20)
    return nx.shortest_path(G,f(A),f(B),weight='weight')
X=lambda u,v:nearest_points(S[u],S[v])[0].coords[0]
v=dict(ah=X('a','h'),hm=X('h','m'),mg=X('m','g'),gi=X('g','i'))
def mn(k,P):return min((c for l in (S[k].geoms if hasattr(S[k],'geoms') else [S[k]]) for c in l.coords),key=lambda c:(c[0]-P[0])**2+(c[1]-P[1])**2)
ir=mn('r',(577165,6138665));e1=mn('r',(577560,6138410));e2=mn('r',(577460,6137880));rl=mn('r',(576834,6138117));bl=mn('b',(576334,6137942))
P=[]
for k,A,B in [('h',v['ah'],v['hm']),('m',v['hm'],v['mg']),('g',v['mg'],v['gi'])]:P+=cam(k,A,B)
P+=cam('i',v['gi'],X('i','q'))+cam('q',X('i','q'),X('q','n'))+cam('n',X('q','n'),mn('n',(577560,6138415)))+cam('r',e1,(577588,6138150))+cam('r',(577588,6138150),e2)+cam('r',e2,(577060,6137835))+cam('r',(577060,6137835),rl)+cam('l',(576834,6138117),(576334,6137942))+[bl]
P+=[X('b','d')]+cam('d',X('b','d'),X('d','a'))+cam('a',X('d','a'),v['ah'])
Z=Polygon(P);print('valido',Z.is_valid);Z=Z.buffer(0)
if Z.geom_type!='Polygon':print([round(g.area) for g in Z.geoms]);Z=max(Z.geoms,key=lambda g:g.area)
ob=[Point(N[n.get('id')]) for n in r.iter('node') if any('Obelisco' in t.get('v') and t.get('k')=='name' for t in n.iter('tag'))][0]
cl=Polygon([(577340,6138600),(577600,6138600),(577600,6138720),(577340,6138720)])
print('obelisco a',round(Z.distance(ob)));Z=unary_union([Z,ob.buffer(38)]).buffer(14).buffer(-14);Z2=Z.buffer(115)
if Z2.geom_type!='Polygon':Z2=max(Z2.geoms,key=lambda g:g.area)
print('dentro km2',round(Z.area/1e6,2),'total',round(Z2.area/1e6,2),[round(a) for a in Z2.bounds])
pickle.dump((Z,Z2),open('/home/claude/datos/tcr/zona.pkl','wb'));json.dump(dict(limite=[list(map(lambda a:round(a,1),c)) for c in Z.exterior.coords],fondo=[list(map(lambda a:round(a,1),c)) for c in Z2.exterior.coords]),open('/home/claude/datos/tcr/zona.json','w'))
js=json.load(open('/home/claude/datos/poc/cb_v_sig_siluetas_mvd.json'))['features'];from shapely.geometry import shape
q=[shape(f['geometry']) for f in js if f['geometry']];i1=[g for g in q if Z.contains(g.centroid)];i2=[g for g in q if Z2.contains(g.centroid)];print('siluetas IMM ya bajadas dentro',len(i1),'con fondo',len(i2))
print('OSM dentro',sum('building' in t and len(p)>3 and Z.contains(Polygon(p).centroid) for t,p in W))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(figsize=(13,12))
for t,p in W:
    if 'building' in t:ax.fill(*zip(*p),color='#a9b6c4')
    elif 'highway' in t:ax.plot(*zip(*p),color='#999' if t['highway'] not in('footway','path','steps','service') else '#ddd',lw=.8)
ax.fill(*Z.exterior.xy,color='#ff4a4a',alpha=.10);ax.plot(*Z.exterior.xy,color='#d00',lw=2.6,label='Límite para manejar');ax.plot(*Z2.exterior.xy,'--',color='#06c',lw=1.5,label='Fondo: una cuadra más')
for n,x,y,a in [('Hocquart',576150,6138985,3),('Monte Caseros',576290,6139130,62),('Garibaldi',576690,6139060,-48),('Gral. Las Heras',577715,6138650,-68),('Av. Navarro',577640,6138375,-38),('Av. Ricaldoni',577600,6138235,-88),('Av. Ricaldoni',577240,6137820,5),('Lord Ponsonby',576560,6137990,22),('18 de Julio',576190,6137915,25),('Acevedo Díaz',576030,6138420,-85),('Bv. Artigas',576285,6138700,-85),('Av. Italia',577300,6138755,16),('8 de Octubre',576560,6138690,54)]:ax.text(x,y,n,rotation=a,color='#900',fontsize=10,weight='bold',ha='center',va='center')
for n,x,y in [('Terminal\nTres Cruces',576160,6138410),('Estadio\nCentenario',577410,6138330),('Obelisco',ob.x,ob.y),('Pista de\nAtletismo',576985,6138200),('Velódromo',577120,6137970),('Hospital de\nClínicas',577475,6138665),('Hospital\nItaliano',576357,6138195),('Plaza de la\nDemocracia',576360,6138430),('Facultad de\nOdontología',577676,6138600),('Parque Palermo',577340,6137960),('Médica Uruguaya',576515,6138480),('Pereira Rossell',576490,6137870)]:ax.text(x,y,n,fontsize=8.5,ha='center',va='center',bbox=dict(fc='white',ec='none',alpha=.75,pad=1.5))
a,b,c,d=Z2.bounds;ax.set_xlim(a-60,c+60);ax.set_ylim(b-60,d+60);ax.set_aspect('equal');ax.axis('off');ax.legend(loc='upper right');ax.plot([c-250,c-50],[b-20,b-20],'k',lw=3);ax.text(c-150,b-5,'200 m',ha='center');ax.text(a-40,b-45,'Datos: © OpenStreetMap contributors',fontsize=8)
f.tight_layout();f.savefig('/home/claude/datos/tcr/zona_parque_batlle.png',dpi=100)
