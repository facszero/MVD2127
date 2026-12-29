// FBX de Meshy -> malla liviana indexada (cache cruda .bin) ; uso: conv.mjs fbx salida
import fs from 'fs';
globalThis.window=globalThis;globalThis.document={createElementNS:()=>({addEventListener(){},removeEventListener(){},set src(v){}})};console.warn=()=>{};
const {FBXLoader}=await import('three/examples/jsm/loaders/FBXLoader.js');const {MeshoptSimplifier:S}=await import('meshoptimizer');await S.ready;
const [,,f,out,...tg]=process.argv;const b=fs.readFileSync(f);let g=new FBXLoader().parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),'');g.updateMatrixWorld(true);let M;let nm=0;g.traverse(o=>{if(o.isMesh){M=o;nm++}});
const G=M.geometry.applyMatrix4(M.matrixWorld);const P=G.attributes.position.array,N=G.attributes.normal.array,U=G.attributes.uv.array,n=P.length/3;
const map=new Map(),idx=new Uint32Array(n),src=[];const kk=new Int32Array(5);
// soldadura por posición+uv
const H=new Int32Array(1<<23).fill(-1),nx=[];const eq=(a,b)=>P[a*3]===P[b*3]&&P[a*3+1]===P[b*3+1]&&P[a*3+2]===P[b*3+2]&&Math.abs(U[a*2]-U[b*2])<1e-6&&Math.abs(U[a*2+1]-U[b*2+1])<1e-6;
const fb=new Float32Array(3),ib=new Int32Array(fb.buffer);
for(let i=0;i<n;i++){fb[0]=P[i*3];fb[1]=P[i*3+1];fb[2]=P[i*3+2];let h=(Math.imul(ib[0],73856093)^Math.imul(ib[1],19349663)^Math.imul(ib[2],83492791));h=(h^(h>>>15))&((1<<23)-1);let j=H[h];while(j>=0&&!eq(src[j],i))j=nx[j];if(j<0){j=src.length;src.push(i);nx.push(H[h]);H[h]=j}idx[i]=j}
const m=src.length,p=new Float32Array(m*3),a=new Float32Array(m*5);for(let i=0;i<m;i++){const s=src[i];for(let k=0;k<3;k++){p[i*3+k]=P[s*3+k];a[i*5+k]=N[s*3+k]}a[i*5+3]=U[s*2];a[i*5+4]=U[s*2+1]}
const bb=[1e9,1e9,1e9,-1e9,-1e9,-1e9];for(let i=0;i<m;i++)for(let k=0;k<3;k++){bb[k]=Math.min(bb[k],p[i*3+k]);bb[k+3]=Math.max(bb[k+3],p[i*3+k])}
console.log(out,'mallas',nm,'tri',n/3|0,'vert',m,'bb',bb.map(v=>v.toFixed(1)).join());
let I=idx;tg.map(Number).forEach((t,L)=>{let [r,e]=S.simplifyWithAttributes(I,p,3,a,5,[.35,.35,.35,.6,.6],null,t*3,1,['Permissive'].slice(1));let mode='';if(r.length>t*3*1.25){[r,e]=S.simplifyWithAttributes(I,p,3,a,5,[.2,.2,.2,.3,.3],null,t*3,1,['Permissive']);mode='perm'}
const re=new Int32Array(m).fill(-1),o=[];const ri=new Uint32Array(r.length);for(let i=0;i<r.length;i++){if(re[r[i]]<0){re[r[i]]=o.length;o.push(r[i])}ri[i]=re[r[i]]}
const V=new Float32Array(o.length*8);o.forEach((s,i)=>{for(let k=0;k<3;k++)V[i*8+k]=p[s*3+k];for(let k=0;k<5;k++)V[i*8+3+k]=a[s*5+k]});
const hd=Buffer.from(new Uint32Array([o.length,ri.length]).buffer);fs.writeFileSync(`${out}.${L}.raw`,Buffer.concat([hd,Buffer.from(V.buffer),Buffer.from(ri.buffer)]));console.log('  lod',L,'tri',r.length/3|0,'v',o.length,'err',e.toFixed(4),mode)});
