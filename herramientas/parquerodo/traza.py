# Pista de Parque Rodó: juegos, canteras, rambla, vuelta al faro, golf y Franzini; el perfil pasa por arriba de lo que haya
import pickle,re;from base import *
from scipy.interpolate import splprep,splev
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mx
R=pickle.load(open('alturas.pkl','rb'));SU=pickle.load(open('suelo.pkl','rb'));FL=SU['FL'];X0,Z0,NX,NZ=SU['g'];PX=pickle.load(open('hitos_extra.pkl','rb')) if os.path.exists('hitos_extra.pkl') else []
BO=[(c[0],c[1]) for r in R for c in r[4]];TB=STRtree([b[0] for b in BO]);AN=9.65
def suelo(x,z):
    u=np.clip((np.asarray(x)-X0)/4,0,NX-1.001);v=np.clip((np.asarray(z)-Z0)/4,0,NZ-1.001);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j
    return (FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b
PT=[(-262,-690),(-196,-560),(-236,-330),(-345,-95),(-398,205),(-250,368),(50,490),(300,655),(458,850),(478,1100),(446,1290),(470,1415),(514,1462),(570,1400),(597,1290),(566,1050),(500,770),(330,410),(180,70),(104,-260),(66,-470),(-6,-690),(-95,-770),(-195,-800)]
import json
if os.path.exists('planta.json'):PT=json.load(open('planta.json'))
_k=np.array(PT+PT[:1],float);tck,_=splprep(_k.T,s=len(PT)*2,per=1);_u=np.linspace(0,1,9000,endpoint=False);_x,_z=splev(_u,tck);_s=np.r_[0,np.cumsum(np.hypot(np.diff(_x),np.diff(_z)))];_L=_s[-1]+np.hypot(_x[0]-_x[-1],_z[0]-_z[-1]);_t=np.arange(0,_L,_L/round(_L/2));Q=np.stack([np.interp(_t,_s,_x),np.interp(_t,_s,_z)],1)
n=len(Q);t=np.roll(Q,-2,0)-np.roll(Q,2,0);t/=np.hypot(*t.T)[:,None];N=np.stack([-t[:,1],t[:,0]],1)
def libre(i,V=24):
    w=[]
    for sg in(1,-1):
        r=LineString([Q[i],Q[i]+N[i]*sg*V]).buffer(1.6);h=[BO[j][0].distance(Point(Q[i])) for j in TB.query(r,predicate='intersects') if BO[j][1]>suelo(*Q[i])+3.2];w.append(min(h) if h else V)
    return w
for it in range(25): # se centra en la calle donde las fachadas aprietan
    t=np.roll(Q,-4,0)-np.roll(Q,4,0);t/=np.hypot(*t.T)[:,None];N=np.stack([-t[:,1],t[:,0]],1);d=np.zeros(n)
    for i in range(n):
        w=libre(i)
        if min(w)>1 and min(w)<AN+1.5 and sum(w)>15:d[i]=(w[0]-w[1])/2
    d=gf(np.clip(d,-3,3),8,mode='wrap');Q=Q+N*d[:,None]*.7
ALT=[b[0] for b in BO if b[1]-suelo(*b[0].representative_point().coords[0])>16]+[Point(512.5,1433.6).buffer(6),Point(-180,-557.5).buffer(21)]
for it in range(40): # los edificios altos se esquivan, no se saltan
    t=np.roll(Q,-4,0)-np.roll(Q,4,0);t/=np.hypot(*t.T)[:,None];N=np.stack([-t[:,1],t[:,0]],1);d=np.zeros(n)
    for i in range(n):
        p_=Point(Q[i])
        for b in ALT:
            if b.distance(p_)<AN+1.2:
                from shapely.ops import nearest_points as np_
                c=np.array(np_(b,p_)[0].coords[0])-Q[i];sg=-np.sign(c@N[i]) or 1;e_=AN+1.2-b.distance(p_)
                if b.distance(p_)>2:d[i]=sg*max(abs(d[i]),e_*1.4)
    if not d.any():break
    Q=Q+N*gf(d,7,mode='wrap')[:,None]
tck,_=splprep(np.r_[Q[::7],Q[:1]].T,s=12,per=1);u=np.linspace(0,1,9000,endpoint=False);x,z=splev(u,tck);s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))];L=s[-1]+np.hypot(x[0]-x[-1],z[0]-z[-1]);tt=np.arange(0,L,L/round(L/2));Q=np.stack([np.interp(tt,s,x),np.interp(tt,s,z)],1);n=len(Q)
t=np.roll(Q,-2,0)-np.roll(Q,2,0);t/=np.hypot(*t.T)[:,None];N=np.stack([-t[:,1],t[:,0]],1);g=np.maximum(suelo(*Q.T),-21.);req=np.full(n,-99.);S=MDS();ES=Point(9e5,9e5);FR=Point(-40,-658)
for i in range(n):
    r=LineString([Q[i]-t[i]*1.2,Q[i]+t[i]*1.2]).buffer(AN,cap_style='flat')
    for j in TB.query(r,predicate='intersects'):req[i]=max(req[i],BO[j][1])
    if FR.distance(Point(Q[i]))<95:
        o=np.arange(-AN,AN+.1,.5);h=S(Q[i,0]+N[i,0]*o,Q[i,1]+N[i,1]*o);h=h[np.isfinite(h)];h=np.percentile(h,92);req[i]=max(req[i],h if h>g[i]+2 else -99)
    if ES.distance(Point(Q[i]))<160:
        o=np.arange(-AN,AN+.1,.5);h=S(Q[i,0]+N[i,0]*o,Q[i,1]+N[i,1]*o);h=h[np.isfinite(h)&(h<28.5)].max();req[i]=max(req[i],h if h>g[i]+1.5 and ES.distance(Point(Q[i]))<136 else -99)
