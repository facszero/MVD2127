const r=R(),C=M.W().calle,CA=await import('./js/calle/calle.js');let s=77;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;const o={dentroMuro:0,fuera:0,auto:0,peaton:0,vueltas:0,max:0,eventos:{},zonas:{}};let st=0,tm=0,gas=1,x0=0,z0=0,q=0;
const L=[[-300,13,-365,38],[-560,-190,-640,-160],[-1195,-165,-1060,-215],[-900,250,-860,262],[-440,205,-500,228],[-700,-28,-760,0]];
for(const [x,z,X,Z] of L){r.x=x;r.z=z;r.yaw=r.yc=Math.atan2(Z-z,X-x);if(r.choca(x,z,r.yaw))r.salir();r.y=undefined;r.ubicar(1);r.yo.v=0;q=0;
for(let i=0;i<120*25;i++){if((tm-=1/120)<0){tm=.6+rnd()*1.6;st=rnd()<.45?0:(rnd()*2-1);gas=rnd()<.9?1:.2}
 let fr=0;if(q>1.2){fr=1;if(q>2.6)q=0}
 r.step(1/120,{gas:fr?0:gas,steer:fr?-st:st,brk:0,freno:fr});for(const e of r.ev)o.eventos[e[0]]=(o.eventos[e[0]]||0)+1;r.ev=[];
 if(Math.hypot(r.x-x0,r.z-z0)<.02)q+=1/120;else if(!fr)q=0;else q+=1/120;x0=r.x;z0=r.z;
 if(i%12==0){C.t+=.1;C.vida.flujo.at(C.t);C.barrio.mover(.1,C.vida.yo);if(C.ocupado(r.x,r.z,C.piso(r.x,r.z)+1))o.dentroMuro++;if(CA.fuera(r.x,r.z))o.fuera++;if(r.auto(r.x,r.z,r.yaw)?.[2]>.5)o.auto++;o.max=Math.max(o.max,r.yo.v)}}
 o.zonas[C.lugar(r.x,r.z)]=1}
let sol=0;for(let k=0;k<600;k++){C.barrio.mover(.1,null);const A=C.barrio.autos;for(let i=0;i<A.length;i++)for(let j=i+1;j<A.length;j++)if(Math.hypot(A[i][0]-A[j][0],A[i][1]-A[j][1])<A[i][3]+A[j][3]-1.5)sol++}o.autosEncimados=sol;return o
