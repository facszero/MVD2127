import pickle,numpy as np
from shapely.geometry import *
from shapely.ops import unary_union,polygonize,linemerge
import shapely
P,NT,W,R=pickle.load(open('osm.pkl','rb'));B,V=pickle.load(open('b.pkl','rb'))
pts=lambda i:[P[a] for a in W[i][0] if a in P]
L=lambda i:LineString(pts(i))
# borde de la captura (Google) llevado a metros: Bulevar Artigas y Canelones / Rambla como referencia
G=[(160,480),(380,457),(384,517),(612,497),(730,1715),(728,1790),(690,1735),(625,1715),(565,1657),(500,1605),(390,1540),(300,1512),(238,1500),(213,1462),(240,1380),(260,1290),(205,1240),(195,1195),(240,1170),(305,1122),(320,1060),(295,965),(242,902),(212,902),(170,932),(133,900),(200,885)]
A0=np.array([[612,497,1],[735,1715,1],[200,885,1]],float);U=np.array([[576405,6136873],[576617,6134508],[575597,6136124]],float);M=np.linalg.solve(A0,U)
g=Polygon(np.c_[np.array(G,float),np.ones(len(G))]@M).buffer(0);print('escala m/px',M[0,0],M[1,1],'barrio Google km2',round(g.area/1e6,2),[round(v) for v in g.bounds],'largo NS',round(g.bounds[3]-g.bounds[1]))
bA=unary_union(V['Bulevar General Artigas']);cos=[L(i) for i,(r,t) in W.items() if t.get('natural')=='coastline' and len(pts(i))>1]
ed=[Polygon(pts(i)) for i,(r,t) in W.items() if 'building' in t and len(pts(i))>3];ed=[e.buffer(0) for e in ed];niv=[t.get('building:levels') for i,(r,t) in W.items() if 'building' in t]
mar=unary_union(cos);print('costa',[round(v) for v in mar.bounds],round(mar.length))
caja=box(575300,6133450,577380,6137300);ps=list(polygonize(unary_union([mar.intersection(caja),caja.exterior])));print([(round(p.area/1e6,2),p.contains(Point(577000,6134000))) for p in ps]);tierra=max(ps,key=lambda p:p.contains(Point(576300,6136600))*1e12+p.area);print('tierra',round(tierra.area/1e6,2))
g=g.buffer(12,join_style=2).intersection(tierra).buffer(0)
bul=bA.intersection(box(576000,6134400,577000,6137000));ancho=bul.buffer(32)
def info(n,z):
    k=[e for e in ed if z.contains(e.representative_point())];print(n,'km2',round(z.area/1e6,2),'edificios OSM',len(k),'calles km',round(sum(unary_union(v).intersection(z).length for v in V.values())/1e3,1));return z
n0=info('0 barrio Google',g)
n1=info('1 + Artigas entero y frente este',unary_union([g,bul.buffer(62)]).intersection(tierra))
punta=box(576250,6133700,577050,6134620).intersection(tierra);info('punta sola',punta)
n2=info('2 + punta y faro',n1.union(punta))
pc=box(576500,6134400,577240,6136140).intersection(tierra);info('3 + Punta Carretas hasta Pocitos',n2.union(pc))
sur=n2.intersection(box(575000,6133000,578000,6136480));info('2 sin el norte de Gonzalo Ramirez',sur)
for i,(r,t) in W.items():
    if t.get('leisure')=='golf_course' and len(r)>3:print(t.get('name'),round(Polygon(pts(i)).area/1e4,1),'ha')
    if t.get('landuse')in('industrial','military') or t.get('man_made')in('wastewater_plant',) :
        q=pts(i)
        if q and 576000<np.mean([a for a,b in q])<577100 and np.mean([b for a,b in q])<6134700:print(t,np.round(np.mean(q,0)))
for (x,y,x2,y2) in((576617,6134508,576663,6133820),):print('rambla-faro',np.hypot(x2-x,y2-y))
print('agua entre Artigas y Pocitos actual m',577238-576617)
pickle.dump((g,n1,n2,punta,pc,tierra,bul),open('z.pkl','wb'))
