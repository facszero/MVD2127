# Superficie de la IDE a 50 cm: se pide una fila de cada cinco (el archivo guarda fila por fila), así no hace falta bajar 300 MB por hoja
import sys,os,time,numpy as np,threading
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_TIMEOUT='60',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1')
import rasterio;from concurrent.futures import ThreadPoolExecutor
U='/vsicurl/https://visualizador.ide.uy/descargas/datos/CU_Remesa_01/01_MDT_MDS/01_Ciudad_MVD/02_MDS_GeoTIFF_Resolucion_10cm/%s_MDS_Remesa_01_MVD.tif'
lo=threading.local()
def fila(a):
    h,i=a
    for k in range(4):
        try:
            if getattr(lo,'h',None)!=h:lo.h=h;lo.d=rasterio.open(U%h)
            x=lo.d.read(1,window=((i,i+1),(0,lo.d.width)))[0];return x
        except Exception as e:lo.h=None;time.sleep(1+k)
    return None
for h in sys.argv[1].split(','):
    o=h+'_MDS.npz'
    if os.path.exists(o):continue
    t=time.time();d=rasterio.open(U%h);W=d.width//5*5;R=range(2,d.height//5*5,5);b=d.bounds
    with ThreadPoolExecutor(12) as e:L=list(e.map(fila,[(h,i) for i in R]))
    mal=sum(x is None for x in L);A=np.stack([np.full(W,np.nan,'f4') if x is None else np.where((x[:W]<-100)|(x[:W]>1000),np.nan,x[:W]).astype('f4') for x in L]);import warnings;warnings.filterwarnings('ignore');A=np.nanmedian(A.reshape(len(A),W//5,5),2)
    np.savez_compressed(o,A=A,l=b.left,t=b.top,res=.5);print(h,A.shape,'filas perdidas',mal,'vacío %.2f'%np.isnan(A).mean(),round(time.time()-t),'s',flush=True)
