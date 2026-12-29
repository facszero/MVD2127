from dec import *; import cv2
x0,z0,x1,z1=-700,-800,1700,500
H=np.full((z1-z0,x1-x0),-99,np.float32); T=[]
for m in mallas():
    if m['lod']!=0 or m['k']=='mob' or m['zona']==4: continue
    T.append(m['p'][m['I']].reshape(-1,3,3))
    if m['k'] in('0',) : pass
T=np.concatenate(T); T=T[np.argsort(T[:,:,1].max(1))]; print(len(T))
for t in T: cv2.fillConvexPoly(H,np.round((t[:,[0,2]]-[x0,z0])).astype(np.int32),float(t[:,1].max()))
np.save('H.npy',H)
v=np.clip(H,-20,80); im=cv2.applyColorMap(((v+20)*2.55).astype(np.uint8),cv2.COLORMAP_TURBO); im[H<-90]=0
for x,_,z in [(p[0],0,p[2]) for p in raw['traj']]: im[int(z-z0),int(x-x0)]=(255,255,255)
for x in range(-600,1700,200): cv2.putText(im,str(x),(x-x0,20),0,.5,(255,255,255)); cv2.line(im,(x-x0,24),(x-x0,34),(255,255,255))
for z in range(-700,500,100): cv2.putText(im,str(z),(2,z-z0),0,.5,(255,255,255))
cv2.imwrite('mapa.png',im)
J,_=glb(); print([ (x['name'],x.get('mesh')) for x in J['nodes']],J.get('materials'),[{k:J['accessors'][v]['count'] for k,v in p['attributes'].items()} for m in J['meshes'] for p in m['primitives']],[(J['accessors'][p['attributes']['POSITION']]['min'],J['accessors'][p['attributes']['POSITION']]['max'],J['accessors'][p['attributes']['POSITION']]) for m in J['meshes'] for p in m['primitives']][:4], J.get('extensionsUsed'))
print(raw['widths'][0]['desde'],[(w['desde'],w['hasta'],w['entre_huellas_m']) for w in raw['widths']]); print(raw['traj'][::60])
