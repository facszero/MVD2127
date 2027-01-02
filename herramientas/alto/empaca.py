# Transbordador y coche cama (modelos de Fernando en Meshy) -> mod/alto_flota.json: dos niveles de malla, color, luz propia y relieve
import numpy as np,json,base64,io
from PIL import Image
B=lambda a:base64.b64encode(a.tobytes()).decode();J={}
def img(im,q):
    b=io.BytesIO();im.save(b,'WEBP',quality=q,method=6);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
for k,L,frente in(('nave',70.,1),('coche',26.,-1)):
    o={'g':[]};lo=hi=None
    for l in(0,1):
        b=open(f'{k}.{l}.raw','rb').read();n,m=np.frombuffer(b[:8],'u4');V=np.frombuffer(b[8:8+n*32],'f4').reshape(-1,8);I=np.frombuffer(b[8+n*32:],'u4')
        R=lambda a:np.c_[-a[:,2]*frente,a[:,1],a[:,0]*frente]
        P=R(V[:,:3]);N=R(V[:,3:6])
        if l==0:lo,hi=P.min(0),P.max(0);esc=L/(hi[2]-lo[2])
        P=(P-[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2])*esc;e=[(hi[0]-lo[0])/2*esc*1.01,(hi[1]-lo[1])*esc*1.01,L/2*1.01]
        N/=np.maximum(np.linalg.norm(N,axis=1),1e-6)[:,None]
        o['ext']=[round(float(v),4) for v in e];o['g'].append({'p':B(np.round(np.clip(P/e,-1,1)*32767).astype('<i2')),'n':B(np.round(N*127).astype('i1')),'u':B(np.round(np.clip(V[:,6:8],0,1)*65535).astype('<u2')),'i':B(I.astype('<u2'))})
    c=Image.open(f'zip/{k}/c.png').convert('RGB');a=np.asarray(c.resize((1024,1024),Image.LANCZOS)).astype('f4');r,g,bl=a[...,0],a[...,1],a[...,2];s=lambda x,p,q:np.clip((x-p)/(q-p),0,1)
    E=np.zeros_like(a);cel=s(np.minimum(g,bl)-r,22,70)*s(np.maximum(g,bl),90,170);E+=cel[...,None]*[40,225,235]
    cal=s(r-bl,70,120)*s(r,150,210)*s(g,85,130);E+=cal[...,None]*[255,176,84]
    rojo=s(r-np.maximum(g,bl),95,140)*s(r,190,235)*(k=='nave');E+=rojo[...,None]*[255,40,26]
    if k=='coche':E+=(s(r-bl,22,45)*s(r,95,150)*(1-s(r,205,225))*s(g-bl,8,20)*s(40-(r-g),0,15))[...,None]*np.array([255,184,104])*.5
    o['t']={'c':img(c.resize((1024,1024),Image.LANCZOS),84),'e':img(Image.fromarray(np.clip(E,0,255).astype('u1')).resize((512,512)),80),'n':img(Image.open(f'zip/{k}/normal.png').convert('RGB').resize((1024,1024),Image.LANCZOS),78)}
    J[k]=o;print(k,o['ext'],{q:len(v)//1024 for q,v in o['t'].items()},[sum(map(len,g.values()))//1024 for g in o['g']])
json.dump(J,open('/home/claude/mvd2127/mod/alto.json','w'),separators=(',',':'))
