# Capas de Parque Rodó con el formato que usa el generador: IDE, Catastro y OpenStreetMap
import json,pickle,os,numpy as np,xml.etree.ElementTree as ET
from pyproj import Transformer
from shapely import make_valid
from shapely.geometry import shape,mapping,Polygon,LineString,Point,box
from shapely.ops import unary_union,polygonize
from shapely.strtree import STRtree
D=os.environ.get('DATOS_ROD','/home/claude/datos/rodo/');O=D+'capas/';os.makedirs(O,exist_ok=True)
Z,Z2=pickle.load(open(D+'zona.pkl','rb'));TI=pickle.load(open(D+'tierra.pkl','rb'));ZZ=Z2.buffer(150).intersection(TI.buffer(12));T=Transformer.from_crs(4326,32721,always_xy=True);r=ET.parse(D+'osm.xml').getroot();N={n.get('id'):T.transform(float(n.get('lon')),float(n.get('lat'))) for n in r.iter('node')}
WY={w.get('id'):({k.get('k'):k.get('v') for k in w.iter('tag')},[N[x.get('ref')] for x in w.iter('nd') if x.get('ref') in N]) for w in r.iter('way')};LN=[(t,LineString(p)) for t,p in WY.values() if len(p)>1]
def partes(g):return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon']
def U(L):
    g=make_valid(unary_union([p for a in L for p in partes(make_valid(a))]));return unary_union(partes(g)) if hasattr(g,'geoms') else g
def guardar(n,F):json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',geometry=mapping(g),properties=p) for g,p in F if not g.is_empty]),open(O+n+'.json','w'));print(n,len(F))
# relaciones armadas: los anillos exteriores vienen partidos en varias vías
REL=[]
for q in r.iter('relation'):
    t={k.get('k'):k.get('v') for k in q.iter('tag')}
    if t.get('type')!='multipolygon':continue
    f=lambda ro:U(list(polygonize(unary_union([LineString(WY[m.get('ref')][1]) for m in q.iter('member') if m.get('role')==ro and m.get('ref') in WY and len(WY[m.get('ref')][1])>1]))))
    try:
        a=f('outer');b=f('inner')
        if not a.is_empty:REL.append((t,make_valid(a.difference(b)) if not b.is_empty else a))
    except Exception as x:print('relación',t.get('name'),x)
CER=[(t,make_valid(Polygon(p))) for t,p in WY.values() if len(p)>3 and p[0]==p[-1]]+REL
def sel(c):return [(t,g) for t,g in CER if c(t) and g.intersects(ZZ)]
us=lambda c:U([g for t,g in sel(c)]).intersection(ZZ) if sel(c) else Polygon()
V=[(shape(f['geometry']),f['properties']) for f in json.load(open(D+'vias.json'))['features']]
def medio(p):
    if p['tipo']=='service':return 2.6
    c=float(p['carriles'] or 0)
    if p['tipo'].endswith('link'):return max(1,c or 1)*1.75+.5
    if c:return c*1.65+(.5 if c>=3 else 1.1)
    return 4.4 if p['sentido']!='yes' else 4.
