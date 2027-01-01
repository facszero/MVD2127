# Capas de Tres Cruces con el formato que usa el generador (nombres de la Intendencia), hechas con IDE, Catastro y OpenStreetMap
import json,pickle,os,numpy as np,xml.etree.ElementTree as ET
from pyproj import Transformer
from shapely.geometry import shape,mapping,Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
D=os.environ.get('DATOS_TCR','/home/claude/datos/tcr/');O=D+'capas/';os.makedirs(O,exist_ok=True)
Z,Z2=pickle.load(open(D+'zona.pkl','rb'));ZZ=Z2.buffer(150);T=Transformer.from_crs(4326,32721,always_xy=True);r=ET.parse(D+'osm.xml').getroot();N={n.get('id'):T.transform(float(n.get('lon')),float(n.get('lat'))) for n in r.iter('node')}
WY={w.get('id'):({k.get('k'):k.get('v') for k in w.iter('tag')},[N[x.get('ref')] for x in w.iter('nd') if x.get('ref') in N]) for w in r.iter('way')};LN=[(t,LineString(p)) for t,p in WY.values() if len(p)>1]
def guardar(n,F):json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',geometry=mapping(g),properties=p) for g,p in F if not g.is_empty]),open(O+n+'.json','w'));print(n,len(F))
V=[(shape(f['geometry']),f['properties']) for f in json.load(open(D+'vias.json'))['features']]
sup=lambda p:not p['tunel'] and p['tipo']!='service'
def medio(p): # medio ancho de calzada según carriles
    if p['tipo']=='service':return 2.4
    c=float(p['carriles'] or 0)
    if p['tipo'].endswith('link'):return max(1,c or 1)*1.75+.5
    if c:return c*1.65+(.5 if c>=3 else 1.1)
    return 4.4 if p['sentido']!='yes' else 4.
NOM=lambda n:n.upper().replace('AVENIDA ','AV ').replace('BULEVAR ','BV ').replace('DOCTOR ','DR ').replace('GENERAL ','GRAL ').replace('DOCTORA ','DRA ')
guardar('cb_v_sig_vias',[(g,dict(nom_calle=NOM(p['nom_calle']),sentido=p['sentido'],m=medio(p),tipo=p['tipo'])) for g,p in V if sup(p) and g.intersects(ZZ)])
guardar('tuneles',[(g,dict(nom_calle=NOM(p['nom_calle']))) for g,p in V if p['tunel'] and g.intersects(ZZ)])
parc=[(int(f['properties']['PADRON']),shape(f['geometry']).buffer(0)) for f in json.load(open(D+'parcelas.json'))['features']]
GR=[(k,g) for k,g in parc if g.area>80000 and g.intersects(Z)];print('grandes',[(k,round(g.area),[round(v) for v in g.centroid.coords[0]]) for k,g in GR])
PA=unary_union([g.buffer(.25) for k,g in parc if not (g.area>80000 and g.intersects(Z))]).buffer(-.25)
man=[g for g in (PA.geoms if hasattr(PA,'geoms') else [PA]) if g.area>60 and g.intersects(ZZ)]
man=[Polygon(g.exterior) for g in man];guardar('cb_v_sig_manzanas_materializadas',[(g,{}) for g in man]);M=unary_union(man)
cal=unary_union([g.buffer(p['m'] if 'm' in p else medio(p),cap_style='round') for g,p in V if not p['tunel'] and g.intersects(ZZ) and (p['tipo']!='service' or p['servicio'] not in('driveway','parking_aisle') or 1)]).difference(M.buffer(1.4))
def cerr(c):return [Polygon(p).buffer(0) for t,p in WY.values() if len(p)>3 and p[0]==p[-1] and c(t)]
est=unary_union(cerr(lambda t:t.get('amenity')=='parking' and 'building' not in t)) # estacionamientos
pas=unary_union(cerr(lambda t:t.get('landuse')=='grass' or t.get('landuse')=='recreation_ground' and t.get('name') not in('Plaza de La Democracia','Plaza Genocidio Del Pueblo Armenio')))
# césped visto por infrarrojo en los predios grandes (Estadio, Clínicas, parque)
if not os.path.exists(D+'pasto.pkl'):
    from scipy import ndimage as nd;from rasterio import features;from affine import Affine
    G=np.load(D+'grilla.npz');C=G['C'][:,::4,::4].astype('f4');nv=nd.uniform_filter((C[3]-C[0])/(C[3]+C[0]+1),3);del C;H=np.nan_to_num(G['S'][::4,::4]-G['T'][::4,::4]);m=(nv>.16);m=nd.binary_closing(nd.binary_opening(m,iterations=2),iterations=4);af=Affine(.8,0,float(G['x0']),0,-.8,float(G['y1']));del G
    pickle.dump([shape(g).buffer(1.).buffer(-1.).simplify(.9) for g,v in features.shapes(m.astype('u1'),m,transform=af) if shape(g).area>45],open(D+'pasto.pkl','wb'))
