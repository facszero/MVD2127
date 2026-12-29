import sys,json
from playwright.sync_api import sync_playwright
# uso: play.py salida ancho alto touch js1 js2 ... (cada js -> captura)
out,w,h,tc=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=='1'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_context(viewport={'width':w,'height':h},has_touch=tc,is_mobile=tc).new_page()
    pg.on('console',lambda m:print(m.type,m.text[:400]) if m.type in('error','log','warning') and 'GPU stall' not in m.text else None);pg.on('pageerror',lambda e:print('ERR',(e.stack or str(e))[:500]))
    def r(route):
        u=route.request.url
        if 'three@0.180.0' in u: route.fulfill(path='/home/claude/t/node_modules/three/'+u.split('three@0.180.0/')[1],content_type='text/javascript')
        elif 'fonts.googleapis' in u: route.fulfill(content_type='text/css',body=''.join("@font-face{font-family:'%s';font-weight:%s;src:url(https://fonts.gstatic.com/%s/files/%s-latin-%s-normal.woff2)}"%(n,w2,f,f,w2) for n,f,w2 in [('Orbitron','orbitron',900),('Saira Semi Condensed','saira-semi-condensed',500),('Saira Semi Condensed','saira-semi-condensed',600),('Saira Semi Condensed','saira-semi-condensed',700)]))
        elif 'gstatic' in u: route.fulfill(path='/home/claude/t/node_modules/@fontsource/'+u.split('gstatic.com/')[1],headers={'access-control-allow-origin':'*','content-type':'font/woff2'})
        else: route.continue_()
    pg.route('**/*',r);pg.goto('http://127.0.0.1:8123/index.html?prueba');pg.wait_for_function('window.listo',timeout=90000)
    for i,j in enumerate(sys.argv[5:]):
        v=pg.evaluate('async()=>{const M=MVD,R=()=>M.race(),$=i=>document.getElementById(i),W=async(n,s=.05)=>{for(let i=0;i<n;i++)M.tick(s)};G=async i=>{M.elegirV(i);for(let k=0;k<200&&!$("vcg").hidden;k++)await new Promise(r=>setTimeout(r,50));await new Promise(r=>setTimeout(r,2500));await W(2)},B=(t)=>{const r=R();r.cuenta=Math.min(r.cuenta,.01);const n=t*120;for(let i=0;i<n;i++){const c=r.ia(r.yo,1/120);r.step(1/120,c);r.ev=r.ev.filter(e=>e[0]==="vuelta"||e[0]==="meta")}},IR=async(f)=>{const r=R(),L=r.track.L;const d=f*L;r.cuenta=0;r.R.forEach((x,i)=>{x.dist=d-30+i*7;x.v=80;x.d=(i%3-1)*6});r.yo.dist=d;r.yo.d=0;B(.4);M.K.ArrowUp=1;await W(9,.02)};'+j+'}');
        if v is not None: print(json.dumps(v)[:900])
        pg.screenshot(path=f'{out}{i}.png',timeout=90000)
    b.close()
