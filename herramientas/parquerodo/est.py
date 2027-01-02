import glob,numpy as np,xml.etree.ElementTree as ET,pickle
from pyproj import Transformer
T=Transformer.from_crs(4326,32721,always_xy=True);N={};W={};R={}
for f in sorted(glob.glob('/home/claude/datos/rodo/osm_*.xml')):
    for e in ET.parse(f).getroot():
        if e.tag=='node':N[e.get('id')]=(float(e.get('lon')),float(e.get('lat')),{t.get('k'):t.get('v') for t in e.findall('tag')})
        elif e.tag=='way':W[e.get('id')]=([n.get('ref') for n in e.findall('nd')],{t.get('k'):t.get('v') for t in e.findall('tag')})
        elif e.tag=='relation':R[e.get('id')]=([(m.get('type'),m.get('ref'),m.get('role')) for m in e.findall('member')],{t.get('k'):t.get('v') for t in e.findall('tag')})
k=list(N);x,y=T.transform([N[i][0] for i in k],[N[i][1] for i in k]);P={i:(a,b) for i,a,b in zip(k,x,y)}
pickle.dump((P,{i:N[i][2] for i in k if N[i][2]},W,R),open('/home/claude/w/rodo/osm.pkl','wb'))
print(len(P),len(W),len(R))
from collections import Counter
c=Counter()
for i,(r,t) in W.items():
    if 'building' in t:c['ed']+=1
    if 'highway' in t and t.get('name'):c[t['name']]+=1
print(c['ed'],[a for a,b in c.most_common(160)])
for i,(m,t) in R.items():
    if t.get('boundary') or t.get('place'):print(t.get('name'),t.get('admin_level'),t.get('boundary'),len(m))
for i,(r,t) in list(W.items())+[(i,([],t)) for i,(m,t) in R.items()]:
    if t.get('leisure') in('park','golf_course','stadium','pitch') and t.get('name') or t.get('tourism') or 'faro' in t.get('name','').lower() or t.get('historic'):
        q=[P[a] for a in r if a in P];print(t.get('name'),t.get('leisure') or t.get('tourism') or t.get('historic'),np.round(np.mean(q,0)) if q else '')
