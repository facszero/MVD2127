# Ejes y calzadas desde OpenStreetMap, con el formato de las capas de la Intendencia
import xml.etree.ElementTree as ET,json,pickle,collections
from pyproj import Transformer
from shapely.geometry import LineString,mapping,Polygon,Point
T=Transformer.from_crs(4326,32721,always_xy=True);r=ET.parse('osm.xml').getroot();N={n.get('id'):T.transform(float(n.get('lon')),float(n.get('lat'))) for n in r.iter('node')}
Z,Z2=pickle.load(open('zona.pkl','rb'));Z3=Z2.buffer(150);F=[];uso=collections.Counter();W=[]
for w in r.iter('way'):
    t={k.get('k'):k.get('v') for k in w.iter('tag')};nd=[x.get('ref') for x in w.iter('nd') if x.get('ref') in N]
    if t.get('highway') in('motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street','primary_link','secondary_link','tertiary_link','service','busway') and len(nd)>1 and LineString([N[a] for a in nd]).intersects(Z3):W.append((t,nd));uso.update(nd)
c=collections.Counter()
for t,nd in W:
    k=[0]+[i for i in range(1,len(nd)-1) if uso[nd[i]]>1]+[len(nd)-1]
    for a,b in zip(k,k[1:]):
        g=LineString([N[x] for x in nd[a:b+1]]);c[t['highway'],t.get('oneway'),t.get('lanes')]+=g.length
        F.append(dict(type='Feature',geometry=mapping(g),properties=dict(nom_calle=t.get('name') or 'S/D',tipo=t['highway'],sentido=t.get('oneway'),carriles=t.get('lanes'),ancho=t.get('width'),sup=t.get('surface'),servicio=t.get('service'),tunel=t.get('tunnel'),puente=t.get('bridge'),capa=t.get('layer'))))
json.dump(dict(type='FeatureCollection',features=F),open('vias.json','w'));print(len(F));[print(k,round(v)) for k,v in c.most_common(25)]
print('tunel/puente',[(f['properties']['nom_calle'],f['properties']['tunel'],f['properties']['puente'],f['properties']['capa'],[round(a) for a in LineString(f['geometry']['coordinates']).bounds]) for f in F if f['properties']['tunel'] or f['properties']['puente'] or f['properties']['capa']])
