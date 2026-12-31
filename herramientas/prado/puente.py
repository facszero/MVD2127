# Viaducto transitable: eje, altura del tablero cada 3 m, rampas de acceso y anillo de tránsito
import pickle,numpy as np;from shapely.geometry import LineString,Point
from viaducto import VIA
W_=5.9;INI,FIN=-14.,14.
_c=list(VIA.coords);_u=lambda a,b:np.subtract(b,a)/np.hypot(*np.subtract(b,a))
EJE=LineString([tuple(np.array(_c[0])-_u(_c[0],_c[1])*60)]+_c+[tuple(np.array(_c[-1])+_u(_c[-2],_c[-1])*60)])
def marco(s): # punto y normal hacia la derecha del sentido a Lucas Obes; las quiebres se redondean
    a,b=EJE.interpolate(s+56),EJE.interpolate(s+64);c=EJE.interpolate(s+60);u=np.array([b.x-a.x,b.y-a.y]);u/=np.hypot(*u);return np.array([c.x,c.y]),np.array([-u[1],u[0]])
def perfil(suelo):
    H=pickle.load(open('hitos.pkl','rb'));T=np.concatenate([n[4] for n in H['N'] if n[0]==-1 and n[3]==0]);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);U=T[abs(n[:,1])>.8*np.linalg.norm(n,axis=1)];A,B,C=U[:,0],U[:,1],U[:,2]
    def alt(x,z):
        d=(B[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,2]-C[:,2]);d=np.where(abs(d)<1e-9,1e-9,d);l1=((B[:,2]-C[:,2])*(x-C[:,0])+(C[:,0]-B[:,0])*(z-C[:,2]))/d;l2=((C[:,2]-A[:,2])*(x-C[:,0])+(A[:,0]-C[:,0])*(z-C[:,2]))/d;k=(l1>=0)&(l2>=0)&(l1+l2<=1);h=(l1*A[:,1]+l2*B[:,1]+(1-l1-l2)*C[:,1])[k];return h.max() if len(h) else np.nan
    L=VIA.length;S=[*np.arange(INI,L,3),L,*np.arange(L+3,L+FIN+.1,3)];R=[]
    gm=lambda s:max(suelo(*(marco(s)[0]+marco(s)[1]*o)) for o in np.arange(-5.9,6,1.9))
    tab=lambda s:np.nanmedian([alt(*(marco(s)[0]+marco(s)[1]*o)) for o in(-3.4,-1.7,1.7,3.4)])
    a,b=9.,L-.6;ha,hb=tab(a),tab(b);i0,i1=gm(INI)+.03,gm(L+FIN)+.03
    for s in S:
        c,n=marco(s)
        if s<a:k=(s-INI)/(a-INI);h=max(gm(s)+.03,i0+(ha-i0)*k)
        elif s>b:k=(s-b)/(L+FIN-b);h=max(gm(s)+.03,hb+(i1-hb)*k)
        else:h=tab(s)
        R.append([s,*c,h+.02,*n])
    return R,a,b
def anillo():
    P=[];L=VIA.length;p=lambda s,o:tuple(marco(s)[0]+marco(s)[1]*o)
    P+=[p(s,2.7) for s in np.arange(-12,L+7,3)]
    m,r=(2.7-9.0)/2,(2.7+9.0)/2;P+=[p(L+8+r*np.sin(t),m+r*np.cos(t)) for t in np.linspace(.15,np.pi-.15,9)]
    P+=[p(s,float(np.interp(s,[70,95,375,395],[-9,-7.5,-7.5,-9]))) for s in np.arange(L+7,-13,-3)]
    m,r=(2.7-9.0)/2,(2.7+9.0)/2;P+=[p(-14-r*np.sin(t),m-r*np.cos(t)) for t in np.linspace(.15,np.pi-.15,9)]
    return P