VG=unary_union([g.buffer(0) for g in pickle.load(open(D+'pasto.pkl','rb'))]).intersection(unary_union([g for k,g in GR]));pas=unary_union([pas,VG]);cal=unary_union([cal,est.difference(M)])
pas=pas.intersection(ZZ).difference(cal).difference(M).buffer(-.2).buffer(.2);guardar('cb_v_sig_espacios_publicos',[(g,dict(nombre_espacio='',tipo_espacio_dto='PARQUE')) for g in pas.geoms if g.area>4])
E=ZZ.difference(M).difference(cal).difference(pas);guardar('cb_v_sig_aceras',[(g,{}) for g in E.buffer(-.15).buffer(.15).geoms if g.area>3]);guardar('calzada',[(g,{}) for g in (cal.intersection(ZZ).geoms) if g.area>3])
can=cerr(lambda t:t.get('leisure')=='pitch' and t.get('sport')=='soccer' or t.get('name')=='Club de Tiro');guardar('canchas',[(g,{}) for g in can if g.intersects(ZZ)])
def rel(c):
    R=[]
    for q in r.iter('relation'):
        t={k.get('k'):k.get('v') for k in q.iter('tag')}
        if c(t):
            f=lambda ro:unary_union([Polygon(WY[m.get('ref')][1]).buffer(0) for m in q.iter('member') if m.get('role')==ro and m.get('ref') in WY and len(WY[m.get('ref')][1])>3]);R.append((t,f('outer').difference(f('inner'))))
    return R
PI=rel(lambda t:t.get('leisure')=='track');guardar('pistas',[(g,dict(sport=t.get('sport'))) for t,g in PI]);guardar('agua',[(g,{}) for g in cerr(lambda t:t.get('amenity')=='fountain')])
guardar('senderos',[(g,dict(t=t['highway'])) for t,g in LN if t.get('highway') in('footway','path','pedestrian','steps','cycleway') and g.intersects(ZZ)])
TR=rel(lambda t:t.get('building') in('grandstand','stadium') or t.get('leisure')=='bleachers');guardar('tribunas',[(g,dict(n=t.get('name'),b=t.get('building'))) for t,g in TR])
for t,g in TR:print(t.get('name'),t.get('building'),round(g.area))
# edificios y árboles derivados
DE=pickle.load(open(D+'deriva.pkl','rb'));gr=STRtree([g for _,g in TR]);S=[]
CP=unary_union([g for k,g in GR]);te=unary_union([g for t,g in TR if g.area>20]).buffer(8)
for i,(pad,p) in enumerate(DE['sil']):
    if not p.intersects(ZZ) or p.intersection(te).area>.3*p.area:continue
    if CP.contains(p.representative_point()) and p.area<32:continue
    S.append((p,dict(gid=900000+i,padron=pad)))
# esquinas del fondo fuera de la hoja de alturas: un volumen supuesto por parcela
al=np.load(D+'alt40.npz');Sx=al['S'];x0,y1,q=float(al['x0']),float(al['y1']),.4;hay=lambda p:0<=int((y1-p.y)/q)<Sx.shape[0] and 0<=int((p.x-x0)/q)<Sx.shape[1] and np.isfinite(Sx[int((y1-p.y)/q),int((p.x-x0)/q)]);ns=0
for pad,g in parc:
    c=g.representative_point()
    if g.intersects(ZZ) and not hay(c) and 40<g.area<3000:
        b=g.buffer(-1.2 if g.area<250 else -2.5,join_style=2)
        for p in (b.geoms if hasattr(b,'geoms') else [b]):
            if p.geom_type=='Polygon' and p.area>25:S.append((Polygon(p.exterior),dict(gid=700000+ns,padron=pad,sup=1)));ns+=1
print('supuestos',ns);guardar('cb_v_sig_siluetas_mvd',S);A=[]
for x,y,h,c in DE['arb']:
    p=Point(x,y)
    if h<3.4 or c<1.3 or not ZZ.contains(p) or te.contains(p):continue
    if M.contains(p) and (c<2 or h<4.5):continue
    A.append((p,dict(altura=round(h,1),copa=round(c,1),nom_comun='')))
guardar('ssmm_v_sig_arboles',A)
json.dump([[x,y,t] for n in r.iter('node') for t in [{k.get('k'):k.get('v') for k in n.iter('tag')}] if t for x,y in [N[n.get('id')]] if ZZ.contains(Point(x,y))],open(O+'nodos.json','w'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,a=plt.subplots(figsize=(18,16));a.set_facecolor('#555')
def pin(g,c):
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        if q.geom_type=='Polygon':
            from matplotlib.path import Path;from matplotlib.patches import PathPatch
            a.add_patch(PathPatch(Path.make_compound_path(Path(np.array(q.exterior.coords)),*[Path(np.array(h.coords)) for h in q.interiors]),fc=c,ec='none'))
pin(E,'#cbb');pin(cal,'#333');pin(pas,'#6a5');pin(M,'#ddd');[pin(p,'#c66') for p,_ in S];[pin(g,'#4c4') for g in can];[pin(g,'#48c') for t,g in PI];[pin(g,'#a8a') for t,g in TR];a.plot([p.x for p,_ in A],[p.y for p,_ in A],'g.',ms=1.5);a.plot(*Z.exterior.xy,'r');b=Z.bounds;a.set_xlim(b[0]-50,b[2]+50);a.set_ylim(b[1]-50,b[3]+50);a.set_aspect('equal');f.tight_layout();f.savefig('/tmp/capas.png',dpi=80)
