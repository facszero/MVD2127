# Propuesta de circuito: planta suave y perfil por encima de lo que haya en el corredor (alturas de 20 cm)
import numpy as np,pickle
from scipy.interpolate import splprep,splev
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mx,map_coordinates
G=np.load('grilla.npz');x0,y1,q=float(G['x0']),float(G['y1']),float(G['q']);S=G['S'][::2,::2].astype('f4');T=G['T'][::2,::2].astype('f4');V=np.load('mascaras.npz')['veg'][::2,::2];q*=2
import json
from shapely.geometry import LineString,Point
from shapely.ops import unary_union,nearest_points
_V=json.load(open('vias.json'))['features']
def eje(nom,pts,cond=lambda p:True):
    L=[LineString(f['geometry']['coordinates']) for f in _V if f['properties']['nom_calle']==nom and not f['properties']['tunel'] and not f['properties']['tipo'].endswith('link')];r=[]
    for x,y in pts: # promedio de las dos calzadas cuando hay separador
        p=Point(x,y);c=sorted((l.distance(p),nearest_points(l,p)[0]) for l in L if l.distance(p)<45);k=[c[0][1]]+[g for d,g in c[1:] if 5<g.distance(c[0][1])<30][:1];r.append((np.mean([g.x for g in k]),np.mean([g.y for g in k])))
    return r
P=[(576325,6138035)]+eje('Bulevar General Artigas',[(576305,6138140),(576290,6138275)])+[(576318,6138392),(576415,6138462)]+eje('Avenida 8 de Octubre',[(576505,6138555),(576580,6138660),(576650,6138765),(576700,6138838)])+[(576752,6138872)]+eje('Avenida General José Garibaldi',[(576830,6138848),(576930,6138805),(577035,6138755)])+[(577125,6138704),(577230,6138625),(577320,6138540),(577372,6138440),(577395,6138355),(577440,6138285),(577440,6138215),(577385,6138170),(577300,6138180),(577215,6138235),(577130,6138290),(577040,6138310),(576950,6138285),(576912,6138200),(576945,6138105),(576925,6138062),(576880,6138072),(576830,6138130),(576760,6138162)]+eje('Avenida Doctor Luis Morquio',[(576680,6138125),(576590,6138105),(576480,6138062)])+[(576405,6138022),(576352,6138008)]
def curva(P,paso=2.,suav=2.):
    A=np.array(P+[P[0]],float);tck,_=splprep(A.T,s=len(P)*suav,per=1);u=np.linspace(0,1,8000,endpoint=False);x,z=splev(u,tck);s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))];L=s[-1]+np.hypot(x[0]-x[-1],z[0]-z[-1]);t=np.arange(0,L,L/round(L/paso));return np.stack([np.interp(t,s,x),np.interp(t,s,z)],1),L
Q,L=curva(P);n=len(Q);t=np.roll(Q,-2,0)-np.roll(Q,2,0);t/=np.hypot(*t.T)[:,None];N=np.stack([-t[:,1],t[:,0]],1);AN=9.65
o=np.arange(-AN,AN+.1,.4);K=Q[:,None]+N[:,None]*o[None,:,None];i=((y1-K[...,1])/q).astype(int);j=((K[...,0]-x0)/q).astype(int);s=S[i,j];g=np.nanmedian(T[i,j],1);v=V[i,j];edi=np.where(v|~np.isfinite(s),-99,s);h=np.sort(edi,1)[:,-4];arb=np.where(v,s,-99).max(1)
req=np.where(h>g+2.2,h,-99);libre=(h<g+2.2)
def suav(req,g,p=.13,paso=2.):
    d=np.arange(n);d=np.minimum(d,n-d)*paso;w=np.maximum(g+8.8,req+4.4);
    for it in range(80):
        e=np.array([np.max(np.roll(w,-a)-p*d) for a in range(n)]);s_=gf(e,16,mode='wrap');f=np.maximum(0,np.maximum(req+4.4,g+8.8)-s_)
        if f.max()<.05:break
        w=np.maximum(w,s_)+mx(f,15,mode='wrap')*1.05
    return s_
y=suav(req,g);a=np.unwrap(np.arctan2(t[:,1],t[:,0]));k=np.abs(np.gradient(a))/2
print('largo real',round(L),'juego',round(L*1.3),'radio min',round(1/gf(k,4).max()),'pend',np.abs(np.diff(y)/2).max().round(3),'altura sobre suelo',np.percentile(y-g,[5,50,95,100]).round(1),'libre a nivel de calle %',round(100*libre.mean()))
from shapely.geometry import LinearRing;_z=pickle.load(open('zona.pkl','rb'))[0];print('pista fuera del límite m',round(LinearRing(Q).buffer(AN).difference(_z).area/19.3));np.savez('traza0.npz',Q=Q,y=y,g=g,req=req)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
Z,Z2=pickle.load(open('zona.pkl','rb'));C=G['C'][:3,::4,::4];C=np.moveaxis(C,0,-1);e=[x0,x0+C.shape[1]*.8,y1-C.shape[0]*.8,y1]
f,ax=plt.subplots(2,1,figsize=(14,14.5),gridspec_kw=dict(height_ratios=[5.2,1]));A=ax[0];A.imshow(C,extent=e);A.plot(*Z.exterior.xy,color='#ff3b3b',lw=2,label='Límite para manejar');c=np.r_[Q,Q[:1]];A.plot(*c.T,color='k',lw=9,alpha=.55);A.plot(*c.T,color='#21e6ff',lw=5,label='Carrera propuesta')
for r in range(25,n,90):A.annotate('',xy=Q[(r+9)%n],xytext=Q[r],arrowprops=dict(arrowstyle='-|>',color='#ffe14d',lw=3,mutation_scale=24))
A.plot(*Q[0],'o',color='w',ms=13,mec='k');
for m,X,Y in [('Largada · Obelisco',576150,6137965),('Terminal',576160,6138410),('8 de Octubre',576470,6138730),('Garibaldi',576930,6138865),('Hospital de Clínicas',577500,6138720),('Estadio Centenario',577560,6138300),('Pista de Atletismo',577010,6138190),('Morquio',576600,6138060)]:A.text(X,Y,m,color='w',fontsize=12,weight='bold',ha='center',bbox=dict(fc='#000a',ec='none',pad=3))
b=Z.bounds;A.set_xlim(b[0]-60,b[2]+60);A.set_ylim(b[1]-60,b[3]+60);A.axis('off');A.legend(loc='upper right',fontsize=12)
B=ax[1];d=np.arange(n)*2;B.fill_between(d,0,g-g.min(),color='#7a8b5a',label='Terreno');B.plot(d,np.where(req>-90,req-g.min(),np.nan),'.',color='#d33',ms=3,label='Edificios en el camino');B.plot(d,y-g.min(),color='#0bd',lw=2.5,label='Pista');B.set_xlabel('metros reales desde la largada');B.set_ylabel('altura (m)');B.legend(ncol=3,loc='upper right');B.set_xlim(0,d[-1]);B.grid(alpha=.3);B.set_ylim(0,None)
f.text(.01,.005,'Ortofoto y alturas: IDE Uruguay. Trazado propio.',fontsize=9);f.tight_layout();f.savefig('carrera_tres_cruces.png',dpi=90)
