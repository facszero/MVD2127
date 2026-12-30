import xml.etree.ElementTree as ET,re,pickle;from base import *
from pyproj import Transformer
TR=Transformer.from_crs(4326,32721,always_xy=True);N={};W={};NT={}
for f in glob.glob(B+'osm_*.xml'):
    r=ET.parse(f).getroot()
    for n in r.iter('node'):
        e,m=TR.transform(float(n.get('lon')),float(n.get('lat')));N[n.get('id')]=(e-ESTE,NORTE-m);t={a.get('k'):a.get('v') for a in n.iter('tag')}
        if t:NT[n.get('id')]=t
    for w in r.iter('way'):W[w.get('id')]=([a.get('ref') for a in w.iter('nd')],{a.get('k'):a.get('v') for a in w.iter('tag')})
R=pickle.load(open('alturas.pkl','rb'));TS=STRtree([r[1] for r in R])
def gid(x,z,d=6):
    j=TS.query(Point(x,z),predicate='dwithin',distance=d);
    if not len(j):return None
    k=min(j,key=lambda q:R[q][1].distance(Point(x,z)));r=R[k];return r[0],[round(v) for v in r[1].centroid.coords[0]],round(r[1].area),[round(c[1]-r[2],1) for c in r[4]][:6],r[5]
if __name__=='__main__':
    Q=[('casabo','juan benito blanco',640,655),('casabo2','21 de setiembre',3058,3062),('antuna','antu',2950,2960),('reborati','antu',2876,2884),('bello','antu',2786,2790),('diago','diago',785,793),('ramblahotel','rep',811,819),('pilar','boulevard espa',2990,3000),('yriart','berro',966,972),('lamas','lamas',2700,2990),('towers','ellauri',989,993),('darnaud','boulevard espa',2739,2743),('perotti','ellauri',1150,1154),('williman','avenida brasil',2914,2918),('escuela','avenida brasil',2961,2965),('mastil','avenida brasil',3103,3107),('guayaqui','guayaqu',3432,3440),('guayaqui2','rep',1087,1095),('pocitos','barreiro',3356,3364),('malecon','rep',1350,1356),('malecon2','benito blanco',3250,3266),('pitta','gandhi',629,637),('pilar2','rep',900,960)]
    A=[(t['addr:street'],t['addr:housenumber'],*N[i]) for i,t in NT.items() if 'addr:housenumber' in t and 'addr:street' in t]+[(t['addr:street'],t['addr:housenumber'],*np.mean([N[a] for a in nd if a in N],0)) for i,(nd,t) in W.items() if 'addr:housenumber' in t and 'addr:street' in t]
    for n,s,a,b in Q:
        for st,nu,x,z in A:
            m=re.match(r'\d+',nu)
            if m and s in st.lower() and a<=int(m.group())<=b:print(n,st,nu,round(x),round(z),gid(x,z))
    for d,it in((0,[(i,t,N[i]) for i,t in NT.items()]),(1,[(i,t,tuple(np.mean([N[a] for a in nd if a in N],0))) for i,(nd,t) in W.items()])):
        for i,t,c in it:
            if re.search(r'etras|World Trade|Pittam|San Juan Bautista|Malec|Rambla Hotel|Mástil|Pilar|Panamericano|Kib|Towers|Escuela .*Brasil|Trouville|Monteviedo|Muelle|Embajada de (Rusia|Italia)|Yacht|Punta',t.get('name','')) and 'highway' not in t:print(t.get('name'),{k:v for k,v in t.items() if k in('amenity','tourism','building','height','building:levels','natural')},[round(v) for v in c],gid(*c))
