import sys,os,subprocess,numpy as np,time
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
U='https://visualizador.ide.uy/descargas/datos/CU_Remesa_01/02_Ortoimagenes/01_Ciudad_MVD/03_RGB_8bits/%s_RGB_8_Remesa_01_MVD.'
for h in sys.argv[1].split(','):
    if os.path.exists(h+'_RGB.npz'):continue
    t=time.time()
    for e in('jgw','jpg'):subprocess.run(['curl','-sf','-m','600','--retry','3','-C','-','-o',h+'.'+e,U%h+e])
    w=[float(v) for v in open(h+'.jgw').read().split()];im=Image.open(h+'.jpg').convert('RGB');n=round(.5/w[0]);A=np.moveaxis(np.asarray(im.reduce(n)),-1,0);np.savez_compressed(h+'_RGB.npz',A=A,l=w[4]-w[0]/2,t=w[5]-w[3]/2,res=w[0]*n);os.remove(h+'.jpg');print(h,A.shape,w,round(time.time()-t),flush=True)
