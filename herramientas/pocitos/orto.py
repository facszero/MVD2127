import glob,os
from PIL import Image,ImageDraw,ImageFile
Image.MAX_IMAGE_PIXELS=None;ImageFile.LOAD_TRUNCATED_IMAGES=True
H=[]
for f in glob.glob('/home/claude/datos/poc/orto*.jpg')+['/home/claude/datos/J29C4O2_RGB_8_Remesa_01_MVD.jpg']:
    w=f[:-3]+'jgw';a=Image.open(f);A,D,B,E,C,F=[float(v) for v in open(w).read().split()];H.append((a,A,E,C,F))
def crop(x,z,r,s=480,rz=None):
    rz=rz or r;e,n=x+577500,6135720-z;h=int(s*rz/r);o=Image.new('RGB',(s,h))
    for a,A,E,C,F in H:
        px,py=(e-C)/A,(n-F)/E;k,l=r/A,rz/A
        if px+k<0 or py+l<0 or px-k>a.size[0] or py-l>a.size[1]:continue
        c=a.crop((int(px-k),int(py-l),int(px+k),int(py+l))).convert('RGB').resize((s,h));m=c.convert('L').point(lambda v:255 if v>0 else 0);o.paste(c,(0,0),m)
    return o
