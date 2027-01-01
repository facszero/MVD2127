# Pista de Tres Cruces: la planta aprobada por Fernando y un perfil que pasa por arriba de los edificios y las tribunas
import pickle,re;from base import *
from scipy.interpolate import splprep,splev
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mx
R=pickle.load(open('alturas.pkl','rb'));SU=pickle.load(open('suelo.pkl','rb'));FL=SU['FL'];X0,Z0,NX,NZ=SU['g'];PX=pickle.load(open('hitos_extra.pkl','rb')) if os.path.exists('hitos_extra.pkl') else []
BO=[(c[0],c[1]) for r in R for c in r[4]];TB=STRtree([b[0] for b in BO]);AN=9.65
def suelo(x,z):
    u=np.clip((np.asarray(x)-X0)/4,0,NX-1.001);v=np.clip((np.asarray(z)-Z0)/4,0,NZ-1.001);i,j=u.astype(int),v.astype(int);a,b=u-i,v-j
    return (FL[j,i]*(1-a)+FL[j,i+1]*a)*(1-b)+(FL[j+1,i]*(1-a)+FL[j+1,i+1]*a)*b
q=np.load(D_+'traza0.npz')['Q'];Q=np.stack([q[:,0]-ESTE,NORTE-q[:,1]],1)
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
ALT=[b[0] for b in BO if b[1]-suelo(*b[0].representative_point().coords[0])>16]+[Point(-555,485).buffer(5),Point(-526,68).buffer(2.5),Point(-600,249).buffer(5),Point(617,108).buffer(5)]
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
t=np.roll(Q,-2,0)-np.roll(Q,2,0);t/=np.hypot(*t.T)[:,None];N=np.stack([-t[:,1],t[:,0]],1);g=suelo(*Q.T);req=np.full(n,-99.);S=MDS();ES=Point(508,172)
for i in range(n):
    r=LineString([Q[i]-t[i]*1.2,Q[i]+t[i]*1.2]).buffer(AN,cap_style='flat')
    for j in TB.query(r,predicate='intersects'):req[i]=max(req[i],BO[j][1])
    if ES.distance(Point(Q[i]))<160:
        o=np.arange(-AN,AN+.1,.5);h=S(Q[i,0]+N[i,0]*o,Q[i,1]+N[i,1]*o);h=h[np.isfinite(h)&(h<28.5)].max();req[i]=max(req[i],h if h>g[i]+1.5 and ES.distance(Point(Q[i]))<136 else -99)
req=np.where(req>g+2.4,req,-99);pp=np.array([.25 if ES.distance(Point(q_))<150 else .13 for q_ in Q])*2.;cs=np.r_[0,np.cumsum(pp)];TO=cs[-1];cs=cs[:-1];D2=np.abs(cs[:,None]-cs[None]);D2=np.minimum(D2,TO-D2);w=np.maximum(g+8.8,req+4.4)
for it in range(90):
    e=(w[None]-D2).max(1);y=gf(e,13,mode='wrap');f=np.maximum(0,np.maximum(req+4.4,g+8.6)-y)
    if f.max()<.05:break
    w=np.maximum(w,y)+mx(f,15,mode='wrap')*1.05
a=np.unwrap(np.arctan2(t[:,1],t[:,0]));k=np.abs(np.gradient(a))/2;np.save('traza.npy',np.c_[Q[:,0],y,Q[:,1]]);print('juego m',round(L*1.3),'radio min',round(1/gf(k,4).max()),'pend',np.abs(np.diff(y)/2).max().round(3),'sobre suelo',np.percentile(y-g,[5,50,95,100]).round(1),'con edificio debajo %',round(100*(req>-90).mean()),'min cancha',(y-g)[[ES.distance(Point(p))<50 for p in Q]].min().round(1))
j=int(np.argmax(y-g));print('más alto en',j,Q[j].round(),round(y[j]-g[j]),'req',req[j-6:j+7:3].round());print([(i*2,round(float(req[i]-g[i]))) for i in range(0,n,8) if req[i]>-90])
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fg,ax=plt.subplots(figsize=(18,12))
for r in R:
    if r[5]:
        for c in r[4]:ax.fill(*c[0].exterior.xy,color=plt.cm.turbo(min(1,(c[1]-r[2])/45)),lw=0)
ax.fill(*LineString(Q).buffer(AN).exterior.xy,color='k',alpha=.35);ax.plot(*PER.exterior.xy,'m')
for i in range(0,n,50):ax.text(*Q[i],str(i),fontsize=9,bbox=dict(fc='w',pad=1))
ax.set_aspect('equal');ax.invert_yaxis();fg.tight_layout();fg.savefig('/tmp/traza.png',dpi=72)
