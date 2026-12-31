# Saca del visor de Fernando la geometría que arma al abrirse: hitos, viaducto, puentes y mobiliario. Escribe escena.jsonl (una pieza por renglón)
import json,http.server,threading
from playwright.sync_api import sync_playwright
s=open('/home/claude/zip/prado/PRADO_PASO_05_4c.html').read();a=" monuments.push({group,x,z,range})";assert s.count(a)==1
s=s.replace(a,a+";window.monuments=monuments;window.__sc=scene;window.__T=T;window.__g=()=>detail");open('/tmp/prado_i.html','w').write(s)
SAL='/home/claude/w/prado/escena.jsonl';F=open(SAL,'wb');ev=threading.Event()
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(q):
        b=q.rfile.read(int(q.headers['Content-Length']));q.send_response(200);q.send_header('Access-Control-Allow-Origin','*');q.end_headers()
        if q.path=='/fin':F.close();ev.set()
        else:F.write(b+b'\n')
    def log_message(*a):pass
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',8199),H).serve_forever,daemon=True).start()
JS='''async()=>{const T=__T,det=__g(),gs=new Map(),tx=new Map(),mono=new Map();__sc.updateMatrixWorld(true);monuments.forEach((m,i)=>m.group.traverse(o=>mono.set(o,i)));
const env=o=>fetch('http://127.0.0.1:8199/x',{method:'POST',body:JSON.stringify(o)});
const b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};
const flat=(c,n)=>{const F=new Float32Array(c.count*n);for(let i=0;i<c.count;i++){F[i*n]=c.getX(i);F[i*n+1]=c.getY(i);if(n>2)F[i*n+2]=c.getZ(i)}return b64(F)};
await env({k:'mon',v:monuments.map(m=>[m.x,m.z,m.range,m.group.position.y,m.group.rotation.y])});const L=[];__sc.traverse(o=>{if(o.isMesh)L.push(o)});let ng=0,nt_=0;const mm=new T.Matrix4;
for(const o of L){const g=o.geometry,p=g.attributes.position,ms=[].concat(o.material),m=ms[0],n=o.isInstancedMesh?o.count:1,nt=(g.index?g.index.count:p.count)/3;let en=0,q=o;while(q){if(q===det)en=1;q=q.parent}
const e={k:'out',mono:mono.has(o)?mono.get(o):-1,name:o.name,n,nt,col:m.color?m.color.getHex(T.SRGBColorSpace):null,vc:!!m.vertexColors,map:null,op:m.opacity,tr:!!m.transparent,ty:m.type,det:en,vis:o.visible};
if((e.mono>=0||nt*n<30000)&&p.count<50000){
if(m.map&&m.map.image){if(!tx.has(m.map)){const im=m.map.image,c=document.createElement('canvas'),k=Math.min(1,512/Math.max(im.width,im.height));c.width=Math.max(1,im.width*k|0);c.height=Math.max(1,im.height*k|0);let u='';try{c.getContext('2d').drawImage(im,0,0,c.width,c.height);u=c.toDataURL('image/webp',.92)}catch(x){}tx.set(m.map,nt_);await env({k:'tex',id:nt_++,u,w:c.width,h:c.height,rep:[m.map.repeat.x,m.map.repeat.y],off:[m.map.offset.x,m.map.offset.y],fy:m.map.flipY});c.width=c.height=1}e.map=tx.get(m.map)}
if(!gs.has(g)){gs.set(g,ng);const G={k:'geo',id:ng++,P:flat(p,3)};if(g.index)G.I=b64(Uint32Array.from(g.index.array));if(g.attributes.uv)G.U=flat(g.attributes.uv,2);if(g.attributes.color)G.C=flat(g.attributes.color,3);await env(G)}
e.geo=gs.get(g);const M=new Float32Array(16*n);for(let i=0;i<n;i++){if(o.isInstancedMesh){o.getMatrixAt(i,mm);mm.premultiply(o.matrixWorld)}else mm.copy(o.matrixWorld);M.set(mm.elements,i*16)}e.M=b64(M);if(o.instanceColor)e.IC=b64(o.instanceColor.array.slice(0,n*3));if(ms.length>1){e.g=g.groups;e.cols=ms.map(x=>x.color?x.color.getHex(T.SRGBColorSpace):0xffffff)}}
await env(e)}
await fetch('http://127.0.0.1:8199/fin',{method:'POST',body:'x'});return [ng,L.length,nt_]}'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--js-flags=--max-old-space-size=4096','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-web-security'])
    g=b.new_context(viewport={'width':160,'height':100}).new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:200]));g.goto('file:///tmp/prado_i.html');g.wait_for_function('window.monuments&&monuments.length>20',timeout=120000);g.wait_for_timeout(6000);g.evaluate('()=>{window.requestAnimationFrame=()=>0}');print('listo',flush=True)
    g.evaluate('()=>{('+JS+')().then(r=>window.__fin=r,e=>window.__fin=String(e))}');ev.wait(480);print(g.evaluate('()=>window.__fin'));b.close()
