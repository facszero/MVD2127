import base64,io,sys
from PIL import Image
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page();pg.on('pageerror',lambda e:print(e));pg.goto('http://127.0.0.1:8123/t/huecos.html');pg.wait_for_function("document.title=='ok'")
    S=Image.new('RGB',(15*128,8*128))
    for k,i in enumerate(pg.evaluate('ids')):
        for a in (0,1):
            o=pg.evaluate('([i,a])=>ver(i,!!a)',[i,a]);print(i,'completo' if a else 'liviano',[x[0] for x in o])
            for j,x in enumerate(o): S.paste(Image.open(io.BytesIO(base64.b64decode(x[1].split(',')[1]))).convert('RGB').resize((128,128)),(k*128,(a*4+j)*128))
    S.save('chk/huecos.png');b.close()
