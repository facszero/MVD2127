# Junta zonas chicas de un mapa en paquetes, para no pasar el tope de archivos del link. Uso: juntar.py <mapa> [MB por paquete, 2.6]
# Cada zona sigue bajándose por cercanía: las que comparten paquete son vecinas. Se corre después del empaquetado del barrio.
import json,sys,os,glob
R=os.environ.get('SALIDA','/home/claude/mvd2127')+'/mapa/';m=sys.argv[1];tope=float(sys.argv[2]) if len(sys.argv)>2 else 2.6
J=json.load(open(R+m+'.json'));D=[d for d in J['det']];assert all(len(d)<7 for d in D),'ya está junto'
T={d[0]:os.path.getsize(R+m+d[0]+'.json')/1e6 for d in D};c=lambda d:((d[1]+d[3])/2,(d[2]+d[4])/2);P=[]
for tipo in(1,0):
    L=sorted([d for d in D if (len(d)>5 and d[5] or 0)==tipo and T[d[0]]<tope*.62],key=lambda d:(c(d)[0]//1,c(d)[1]))
    while L:
        a=L.pop(0);g=[a];s=T[a[0]]
        while 1:
            x=sum(c(d)[0] for d in g)/len(g);z=sum(c(d)[1] for d in g)/len(g);k=[d for d in L if s+T[d[0]]<tope and (abs(c(d)[0]-x)+abs(c(d)[1]-z))<1500]
            if not k:break
            b=min(k,key=lambda d:abs(c(d)[0]-x)+abs(c(d)[1]-z));L.remove(b);g.append(b);s+=T[b[0]]
        if len(g)>1:P.append(g)
for i,g in enumerate(P):
    n='_P%d'%i;json.dump({d[0]:json.load(open(R+m+d[0]+'.json')) for d in g},open(R+m+n+'.json','w'),separators=(',',':'))
    for d in g:
        os.remove(R+m+d[0]+'.json')
        while len(d)<6:d.append(0)
        d.append(n)
json.dump(J,open(R+m+'.json','w'),separators=(',',':'));print(m,'paquetes',[len(g) for g in P],'archivos',len(glob.glob(R+m+'_*')))