NOM=lambda n:n.upper().replace('AVENIDA ','AV ').replace('BULEVAR ','BV ').replace('DOCTOR ','DR ').replace('GENERAL ','GRAL ').replace('DOCTORA ','DRA ').replace('PRESIDENTE ','PTE ')
guardar('cb_v_sig_vias',[(g,dict(nom_calle=NOM(p['nom_calle']),sentido=p['sentido'],m=medio(p),tipo=p['tipo'])) for g,p in V if not p['tunel'] and p['tipo']!='service' and g.intersects(ZZ)])
guardar('servicios',[(g,{}) for g,p in V if p['tipo']=='service' and g.intersects(ZZ)])
parc=[(int(f['properties']['PADRON']),shape(f['geometry']).buffer(0)) for f in json.load(open(D+'parcelas.json'))['features']];parc=[(k,g) for k,g in parc if g.intersects(ZZ)]
# predios verdes: no son manzana. Golf, parque, canteras, punta, plazas de deportes y todo lote enorme
VER=us(lambda t:t.get('leisure') in('golf_course','park','stadium') or t.get('man_made')=='wastewater_plant' or t.get('leisure')=='sports_centre' and t.get('name') in('Plaza de deportes Número 3','Defensor Sporting Club') or t.get('name') in('Espacio Libre Arquitecto Julio Vilamajo','Plaza Del Carnaval Del Uruguay'))
VER=unary_union([VER.buffer(1),box(575300,6133300,577100,6134480)]);GR=[(k,g) for k,g in parc if g.area>20000 and g.intersects(Z) or g.intersection(VER).area>.6*g.area];print('grandes',[(k,round(g.area),[round(v) for v in g.centroid.coords[0]]) for k,g in GR if g.area>3000]);gk={id(g) for k,g in GR}
PA=unary_union([g.buffer(.25) for k,g in parc if id(g) not in gk]).buffer(-.25)
man=[Polygon(g.exterior) for g in partes(PA) if g.area>60 and g.intersects(ZZ)];man=[g.difference(VER.buffer(-3)) for g in man];man=[p for g in man for p in partes(g) if p.area>60]
guardar('cb_v_sig_manzanas_materializadas',[(g,{}) for g in man]);M=unary_union(man)
agua=U([us(lambda t:t.get('natural')=='water' or t.get('golf')=='water_hazard' or t.get('leisure')=='swimming_pool'),us(lambda t:t.get('amenity')=='fountain')]).difference(M)
cal=unary_union([g.buffer(medio(p),cap_style='round') for g,p in V if not p['tunel'] and g.intersects(ZZ)]).difference(M.buffer(1.4)).intersection(ZZ)
est=us(lambda t:t.get('amenity')=='parking' and 'building' not in t or t.get('area:highway')=='emergency');cal=unary_union([cal,est.difference(M)]).difference(agua)
playa=us(lambda t:t.get('natural')=='beach' and t.get('surface')=='sand').difference(cal);roca=us(lambda t:t.get('natural') in('bare_rock','rock','cliff')).difference(cal);grava=us(lambda t:t.get('natural')=='beach' and t.get('surface')!='sand').difference(unary_union([cal,roca]))
pea=us(lambda t:(t.get('area:highway')=='pedestrian' or t.get('highway') in('pedestrian','footway')) and True)
sen=[(t,g) for t,g in LN if t.get('highway') in('footway','path','pedestrian','steps','cycleway') and g.intersects(ZZ)]
guardar('senderos',[(g,dict(t=t['highway'],a=t.get('area:highway') or t.get('area'),n=t.get('name'))) for t,g in sen if t.get('area')!='yes' and 'area:highway' not in t])
hier=us(lambda t:t.get('landuse') in('grass','forest') or t.get('golf') in('fairway','green','tee','driving_range','rough') or t.get('leisure') in('garden',))
if not os.path.exists(D+'pasto.pkl'):
    from scipy import ndimage as nd;from rasterio import features;from affine import Affine
    G=np.load(D+'grilla.npz');C=G['C'][:,::4,::4].astype('f4');nv=nd.uniform_filter((C[3]-C[0])/(C[3]+C[0]+1),3);del C;m=(nv>float(os.environ.get('VP','.16')));m=nd.binary_closing(nd.binary_opening(m,iterations=2),iterations=4);af=Affine(4*float(G['q']),0,float(G['x0']),0,-4*float(G['q']),float(G['y1']));del G
    pickle.dump([shape(g).buffer(1.).buffer(-1.).simplify(.9) for g,v in features.shapes(m.astype('u1'),m,transform=af) if shape(g).area>45],open(D+'pasto.pkl','wb'))
ramb=unary_union([g.buffer(60) for g,p in V if 'Rambla' in p['nom_calle']]) # veredones de la rambla
VG=U([g for g in pickle.load(open(D+'pasto.pkl','rb')) if g.intersects(ZZ)]).intersection(unary_union([VER,ramb]))
duro=unary_union([cal,M,agua,playa,roca,grava])
ska=us(lambda t:'skat' in t.get('sport',''));pasp=unary_union([pea,ska]).difference(duro) # plazas y paseos pisados
can=us(lambda t:t.get('leisure')=='pitch' and t.get('sport')=='soccer').difference(duro);ten=us(lambda t:t.get('leisure')=='pitch' and t.get('sport')!='soccer' and 'skat' not in t.get('sport','') and t.get('surface')!='grass').difference(duro);are=us(lambda t:t.get('natural')=='sand' or t.get('golf')=='bunker').difference(duro);gre=us(lambda t:t.get('golf')=='green').difference(duro)
pas=unary_union([hier,VG,us(lambda t:t.get('leisure')=='golf_course')]).intersection(ZZ).difference(unary_union([duro,can,ten,are,gre]))
par=us(lambda t:t.get('name')=='Parque Rodó' and t.get('leisure')=='park');pas=unary_union([pas.difference(pasp.intersection(par)),hier.difference(unary_union([duro,can,ten,are,gre]))]);pas=make_valid(pas.difference(ska)).buffer(-.2).buffer(.2)
for n,g in(('cb_v_sig_espacios_publicos',pas),('agua',agua),('playa',playa),('roca',roca),('grava',grava),('canchas',can),('tenis',ten),('arena',are),('greens',gre)):guardar(n,[(p,{}) for p in partes(make_valid(g)) if p.area>3]);print('   m2',round(g.area))
E_=ZZ.difference(unary_union([duro,pas,can,ten,are,gre]));pl=make_valid(pasp.intersection(unary_union([VER,us(lambda t:t.get('leisure')=='recreation_ground' or t.get('landuse')=='recreation_ground'),par])).intersection(E_));guardar('paseo',[(p,{}) for p in partes(pl.buffer(-.3).buffer(.3)) if p.area>6])
E_=make_valid(E_.difference(pl));guardar('cb_v_sig_aceras',[(g,{}) for g in partes(E_.buffer(-.15).buffer(.15)) if g.area>3]);guardar('calzada',[(g,{}) for g in partes(cal.intersection(ZZ)) if g.area>3])
TR=sel(lambda t:t.get('leisure')=='bleachers');guardar('tribunas',[(g,dict(n=t.get('name'))) for t,g in TR])
NB=[(t,g) for t,g in sel(lambda t:'building' in t or t.get('name') in('Teatro de Verano Ramón Collazo',))];guardar('edificios_osm',[(g,{k:v for k,v in t.items() if k in('name','building','building:levels','attraction','tourism','height','roof:shape','amenity')}) for t,g in NB if g.intersects(Z)])
# edificios y árboles derivados; en los parques se usa la planta de OSM, que es más limpia
DE=pickle.load(open(D+'deriva.pkl','rb'));S=[];te=unary_union([g for t,g in TR]).buffer(4);CP=unary_union([VER]+[g for k,g in GR]).difference(M);io=0
for i,(pad,p) in enumerate(DE['sil']):
    if not p.intersects(ZZ) or p.intersection(te).area>.3*p.area or CP.contains(p.representative_point()):continue
    S.append((p,dict(gid=900000+i,padron=pad)))
