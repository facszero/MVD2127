import sys,json,time
from playwright.sync_api import sync_playwright
# uso: play.py salida ancho alto touch js1 js2 ... (cada js -> captura)
out,w,h,tc='',640,360,False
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
    pg.route('**/*',r);pg.goto('http://127.0.0.1:8123/index.html');pg.wait_for_function('window.listo',timeout=150000)
    E=lambda j:pg.evaluate(j)
    E("()=>{const s=document.getElementById('oC');s.value='baja';s.dispatchEvent(new Event('change'))}")
    pg.click('#mG');pg.wait_for_timeout(400);pg.keyboard.press('ArrowRight');pg.click('#puntos .mi >> nth=6');print('garaje',E("()=>document.getElementById('vn').textContent+' / '+document.querySelector('#vJ .tx').textContent"));pg.click('#vJ');print(E("()=>[MVD.estado(),document.getElementById('titulo').hidden]"))
    pg.keyboard.press('ArrowDown');pg.keyboard.press('ArrowDown');print('foco',E("()=>document.activeElement.id"));pg.keyboard.press('Enter');pg.wait_for_timeout(300);pg.keyboard.press('ArrowRight');pg.keyboard.press('ArrowDown');print(E("()=>[document.getElementById('ctit').textContent,document.getElementById('cno').textContent,MVD.sel.clase]"));pg.keyboard.press('Escape');print('volvió',E("()=>!document.getElementById('titulo').hidden"))
    E("()=>{window.gp={connected:true,axes:[0,0,0,0],buttons:Array.from({length:17},()=>({pressed:false,value:0}))};navigator.getGamepads=()=>[window.gp]}")
    def bt(i): E(f"()=>{{gp.buttons[{i}]={{pressed:true,value:1}}}}");pg.wait_for_timeout(250);E(f"()=>{{gp.buttons[{i}]={{pressed:false,value:0}}}}");pg.wait_for_timeout(250)
    bt(13);print('pad',E("()=>[document.activeElement.id,document.querySelector('#cS kbd').textContent]"));bt(0);print(E("()=>document.getElementById('ctit').textContent"));bt(1);print('volvió',E("()=>!document.getElementById('titulo').hidden"));E("()=>{window.gp.connected=false}")
    pg.click('#mG');pg.click('#puntos .mi >> nth=3');pg.keyboard.press('n');pg.wait_for_timeout(300);print('neon',E("()=>[document.activeElement.className,document.getElementById('vinf').className]"));pg.keyboard.press('ArrowRight');pg.keyboard.press('ArrowRight');pg.keyboard.press('Enter');print(E("()=>[document.getElementById('nne').textContent,document.getElementById('vn').textContent]"))
    pg.click('#nel [data-c="#ff6a00"]');E("()=>{const i=document.querySelector('#nel input');i.value='#123456';i.dispatchEvent(new Event('input'))}");print(E("()=>[nnl.textContent,localStorage.mvd2127]"));pg.click('#nel .fa');print(E("()=>[nnl.textContent,JSON.parse(localStorage.mvd2127).neon]"));pg.keyboard.press('Escape');pg.wait_for_timeout(500);print(E("()=>[MVD.estado(),MVD.race().R.length]"))
    pg.reload();pg.wait_for_function('window.listo',timeout=150000);pg.click('#mG');pg.wait_for_timeout(300);E("()=>MVD.elegirV(3)");print('tras recargar',E("()=>nne.textContent"));pg.keyboard.press('Escape')
    pg.click('#mT');pg.click('#circs .cc >> nth=5');time.sleep(.5);pg.click('#cS');pg.keyboard.press('ArrowRight');pg.click('#vJ');pg.wait_for_function("MVD.estado()=='carrera'",timeout=150000)
    pg.keyboard.down('ArrowUp');time.sleep(12);a=E('()=>[MVD.race().modo,MVD.race().t,MVD.race().yo.v,MVD.race().yo.dist,MVD.race().R.length]');print('contrarreloj',a)
    pg.keyboard.up('ArrowUp');pg.keyboard.press('Escape');print('pausa',E('()=>MVD.estado()'));t=E('()=>MVD.race().t');time.sleep(1);print('congelado',t==E('()=>MVD.race().t'));pg.click('#pO');pg.click('#oV');pg.click('#pM');time.sleep(1);print(E('()=>MVD.estado()'))
    pg.click('#mK');pg.click('#cS');pg.click('#vJ')
    for k in range(8):
        pg.wait_for_function("MVD.estado()=='carrera'",timeout=150000)
        E("()=>{const r=MVD.race();r.cuenta=0.01;for(let i=0;i<120*230&&!r.yo.fin;i++){r.step(1/120,r.ia(r.yo,1/120));if(!r.yo.fin)r.ev.length=0}}")
        pg.wait_for_function("MVD.estado()=='result'",timeout=60000);print(k,E("()=>[document.getElementById('rt').textContent,document.getElementById('rs').textContent,MVD.rn.info.memory.geometries,MVD.rn.info.memory.textures]"));pg.click('#rN')
    time.sleep(1);print('fin',E('()=>MVD.estado()'));b.close()
