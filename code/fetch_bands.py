"""usage: fetch_bands.py site in_prefix out_prefix  -> {out}_bands.npz (blue green red nir swir16 scl; N x N; 20 m layers doubled)
Prefilter only: SCL cloud/no-data under 60% of the central 800 m box. Every band is converted to the collection-1 convention (DN = 10000*refl + 1000)."""
import sys,os,json,numpy as np;sys.path.insert(0,os.path.dirname(__file__))
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='2',GDAL_HTTP_USERAGENT='Mozilla/5.0 (research)',GDAL_CACHEMAX='64')
import rasterio
from rasterio.windows import from_bounds
from rasterio.warp import transform
from concurrent.futures import ThreadPoolExecutor
from sites import SITES,HALF
site,pre,out=sys.argv[1:4];lon,lat,_=SITES[site];H=HALF[site]
z=np.load(pre+'_scl.npz');it=json.load(open(pre+'_items.json'))
def keep(i):
    a=z[i['id']];n=a.shape[0];b=a[n//2-20:n//2+20,n//2-20:n//2+20];return np.isin(b,[0,1,8,9,10]).mean()<.6
K=[i for i in it if i['id'] in z.files and keep(i)];print(len(K),'of',len(it),flush=True)
def one(i):
    o=[]
    for b in('blue','green','red','nir','swir16','scl'):
        try:
            with rasterio.open('/vsicurl/'+i['h'][b]) as r:
                x,y=transform('EPSG:4326',r.crs,[lon],[lat]);x=round(x[0],-2);y=round(y[0],-2)
                a=r.read(1,window=from_bounds(x-H,y-H,x+H,y+H,r.transform).round_offsets().round_lengths())
        except Exception as e: print('skip',i['id'],b,str(e)[:60],flush=True);return i['id'],None
        if b!='scl':
            off=i.get('off',{}).get(b,-.1)
            if off!=-.1: a=np.where(a>0,a.astype(float)+(off+.1)*1e4,0).clip(0,65535)
        o.append(a if a.shape[0]==2*H//10 else np.kron(a,np.ones((2,2),a.dtype)))
    return i['id'],np.array(o,dtype='uint16')
import time
R={};todo=K
for k_ in range(5):      # retry until every scene is read; a network failure must never decide which images count
    if k_: time.sleep(30)
    with ThreadPoolExecutor(4) as p: R.update({k:v for k,v in p.map(one,todo) if v is not None})
    todo=[i for i in todo if i['id'] not in R]
    if not todo: break
print('scenes read',len(R),'failed for good',[i['id'] for i in todo],flush=True);json.dump([i['id'] for i in todo],open(out+'_bands_failed.json','w'))
np.savez_compressed(out+'_bands.npz',**R)
