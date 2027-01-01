# Letras por puntos, muro cortina y ayudas para edificios modernos. Lo cargan los generadores después de hitos.py.
LET={'M':'10001 11011 10101 10101 10001 10001 10001','O':'01110 11011 10001 10001 10001 11011 01110','N':'10001 11001 11001 10101 10011 10011 10001','T':'11111 00100 00100 00100 00100 00100 00100','E':'11111 10000 10000 11110 10000 10000 11111','V':'10001 10001 10001 11011 01010 01110 00100','I':'01110 00100 00100 00100 00100 00100 01110','D':'11110 10011 10001 10001 10001 10011 11110'};LET={k:v.replace(' ','') for k,v in LET.items()}
OR={r[0]:r for r in AL};VZ=(168,196,214);VO=(96,128,156);AC=hx('9aa3a8')
LET.update({k:v.replace(' ','') for k,v in {'S':'01111 11000 11000 01110 00011 00011 11110','H':'10001 10001 10001 11111 10001 10001 10001','P':'11110 10011 10001 11110 10000 10000 10000','G':'01110 11001 10000 10111 10001 11001 01110','U':'10001 10001 10001 10001 10001 11011 01110','R':'11110 10011 10001 11110 10100 10010 10001','A':'00100 01110 11011 10001 11111 10001 10001','C':'01110 11001 10000 10000 10000 11001 01110',' ':'00000 00000 00000 00000 00000 00000 00000'}.items()})
def texto(C,x,y,t,u,col,n):
    for k,ch in enumerate(t):
        for f in range(7):
            j=0
            while j<5:
                if LET[ch][f*5+j]=='1':
                    a=j
                    while j<5 and LET[ch][f*5+j]=='1':j+=1
                    C.r4(x+(k*6+a)*u,x+(k*6+j)*u+.01,y+(6-f)*u,y+(7-f)*u+.01,29,col,n)
                else:j+=1
def anillos(p):
    p=orient(p);return [p.exterior.coords]+[h.coords for h in p.interiors] # el hueco va al revés: la cara mira al patio
def muro_vidrio(p,y0,y1,h=3.6,mod=2.6,col=VZ,banda=None,alto=.9,vuelo=.06,t=58,tope=1):
    """muro cortina: un paño de vidrio por módulo y piso, con antepecho o losa opcional"""
    f=max(1,round((y1-y0)/h));f=f if lod==0 or banda and alto/h>.3 and len(p.exterior.coords)<16 else max(1,f//4)
    for R_ in anillos(p):
        for a,b in zip(R_,R_[1:]):
            if np.hypot(a[0]-b[0],a[1]-b[1])<.12:continue
            C=Cara(a,b);n=max(1,round(C.L/mod));n=n if lod==0 else max(1,n//3)
            for k in range(f):
                ya,yb=y0+(y1-y0)*k/f,y0+(y1-y0)*(k+1)/f
                for i in range(n):C.r4(C.L*i/n,C.L*(i+1)/n,ya,yb,t,osc(col,1.12+.2*((i*7+k*13)%5)/4),v=(.42,1) if t==58 else (0,1))
                if t==58 and yb-ya<9:
                    for i in range(n): # oficinas con luz: franjas de ventanas encendidas al azar
                        if (i*31+k*17+int(C.L*7)+(i//3)*13+int(abs(C.o[0])))%9==0:C.r4(C.L*i/n+.08,C.L*(i+1)/n-.08,ya+(yb-ya)*.42,ya+(yb-ya)*.86,29,(172,142,92),.07)
                if t==58 and yb-ya>=9: # de lejos: las mismas luces, en menos planos
                    for i in range(n):
                        for r_ in range(4):
                            if (i*31+k*17+r_*7+int(C.L*7)+int(abs(C.o[0])))%6==0:u_=C.L/n/3;xa=C.L*i/n+u_*((i+r_+k)%3);C.r4(xa+.08,xa+u_-.08,ya+(yb-ya)*(r_+.42)/4,ya+(yb-ya)*(r_+.86)/4,29,(172,142,92),.09)
                if banda:
                    if vuelo>.2 and lod==0:pass
                    elif lod==0:C.caja(0,C.L,ya,ya+alto,vuelo,banda,lados=0,abajo=int(vuelo>.3))
                    else:C.r4(0,C.L,ya,ya+(yb-ya)*alto/h,2,banda,.05)
    if banda and vuelo>.2 and lod==0: # losa volada continua, con las esquinas cerradas
        Q=p.buffer(vuelo,join_style=2,mitre_limit=2).simplify(.05)
        for k in range(f):
            ya=y0+(y1-y0)*k/f
            for R_ in anillos(Q):
                for a,b in zip(R_,R_[1:]):
                    if np.hypot(a[0]-b[0],a[1]-b[1])>.05:C=Cara(a,b);C.r4(0,C.L,ya,ya+alto,2,banda)
            techo(Q,ya+alto,osc(banda,1.02))
            if k:techo(Q,ya,osc(banda,.72))
    if tope:techo(p,y1,hx('9c9a94'))
def cara_s(p):return [Cara(a,b) for a,b in zip(orient(p).exterior.coords,orient(p).exterior.coords[1:]) if np.hypot(a[0]-b[0],a[1]-b[1])>.3]
def cuad(p,m=0):return orient(p.minimum_rotated_rectangle.buffer(-m,join_style=2) if m else p.minimum_rotated_rectangle)
def grandes(g,a=400):return sorted([(c[1],c[0]) for c in OR[g][4][1:] if c[0].area>a],key=lambda k:-k[1].area)
