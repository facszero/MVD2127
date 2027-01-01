# Casas comunes: color, materiales, porches, garajes, cercos y alumbrado. Lo ejecutan gen_poc.py y gen_pra.py después de nucleo.py.
# Necesita del generador: suelo(x,z), SU (cal, ace), tr, I, P, W, circ y lod/sec.
import collections
_lin=lambda s:tuple(int(255*(v/255)**1.5) for v in bytes.fromhex(s))
REVOQUE=[_lin(s) for s in 'f6f3ea f4ecdc f2e6d0 efe9e0 f3e3c6 ecd9b4'.split()]
COLOR=[_lin(s) for s in 'e8b866 dfa253 ecca86 cf7a56 c0654a dd9168 e5a48e dd958a a5bb90 86a68c bfcb9f 95b5c8 7699b2 aec7d2 a8a49a b9a98f a2564e d8c27a c98d6a 8fa6a0'.split()]
LADRI=(238,218,204)
def color_casa(rn):return REVOQUE[int(rn.integers(len(REVOQUE)))] if rn.random()<.36 else COLOR[int(rn.integers(len(COLOR)))]
TIPO.update({'casa':(3.3,3.0,3.4,1.4,1.5,(52,20),2,'marco'),'casona':(3.7,3.2,3.2,1.2,1.9,(20,8),2,'balcon marco cornisa'),'quinta':(4.4,3.9,3.3,1.2,2.4,(20,8),2,'balcon marco cornisa balaustrada pretil'),
 'casaL':(3.3,3.0,3.4,1.4,1.5,(52,20),4,'marco'),'casonaL':(3.7,3.2,3.2,1.2,1.9,(20,8),4,'marco cornisa'),'casaP':(3.3,3.0,3.4,1.5,1.5,(52,14),3,'marco')})
for _k in('casa','casona','quinta','casaL','casonaL','casaP'):LEJ[_k]=(24,3,2)
CASAS=('casa','casona','quinta','casaL','casonaL','casaP')
def material(tp,rn): # revoque, ladrillo visto o piedra
    u=rn.random()
    if tp=='casa':return 'casaL' if u<.15 else 'casaP' if u<.22 else tp
    if tp=='casona':return 'casonaL' if u<.13 else tp
    return tp
def color_de(tp,rn):return LADRI if TIPO[tp][6]==4 else tuple(min(255,int(v*1.02)) for v in _lin('ece0cc')) if TIPO[tp][6]==3 else color_casa(rn)
lejos_de=lambda tp,c:(168,92,70) if TIPO[tp][6]==4 else c # de lejos el ladrillo es un color
ENTRADAS=[];PORCHES=[];CUENTA=collections.Counter()
def libre_hasta(C,x,tope=10.,i0=None): # metros libres desde la pared hasta la vereda, o nada si hay otro edificio en el medio
    for d in np.arange(.4,tope,.4):
        p=C.p(x,0,d);pt=Point(p[0],p[2])
        if SU['ace'].contains(pt):return float(d)
        if SU['cal'].contains(pt) or any(I[j]!=i0 for j in tr.query(pt,predicate='within')):return None
    return None
