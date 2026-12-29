import fs from 'fs';import sharp from 'sharp';import {MeshoptSimplifier as S} from 'meshoptimizer';await S.ready;
const AZ=[0.13,0.5,1],TQ=[0.1,0.95,0.88],WA=[1,0.86,0.6],RO=[1,0.06,0.03],PM=(l,z=1)=>l.flatMap(p=>[p,[p[0],-p[1],...p.slice(2)]]);
// L: largo real en metros. pods: [x,z,rx,rz] · gris: disco pintado gris/liso (se le dibuja el patrón) · fr/tr: [z,y,rz,ry] faros y traseras · rej: rejillas turquesa
const D={
 taxi:{L:4.485,c:AZ,pods:PM([[-55,29,22,19],[55,29,22,19]]),lo:.45,fr:[[26,-4,6.5,7]],tr:[[27,-8,4,7]],rej:1},
 patrullero:{L:4.07,c:AZ,pods:PM([[-58,34,23,20],[55,34,23,20]]),fr:[[25,-5,7,7]],tr:[[23,-4,5,7]],rej:1},
 omnibus:{L:10,c:AZ,pods:PM([[-59,22,15,13],[0,22,15,13],[58,21,15,13]]),lo:.4,fr:[[23,-6,3,3],[18,-6,3,3]],tr:[[21,-3,3.5,8]],rej:1},
 vespa:{L:1.77,c:TQ,pods:[[-71,0,19,17],[62,0,21,19]],gris:.45,fr:[[0,15,10,10]],tr:[[0,-44,9,7]],xf:-20},
 chevette:{L:4.1,c:TQ,pods:PM([[-62,26,13,7],[56,26,13,7]]),gris:.3,fr:[[31,-4,7.5,6]],tr:[[28,-5,14,6]],rej:1},
 escort:{L:4.06,c:TQ,pods:PM([[-64,32,12,7],[64,32,12,7]]),gris:.35,fr:[[27,-8,8,4.5],[13.5,-7.5,4,4]],tr:[[32,-8,10,5]],rej:1},
 fiat:{L:3.856,c:TQ,pods:PM([[-67,22,13,9],[67,22,13,9]]),gris:.4,fr:[[23,-8,6,6]],tr:[[27,-9,10,4]],rej:1},
 r5:{L:3.66,c:TQ,pods:PM([[-62,29,13,11],[62,29,16,11]]),gris:.3,fr:[[27,-4,9,5.5],[28,-21,5,3]],tr:[[32,1,5,9]],rej:1},
 indio:{L:4.1,c:[0.12,0.68,1],pods:PM([[-70,42,22,21],[58,42,22,21]]),fr:[[30,-7,6,6]],tr:[[33,-7,4,6]]},
 mehari:{L:3.52,c:TQ,pods:PM([[-66,34,12,11],[72,34,12,11]]),gris:.4,fr:[[21,-11,5.5,5.5]],tr:[[25,-12,5,6]]},
 gol:{L:3.81,c:AZ,pods:PM([[-60,37,22,21],[60,37,22,21]]),lo:.4,fr:[[24,1,9,4.5]],tr:[[30,1,9,5]]},
 lechero:{L:6.4,c:AZ,pods:PM([[16,20,14,14],[82,20,14,14]]),fr:[],tr:[]},
 wanderbus:{L:4.95,c:AZ,pods:PM([[-62,27,11,11],[25,27,11,11]]),lo:.35,fr:[[19,-14,5,5]],tr:[],mot:PM([[8,27],[-13,27]]).map(([y,z])=>[92,y,z,7.5])},
 cruiser:{L:8.2,c:TQ,pods:PM([[-50,31,8,6],[55,30,12,8]]),lo:.3,fr:[[16,-4,5,5],[19,-22,4,4],[0,15,5,5]],tr:[],mot:[[93,-26,16,5],[93,-26,-16,5]]},
 ambu:{L:5.2,c:AZ,pods:PM([[-64.7,31.8,14,14],[51.2,31.7,14,14]]),lo:.32,fr:[],tr:[]},
 azure:{L:5.4,c:AZ,pods:[],fr:[[25,-30,4.5,4.5]],tr:[],mot:[[88,-22,0,13]]},
};
const sm=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)};
const only=process.argv.slice(2);for(const k of ['cruiser','wanderbus','azure','ambu'])D[k+'L']=D[k];
for(const id of only.length?only:Object.keys(D)){const d=D[id],F=id,on=/^(cruiser|wanderbus|azure|ambu)/.test(id),B0=id.replace(/L$/,''),b=fs.readFileSync(`chk/mod/${id}.0.raw`),[n,m]=new Uint32Array(b.buffer.slice(b.byteOffset,b.byteOffset+8)),V=new Float32Array(b.buffer.slice(b.byteOffset+8,b.byteOffset+8+n*32)),I=new Uint32Array(b.buffer.slice(b.byteOffset+8+n*32));
 // raster UV: posición/normal por texel (1024) y cobertura (2048)
 const R=1024,Px=new Float32Array(R*R*6),cov1=new Uint8Array(R*R),R2=2048,cov=new Uint8Array(R2*R2);
 const ras=(R,f)=>{for(let t=0;t<m;t+=3){const [a,b,c]=[I[t],I[t+1],I[t+2]],u=i=>V[i*8+6]*R,v=i=>(1-V[i*8+7])*R,x0=u(a),y0=v(a),x1=u(b),y1=v(b),x2=u(c),y2=v(c),A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(Math.abs(A)<1e-9)continue;const e=.6;for(let y=Math.max(0,Math.floor(Math.min(y0,y1,y2)-e));y<=Math.min(R-1,Math.max(y0,y1,y2)+e);y++)for(let x=Math.max(0,Math.floor(Math.min(x0,x1,x2)-e));x<=Math.min(R-1,Math.max(x0,x1,x2)+e);x++){const X=x+.5,Y=y+.5,w1=((X-x0)*(y2-y0)-(x2-x0)*(Y-y0))/A,w2=((x1-x0)*(Y-y0)-(X-x0)*(y1-y0))/A,w0=1-w1-w2,k=-.6/Math.max(1,Math.sqrt(Math.abs(A)));if(w0>=k&&w1>=k&&w2>=k)f(y*R+x,a,b,c,w0,w1,w2)}}};
 ras(R,(q,a,b,c,w0,w1,w2)=>{cov1[q]=1;for(let k=0;k<6;k++)Px[q*6+k]=V[a*8+k]*w0+V[b*8+k]*w1+V[c*8+k]*w2});ras(R2,q=>{cov[q]=1});
 const dil=(buf,ch,R,cov,it)=>{const c=Uint8Array.from(cov);let fr=[];for(let q=0;q<R*R;q++)if(c[q])fr.push(q);for(let k=0;k<it;k++){const nx=[];for(const q of fr){const x=q%R;for(const [e,ok] of [[q-1,x>0],[q+1,x<R-1],[q-R,q>=R],[q+R,q<R*R-R]])if(ok&&!c[e]){c[e]=1;for(let j=0;j<ch;j++)buf[e*ch+j]=buf[q*ch+j];nx.push(e)}}fr=nx}return buf};
 const raw=async(f,R)=>{const r=await sharp(f).resize(R,R).removeAlpha().raw().toBuffer({resolveWithObject:true});return [r.data,r.info.channels]};
 const [C]=await raw(on?`chk/mod/${F}_c.png`:`chk/mod/${id}.jpg`,R2);dil(C,3,R2,cov,14);await sharp(C,{raw:{width:R2,height:R2,channels:3}}).webp({quality:86,smartSubsample:true}).toFile(`/home/claude/mvd/mod/${id}_c.webp`);
 const [N]=await raw(`chk/mod/${id}_n.png`,R);dil(N,3,R,cov1,8);await sharp(N,{raw:{width:R,height:R,channels:3}}).webp({quality:88,smartSubsample:true}).toFile(`/home/claude/mvd/mod/${id}_n.webp`);
 const [Mt,cm]=await raw(`chk/mod/${id}_m.png`,R),[Ro,cr]=await raw(`chk/mod/${id}_r.png`,R),O=Buffer.alloc(R*R*3);for(let q=0;q<R*R;q++){O[q*3+1]=Ro[q*cr];O[q*3+2]=Mt[q*cm]}dil(O,3,R,cov1,8);await sharp(O,{raw:{width:R,height:R,channels:3}}).webp({quality:84,smartSubsample:true}).toFile(`/home/claude/mvd/mod/${id}_o.webp`);
 const [c1]=await raw(on?`chk/mod/${F}_c.png`:`chk/mod/${id}.jpg`,R),E=Buffer.alloc(R*R*3);let ex=null;if(B0==='azure')[ex]=await raw(`chk/mod/${F}_ex.png`,R);
 let ymin=1e9,ymax=-1e9,xm=1e9,xM=-1e9,zm=0;for(let i=0;i<n;i++){ymin=Math.min(ymin,V[i*8+1]);ymax=Math.max(ymax,V[i*8+1]);xm=Math.min(xm,V[i*8]);xM=Math.max(xM,V[i*8]);zm=Math.max(zm,Math.abs(V[i*8+2]))}
 for(let q=0;q<R*R;q++){if(!cov1[q])continue;const r=c1[q*3],g=c1[q*3+1],bl=c1[q*3+2],L=Math.max(r,g,bl)/255,[x,y,z,nx,ny,nz]=Px.subarray(q*6,q*6+6);const o=[0,0,0],add=(c,w)=>{for(let k=0;k<3;k++)o[k]+=c[k]*w};
  for(const [px,pz,rx,rz] of d.pods){const u=(x-px)/rx,v=(z-pz)/rz,e=Math.hypot(u,v);if(e<1&&ny<-.3&&y<ymin+(ymax-ymin)*.3){let w;const an=Math.atan2(v,u);if(d.gris){w=sm(d.gris,d.gris+.18,L)*(.42+.58*sm(-.2,.6,Math.sin(e*19)))*(Math.abs(Math.sin(an*4))<.09&&e>.3?.15:1)*(e<.2?.3:1)}else w=sm(d.lo??.42,.85,L)*sm(12,60,bl-r)*(.65+.35*sm(-.3,.7,Math.sin(e*22)));add(d.c,w);add([.5,.75,.8],w*w*.12)}}
  if(d.rej&&Math.abs(nz)>.35&&y<4&&g>r+28&&bl>r+28&&Math.abs(g-bl)<(id==='omnibus'?26:55)&&L>.3)add(TQ,sm(28,80,g-r)*.9);
  for(const [fz,fy,rz,ry] of d.fr)if(nx<-.15&&x<(d.xf??-45)&&Math.abs(Math.abs(z)-fz)<rz&&Math.abs(y-fy)<ry){const e=Math.hypot((Math.abs(z)-fz)/rz,(y-fy)/ry);if(L>.5&&r-bl<110)add(WA,sm(.5,.85,L)*(1-sm(.75,1.15,e))*.95);else if(r>150&&g>60&&bl<90)add([1,.5,.08],.6)}
  for(const [fz,fy,rz,ry] of d.tr)if(nx>.15&&x>45&&Math.abs(Math.abs(z)-fz)<rz&&Math.abs(y-fy)<ry&&r>100&&g<r*.72&&bl<r*.6)add(g>r*.35?[1,.42,.05]:RO,(g>r*.35?.4:.85)*sm(90,190,r));
  if(id==='taxi'&&y>33.5){if(bl>r+50)add([.1,.25,1],1);else if(L>.7)add(WA,.5)}
  if(id==='patrullero'&&y>33&&r>120&&g<r*.5)add(RO,.9);
  if(id==='omnibus'&&y>24&&y<33&&nx<-.3&&x<-80&&Math.abs(z)<16&&L>.4)add(WA,sm(.4,.75,L)*.8);if(id==='omnibus'&&y>27&&nx>.3&&x>80&&r>140&&g<r*.5)add(RO,.8);
  if(B0==='wanderbus'&&x>62&&nx>-.4&&Math.min(Math.hypot(Math.abs(z)-27,y-8),Math.hypot(Math.abs(z)-27,y+13))<11&&bl>r+60&&bl>120)add(AZ,sm(60,130,bl-r));
  if(B0==='cruiser'){if(r>130&&g<r*.62&&bl>g+25&&Math.abs(nz)>.3)add([1,.12,.5],sm(130,200,r));if(g>r+70&&bl>r+70&&L>.55)add(TQ,sm(.55,.8,L))}
  if(B0==='ambu'&&ny>-.6&&y>ymin+9){if(r>205&&g>42&&g<r*.62&&bl<g+30)add(RO,sm(42,85,g)*1.1);if(bl>r+55&&bl>165)add(AZ,sm(55,95,bl-r));if(r>185&&g>r*.68&&bl<g-38)add([1,.66,.25],sm(185,235,r)*.75)}
  if(id==='lechero'&&x<-80&&bl>r+40&&L>.4&&y>5)add(AZ,1);
  if(ex)for(let k=0;k<3;k++)o[k]+=ex[q*3+k]/255;
  if(B0==='azure'&&x>55&&Math.hypot(z,y+22)<15&&nx>.1&&r>70&&r>bl+15)add([1,.45,.1],sm(70,170,r));
  for(let k=0;k<3;k++)E[q*3+k]=Math.min(255,Math.pow(Math.min(1,o[k]),1/2.2)*255)}
 dil(E,3,R,cov1,8);await sharp(E,{raw:{width:R,height:R,channels:3}}).webp({quality:82,smartSubsample:true}).toFile(`/home/claude/mvd/mod/${id}_e.webp`);await sharp(E,{raw:{width:R,height:R,channels:3}}).png().toFile(`chk/mod/${id}_e.png`);
 // geometría: ejes del juego (+z adelante, +x izquierda), metros reales, base en y=0
 const k=d.L/(xM-xm),xc=(xm+xM)/2,P=(x,y,z)=>[z*k,(y-ymin)*k,-(x-xc)*k],ext=[zm*k,(ymax-ymin)*k,d.L/2];
 const lod=(I)=>{const re=new Int32Array(n).fill(-1),o=[],ii=new Uint16Array(I.length);for(let i=0;i<I.length;i++){if(re[I[i]]<0){re[I[i]]=o.length;o.push(I[i])}ii[i]=re[I[i]]}if(o.length>65535)throw 'v';const p=new Int16Array(o.length*3),nn=new Int8Array(o.length*3),u=new Uint16Array(o.length*2);o.forEach((s,i)=>{const q=P(V[s*8],V[s*8+1],V[s*8+2]);for(let j=0;j<3;j++)p[i*3+j]=Math.round(q[j]/ext[j]*32767);const N=[V[s*8+5],V[s*8+4],-V[s*8+3]],l=Math.hypot(...N)||1;for(let j=0;j<3;j++)nn[i*3+j]=Math.round(N[j]/l*127);for(let j=0;j<2;j++)u[i*2+j]=Math.round(Math.min(1,Math.max(0,V[s*8+6+j]))*65535)});const B=a=>Buffer.from(a.buffer).toString('base64');return {p:B(p),n:B(nn),u:B(u),i:B(ii)}};
 const pp=new Float32Array(n*3),aa=new Float32Array(n*5);for(let i=0;i<n;i++){pp.set(V.subarray(i*8,i*8+3),i*3);aa.set(V.subarray(i*8+3,i*8+8),i*5)}let [I1,er]=on?[I,0]:S.simplifyWithAttributes(I,pp,3,aa,5,[.3,.3,.3,.5,.5],null,36000,1,[]);if(!on&&(er>.03||I1.length>40000))[I1,er]=S.simplifyWithAttributes(I,pp,3,aa,5,[.2,.2,.2,.3,.3],null,36000,1,['Permissive']);
 const hex=c=>'#'+c.map(v=>Math.round(Math.pow(v,1/2.2)*255).toString(16).padStart(2,'0')).join('');
 const J={on:on?1:undefined,L:d.L,ext:ext.map(v=>+v.toFixed(5)),luz:hex(d.c),pods:d.pods.map(([x,z,rx,rz])=>{let y=1e9;for(let i=0;i<n;i++)if(Math.hypot((V[i*8]-x)/rx,(V[i*8+2]-z)/rz)<.9)y=Math.min(y,V[i*8+1]);const q=P(x,y,z);return [...q,rz*k*.9,rx*k*.9].map(v=>+v.toFixed(3))}),mot:(d.mot||[]).map(([x,y,z,r])=>[...P(x,y,z),r*k].map(v=>+v.toFixed(3)))};if(on){const M='/home/claude/mvd/mod/';if(F!==B0){fs.renameSync(`${M}${F}_e.webp`,`${M}${B0}_x.webp`);fs.writeFileSync(`${M}${B0}_1.json`,JSON.stringify({...J,g:lod(I)}));for(const [k,z,q] of [['c',1024,84],['n',1024,86],['o',512,80],['x',512,82]]){await sharp(k==='x'?`${M}${B0}_x.webp`:`${M}${F}_${k}.webp`).resize(z,z).webp({quality:q,smartSubsample:true}).toFile(`${M}${B0}_${k==='x'?'e':k}1.webp`)}for(const k of ['c','n','o'])fs.unlinkSync(`${M}${F}_${k}.webp`);fs.unlinkSync(`${M}${B0}_x.webp`)}else fs.writeFileSync(`${M}${id}.json`,JSON.stringify({...J,g:lod(I)}));console.log(F,'horneado');continue}
 fs.writeFileSync(`/home/claude/mvd/mod/${id}.json`,JSON.stringify({...J,g:lod(I)}));fs.writeFileSync(`/home/claude/mvd/mod/${id}_1.json`,JSON.stringify({...J,g:lod(I1)}));for(const [k,z,q] of [['c',1024,82],['n',512,84],['o',512,80],['e',512,80]])await sharp(`/home/claude/mvd/mod/${id}_${k}.webp`).resize(z,z).webp({quality:q,smartSubsample:true}).toFile(`/home/claude/mvd/mod/${id}_${k}1.webp`);
 console.log(id,[ext[0]*2,ext[1],ext[2]*2].map(v=>v.toFixed(2)).join("x"),'lod1',I1.length/3|0,er.toFixed(3));}
