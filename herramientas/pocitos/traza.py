# Pista de Pocitos: planta suave y perfil que pasa por arriba de lo que haya en el corredor
import pickle;from base import *
from scipy.interpolate import splprep,splev
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mx
P=[(292,-215),(297,-300),(322,-398),(395,-505),(500,-625),(610,-742),(715,-850),(790,-950),(815,-1050),(770,-1130),(680,-1165),(585,-1150),(480,-1107),(399,-1047),(319,-985),(238,-922),(157,-858),(80,-797),(0,-735),(-70,-665),(-118,-590),(-122,-505),(-70,-437),(5,-388),(95,-358),(170,-328),(228,-306),(256,-262),(263,-190),(262,-120),(262,-30),(266,60),(274,140),(300,205),(362,222),(408,180),(400,105),(352,35),(318,-50),(298,-130)]
R=pickle.load(open('alturas.pkl','rb'));BO=[(c[0],c[1]) for r in R for c in r[4]];TB=STRtree([b[0] for b in BO])
def curva(P,paso=2.,suav=3.):
    A=np.array(P+[P[0]],float);tck,_=splprep(A.T,s=len(P)*suav,per=1);u=np.linspace(0,1,6000,endpoint=False);x,z=splev(u,tck);s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))];L=s[-1]+np.hypot(x[0]-x[-1],z[0]-z[-1]);t=np.arange(0,L,L/round(L/paso));return np.stack([np.interp(t,s,x),np.interp(t,s,z)],1),L
AN=9.65 # medio ancho con baranda y aire, en metros reales
def perfil(Q,mdt,suma=0):
    n=len(Q);g=mdt(Q[:,0],Q[:,1]);g=np.where(np.isnan(g)|(g<-COTA),-COTA,g);t=np.roll(Q,-1,0)-np.roll(Q,1,0);t/=np.hypot(*t.T)[:,None];req=np.full(n,-99.)
    for i in range(n):
        a,b=Q[i]-t[i]*1.2,Q[i]+t[i]*1.2;r=LineString([a,b]).buffer(AN,cap_style='flat')
        for j in TB.query(r,predicate='intersects'):req[i]=max(req[i],BO[j][1])
    lo=np.maximum(g+9.5,-COTA+10);y=np.maximum(lo,req+4.6);return g,req,y
def centrar(Q,mdt,V=26):
    """corre la pista hacia el medio de la calle donde las fachadas aprietan; la curva alta de los extremos no se toca"""
    n=len(Q)
    for it in range(30):
        t=np.roll(Q,-4,0)-np.roll(Q,4,0);t/=np.hypot(*t.T)[:,None];N=np.stack([-t[:,1],t[:,0]],1);d=np.zeros(n)
        for i in range(n):
            if not CALLE(i,n):continue
            w=[]
            for sg in(1,-1):
                r=LineString([Q[i],Q[i]+N[i]*sg*V]).buffer(2.5);h=[BO[j][0].distance(Point(Q[i])) for j in TB.query(r,predicate='intersects') if BO[j][1]>YC(i)];w.append(min(h) if h else V)
            d[i]=(w[0]-w[1])/2 if min(w)<AN+2.5 else 0
        d=np.clip(d,-4,4);d=gf(d,8,mode='wrap');Q=Q+N*d[:,None]*.8
    return Q
CALLE=lambda i,n:.375<i/n<.53 or .665<i/n<.70
YC=lambda i:-8
def suavizar(y,req,g,p=.125,paso=2.):
    n=len(y);d=np.arange(n);d=np.minimum(d,n-d)*paso;w=y.copy();m=(np.ones(n)*-99)
    for it in range(60):
        e=np.array([np.max(np.roll(w,-i)-p*d) for i in range(n)]);s_=gf(e,16,mode='wrap');f=np.maximum(0,np.maximum(req+4.4,g+8.8)-s_)
        if f.max()<.05:break
        w=np.maximum(w,s_+0)+mx(f,15,mode='wrap')*1.05*(f.max()>0)*(mx(f,31,mode='wrap')>0)
    return s_
if __name__=='__main__':
    print('ok')
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    Q,L=curva(P);T=MDT();Q=centrar(Q,T);Q,L=curva([tuple(q) for q in Q[::9]],suav=.5);g,req,y0=perfil(Q,T);y=suavizar(y0,req,g);print('cortes',[(i,round(req[i])) for i in range(0,len(Q),6) if req[i]>g[i]+3 and (.33<i/len(Q)<.56 or .64<i/len(Q)<.85)]);np.save('traza.npy',np.c_[Q[:,0],y,Q[:,1]]);print('pendiente max',np.abs(np.diff(y)/2).max().round(3),'alto max',y.max().round(1));t=np.roll(Q,-3,0)-np.roll(Q,3,0);a=np.unwrap(np.arctan2(t[:,1],t[:,0]));k=np.abs(np.gradient(a))/2;print('largo real',round(L),'juego',round(L*1.3),'radio minimo',round(1/gf(k,4).max()))
    fig,ax=plt.subplots(2,1,figsize=(24,30),gridspec_kw=dict(height_ratios=[4,1]));A=ax[0];cm=plt.cm.turbo
    for r in R:
        for c in r[4]:
            for q in [c[0]]:
                h=c[1]-r[2];A.fill(*q.exterior.xy,color=cm(min(1,h/45)) if r[5] else '#ccc',ec='k',lw=.2)
    A.plot(*PER.exterior.xy,'m-',lw=2);A.plot(Q[:,0],Q[:,1],'k-',lw=3);A.fill(*LineString(Q).buffer(AN).exterior.xy,color='k',alpha=.15)
    for i in range(0,len(Q),50):A.text(*Q[i],str(i),color='w',fontsize=11,bbox=dict(fc='k'))
    for f in capa('cb_v_sig_espacios_publicos')+capa('cb_RocasRambla'):
        for p in polis(f['geometry']):A.fill(*p.exterior.xy,color='g',alpha=.2)
    A.set_xlim(-300,1150);A.set_ylim(290,-1260);A.set_aspect('equal');ax[1].plot(g,'g');ax[1].plot(np.where(req>-90,req,np.nan),'r.');ax[1].plot(y,'b-',lw=.7);ax[1].grid();ax[1].set_xticks(range(0,len(Q),50));plt.tight_layout();plt.savefig('/tmp/traza.png',dpi=52)