EV=[];al=np.load(D+'alt40.npz');ts=STRtree([p for p,_ in S]);_S=[p for p,_ in S];cub=lambda p:sum(_S[j].intersection(p).area for j in ts.query(p))
for t,g in NB:
    for p in partes(g):
        if (CP.contains(p.representative_point()) or p.intersects(Z) and cub(p)<.2*p.area) and p.area>14 and not p.intersects(te) and t.get('building') not in('stadium',):S.append((Polygon(p.exterior),dict(gid=800000+io,padron=0,n=t.get('name'))));EV.append((800000+io,t.get('name'),round(p.area),[round(p.centroid.x-576150),round(6135250-p.centroid.y)]));io+=1
json.dump(EV,open(O+'edif_parque.json','w'));print('edificios de parque',io)
Sx=al['S'];x0,y1,q=float(al['x0']),float(al['y1']),float(al['q']);hay=lambda p:0<=int((y1-p.y)/q)<Sx.shape[0] and 0<=int((p.x-x0)/q)<Sx.shape[1] and np.isfinite(Sx[int((y1-p.y)/q),int((p.x-x0)/q)]);ns=0
for pad,g in parc:
    c=g.representative_point()
    if not hay(c) and 40<g.area<3000:
        for p in partes(g.buffer(-1.2 if g.area<250 else -2.5,join_style=2)):
            if p.area>25:S.append((Polygon(p.exterior),dict(gid=700000+ns,padron=pad,sup=1)));ns+=1
print('supuestos',ns);guardar('cb_v_sig_siluetas_mvd',S);A=[]
for x,y,h,c in DE['arb']:
    p=Point(x,y)
    if h<3.4 or c<1.3 or not ZZ.contains(p) or te.contains(p):continue
    if M.contains(p) and (c<2 or h<4.5):continue
    A.append((p,dict(altura=round(h,1),copa=round(c,1),nom_comun='')))
guardar('ssmm_v_sig_arboles',A)
json.dump([[x,y,t] for n in r.iter('node') for t in [{k.get('k'):k.get('v') for k in n.iter('tag')}] if t for x,y in [N[n.get('id')]] if ZZ.contains(Point(x,y))],open(O+'nodos.json','w'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.path import Path;from matplotlib.patches import PathPatch
f,a=plt.subplots(figsize=(17,36));a.set_facecolor('#4a86a8')
def pin(g,c):
    for q in partes(g):a.add_patch(PathPatch(Path.make_compound_path(Path(np.array(q.exterior.coords)[:,:2]),*[Path(np.array(h.coords)[:,:2]) for h in q.interiors]),fc=c,ec='none'))
for g,c in((E_,'#cbb'),(pl,'#dca'),(cal,'#333'),(pas,'#6a5'),(M,'#ddd'),(agua,'#39c'),(playa,'#fd9'),(roca,'#776'),(grava,'#a98'),(can,'#4c4'),(ten,'#c75'),(are,'#fe8'),(gre,'#9e7')):pin(g,c)
for p,k in S:pin(p,'#c66' if k['gid']>=900000 else '#63c' if k['gid']>=800000 else '#fa0')
[pin(g,'#a8a') for t,g in TR];a.plot([p.x for p,_ in A],[p.y for p,_ in A],'g.',ms=1.2);a.plot(*Z.exterior.xy,'r');b=Z.bounds;a.set_xlim(b[0]-50,b[2]+50);a.set_ylim(b[1]-50,b[3]+50);a.set_aspect('equal');f.tight_layout();f.savefig('/tmp/capas.png',dpi=70)
