import base64,io,sys,numpy as np,cv2
from PIL import Image
from playwright.sync_api import sync_playwright
D=lambda u:np.asarray(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page();pg.on('pageerror',lambda e:print(e));pg.goto('http://127.0.0.1:8123/t/manchas.html');pg.wait_for_function("document.title=='ok'")
    ids=pg.evaluate('ids');S=Image.new('RGB',(15*180,4*180))
    for k,i in enumerate(ids):
        A=[D(x) for x in pg.evaluate('i=>ver(i,true)',i)];L=[D(x) for x in pg.evaluate('i=>ver(i,false)',i)];o=[]
        for a,l in zip(A,L):
            q=np.abs(cv2.GaussianBlur(a,(0,0),2.5).astype(int)-cv2.GaussianBlur(l,(0,0),2.5)).max(2);m=(a.max(2)>8)|(l.max(2)>8);o.append(float(round(100*((q>32)&m).sum()/m.sum(),2)))
        print(i,o)
        for j,x in enumerate((A[0],L[0],A[1],L[1])): S.paste(Image.fromarray(x).resize((180,180)),(k*180,j*180))
    S.save('chk/manchas.png');b.close()