def casa_frente(fr,tp,rn,c,area,i0):
    # fr: frentes a la calle (largo, cara, suelo, techo). Se elige el más largo que dé a la vereda
    global lod
    for L,C,ys,y1 in sorted(fr,key=lambda f:-f[0])[:3]:
        if L<5.2 or y1-ys<2.7:continue
        m=C.p(L/2,0,.4)
        if circ.distance(Point(m[0],m[2]))<12.5:continue
        lado=1 if rn.random()<.5 else -1;u=rn.random();xg=L/2+lado*(L/2-1.75);D=libre_hasta(C,xg,10.,i0) if L>6.4 and u<.46 else None
        if D is not None: # garaje: portón, marco y entrada de cemento
            yg=min(suelo(*C.p(xg,0,.3)[::2]),ys+.5);h=min(2.45,y1-yg-.35);w=1.35;pc=[(228,226,220),(150,104,72),(104,112,108),(196,188,170),(92,70,56)][int(rn.integers(5))]
            for lod in(0,1):
                C.r4(xg-w,xg+w,yg,yg+h,46,pc,.2)
                if lod==0:C.caja(xg-w-.2,xg-w,yg,yg+h+.2,.27,(236,232,224),lados=1,abajo=0);C.caja(xg+w,xg+w+.2,yg,yg+h+.2,.27,(236,232,224),lados=1,abajo=0);C.caja(xg-w-.2,xg+w+.2,yg+h,yg+h+.24,.3,(236,232,224))
                n=max(1,int(D//3)+1)
                for k in range(n):
                    a,b=D*k/n,D*(k+1)/n;A,B,E_,F_=C.p(xg-w,0,b),C.p(xg+w,0,b),C.p(xg+w,0,a),C.p(xg-w,0,a);q(*[(v[0],suelo(v[0],v[2])+.19,v[2]) for v in(A,B,E_,F_)],2,(150,146,138))
            lod=0;a,b=C.p(xg,0,0),C.p(xg,0,D+1.2);ENTRADAS.append(LineString([(a[0],a[2]),(b[0],b[2])]));CUENTA['garajes']+=1
        # porche: techo de tejas o losa sobre dos columnas, del otro lado del garaje
        wp=min(4.2,L*.42);xp=L/2-lado*(L/2-wp/2-.5) if D is not None else L*(.5 if rn.random()<.4 else .34);prof=float(rn.uniform(1.6,2.2));Dp=libre_hasta(C,xp,10.,i0)
        if Dp and Dp>prof+.7 and y1-ys>2.9 and rn.random()<.62:
            yp=suelo(*C.p(xp,0,.8)[::2]);yt=min(yp+2.75,y1-.35);teja=rn.random()<.62;ct=osc(hx('b5583a'),rn.uniform(.85,1.05)) if teja else (232,228,218);cc=(240,236,228) if rn.random()<.7 else osc(c,.9)
            for lod in(0,1):
                x0,x1=xp-wp/2,xp+wp/2;ya=yt+(.62 if teja else .2)
                q(C.p(x0-.15,yt,prof+.2),C.p(x1+.15,yt,prof+.2),C.p(x1+.15,min(ya,y1-.05),0),C.p(x0-.15,min(ya,y1-.05),0),5 if teja else 2,ct);q(C.p(x0-.15,yt-.16,prof+.2),C.p(x1+.15,yt-.16,prof+.2),C.p(x1+.15,yt,prof+.2),C.p(x0-.15,yt,prof+.2),2,cc)
                if lod==0:
                    q(C.p(x0,yt-.16,0),C.p(x1,yt-.16,0),C.p(x1,yt-.16,prof+.2),C.p(x0,yt-.16,prof+.2),2,osc(cc,.75));C.caja(x0,x1,yp-.2,yp+.2,prof,(176,120,98) if teja else (190,186,176),abajo=0)
                    for xx in(x0+.15,x1-.15):v=C.p(xx,0,prof-.1);cubo(v[0],v[2],np.arctan2(C.r[1],C.r[0]),.24,.24,yp,yt-.1,3 if rn.random()<.3 else 2,cc)
                    for s0 in(x0-.15,x1+.15):q(C.p(s0,yt-.16,0),C.p(s0,yt-.16,prof+.2),C.p(s0,yt,prof+.2),C.p(s0,min(ya,y1-.05),0),2,osc(cc,.9))
                    v=C.p(xp,0,prof*.5);cubo(v[0],v[2],0,.28,.28,yt-.34,yt-.16,29,(255,224,170))
            lod=0;PORCHES.append((yp-1,yt,[tuple(map(float,C.p(a,0,b)[::2])) for a,b in((x0,0),(x1,0),(x1,prof),(x0,prof))]));CUENTA['porches']+=1
        if rn.random()<.3 and TIPO[tp][6]==2:C.caja(0,L,ys-.4,ys+.85,.1,(214,204,188),63,lados=0);CUENTA['zocalos de piedra']+=1
        return
def chimenea(p,y1,alto,rn):k=p.representative_point();cubo(k.x+rn.uniform(-1,1),k.y+rn.uniform(-1,1),0,.7,.7,y1,y1+alto+1.1,4,(225,205,190))
CERCOS=[]
def cerco(c0,c1,u,cm,gran=False,hondo=0): # un tramo de frente: 0..1 elige reja, muro o ligustro
    global lod;C=Cara(c0,c1)
    if C.L<.6:return
    ym=(suelo(*c0)+suelo(*c1))/2;hh=.6 if u<.5 else 1.75 if u<.68 else .45;tot=ym+(2.05 if gran else 1.65)
    C.caja(0,C.L,ym-.4,ym+hh,.14,cm,2,n0=-.14,lados=0,abajo=0);C.r4(0,C.L,ym-.4,ym+hh,2,osc(cm,.9),-.14)
    lod=1;C.r4(0,C.L,ym-.4,ym+hh,2,cm);lod=0
    if u<.5:C.r4(0,C.L,ym+hh,tot,48,(210,214,208),0,u=(0,1));cubo(c0[0],c0[1],np.arctan2(C.r[1],C.r[0]),.34,.34,ym-.3,tot+.1,2,cm)
    elif u>=.68:
        for n_ in(-.3,.3):C.r4(0,C.L,ym+hh-.1,ym+1.5,56,(150,196,120),n_,u=(.2,.8),v=(.2,.95))
        C.caja(0,C.L,ym+.3,ym+1.2,.26,(58,92,44),2,n0=-.26,lados=1)
    v=[C.p(0,0,.16)[::2],C.p(C.L,0,.16)[::2],C.p(C.L,0,-.16)[::2],C.p(0,0,-.16)[::2]];CERCOS.append((ym-1,ym+1.7,[tuple(map(float,k)) for k in v]))
def columna_luz(x,z,ex,ez,alto=8.2,brazo=2.2):
    global lod;y=suelo(x,z);ve=hx('26342f')
    for lod in(0,1):
        rev(x,z,[(.2,y-.1),(.12,y+.7),(.07,y+alto)],ve,6 if lod==0 else 4);q((x,y+alto-.1,z),(x+ex*brazo,y+alto+.3,z+ez*brazo),(x+ex*brazo,y+alto+.4,z+ez*brazo),(x,y+alto,z),2,ve);cubo(x+ex*brazo,z+ez*brazo,np.arctan2(ez,ex),.9,.36,y+alto+.2,y+alto+.34,29,(255,240,214))
    lod=0
