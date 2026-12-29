import base64,io,os,numpy as np,cv2
from PIL import Image
from playwright.sync_api import sync_playwright
O='/home/claude/mvd/img/';os.makedirs(O,exist_ok=True)
D=lambda u:Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page();pg.on('pageerror',lambda e:print(e));pg.goto('http://127.0.0.1:8123/t/mini.html');pg.wait_for_function("document.title=='ok'")
    for i in pg.evaluate('ids'):
        D(pg.evaluate('i=>sacar(i,"foto")',i)[0]).resize((360,220),Image.LANCZOS).save(O+i+'.webp',quality=84)
        n,y,c=[np.asarray(D(u)).astype('f4') for u in pg.evaluate('i=>sacar(i,"plano")',i)]
        al=n[...,3]/255;e=np.zeros(al.shape,'f4')
        nb=cv2.GaussianBlur(n[...,:3],(0,0),1.3)
        for k in range(3):e=np.maximum(e,np.hypot(cv2.Sobel(nb[...,k],5,1,0),cv2.Sobel(nb[...,k],5,0,1)))
        yy=cv2.GaussianBlur(y[...,0],(0,0),1);ey=np.hypot(cv2.Sobel(yy,5,1,0),cv2.Sobel(yy,5,0,1));g=cv2.GaussianBlur(cv2.cvtColor(c[...,:3].astype('u1'),cv2.COLOR_RGB2GRAY),(0,0),1.4).astype('f4');ec=np.hypot(cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1))
        sil=np.hypot(cv2.Sobel(al,5,1,0),cv2.Sobel(al,5,0,1))
        a=np.clip((e-110)/260,0,1)*.55+np.clip((ey-14)/40,0,1)*.6+np.clip((ec-70)/200,0,1)*.6;a*=al;a=np.maximum(np.clip(a,0,.95),np.clip(sil/2,0,1));a=np.maximum(a,al*.07)
        im=np.zeros((*al.shape,4),'u1');im[...,0]=70;im[...,1]=232;im[...,2]=246;im[...,3]=a*255
        Image.fromarray(im).resize((480,260),Image.LANCZOS).save(O+i+'_p.webp',quality=80)
    b.close()
fs=sorted(os.listdir(O));S=Image.new('RGB',(1800,960),'#10202a')
for k,f in enumerate([f for f in fs if '_p' not in f]):
    a=Image.open(O+f).convert('RGBA');a.thumbnail((225,140));S.paste(a,(k%8*225,k//8*240),a);q=Image.open(O+f.replace('.webp','_p.webp')).convert('RGBA');q.thumbnail((225,110));S.paste(q,(k%8*225,k//8*240+480),q)
S.save('/home/claude/t/chk/min.png');print(sum(os.path.getsize(O+f) for f in fs)//1024,'KB')