req=np.where(req>g+2.4,req,-99);pp=np.array([.25 if ES.distance(Point(q_))<150 else .13 for q_ in Q])*2.;cs=np.r_[0,np.cumsum(pp)];TO=cs[-1];cs=cs[:-1];D2=np.abs(cs[:,None]-cs[None]);D2=np.minimum(D2,TO-D2);w=np.maximum(g+8.8,req+4.4)
for it in range(90):
    e=(w[None]-D2).max(1);y=gf(e,13,mode='wrap');f=np.maximum(0,np.maximum(req+4.4,g+8.6)-y)
    if f.max()<.05:break
    w=np.maximum(w,y)+mx(f,15,mode='wrap')*1.05
a=np.unwrap(np.arctan2(t[:,1],t[:,0]));k=np.abs(np.gradient(a))/2;np.save('traza.npy',np.c_[Q[:,0],y,Q[:,1]]);print('juego m',round(L*1.3),'radio min',round(1/gf(k,4).max()),'pend',np.abs(np.diff(y)/2).max().round(3),'sobre suelo',np.percentile(y-g,[5,50,95,100]).round(1),'con edificio debajo %',round(100*(req>-90).mean()),'')
j=int(np.argmax(y-g));print('más alto en',j,Q[j].round(),round(y[j]-g[j]),'req',req[j-6:j+7:3].round());print([(i*2,round(float(req[i]-g[i]))) for i in range(0,n,8) if req[i]>-90])
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fg,ax=plt.subplots(figsize=(12,26))
for r in R:
    if r[5]:
        for c in r[4]:ax.fill(*c[0].exterior.xy,color=plt.cm.turbo(min(1,(c[1]-r[2])/45)),lw=0)
ax.fill(*LineString(Q).buffer(AN).exterior.xy,color='k',alpha=.35);ax.plot(*PER.exterior.xy,'m')
for i in range(0,n,50):ax.text(*Q[i],str(i),fontsize=9,bbox=dict(fc='w',pad=1))
ax.set_aspect('equal');ax.invert_yaxis();fg.tight_layout();fg.savefig('/tmp/traza.png',dpi=72)
