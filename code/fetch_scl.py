# usage: fetch_scl.py site start end out_prefix ; refuses sealed ranges unless --unseal
import sys,os,json,numpy as np;sys.path.insert(0,os.path.dirname(__file__))
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='2',GDAL_HTTP_USERAGENT='Mozilla/5.0 (research)',GDAL_CACHEMAX='64')
import rasterio
from rasterio.windows import from_bounds
from rasterio.warp import transform
from concurrent.futures import ThreadPoolExecutor
from stac import search
from sites import SITES,sealed
site,s,e,out=sys.argv[1:5]
if sealed(site,e) and '--unseal' not in sys.argv: sys.exit('SEALED range')
lon,lat,half=SITES[site]
F=search('sentinel-2-c1-l2a',lon,lat,s,e)
def win(href):
    with rasterio.open('/vsicurl/'+href) as r:
        x,y=transform('EPSG:4326',r.crs,[lon],[lat]);x=round(x[0],-2);y=round(y[0],-2)
        w=from_bounds(x-half,y-half,x+half,y+half,r.transform).round_offsets().round_lengths()
        return r.read(1,window=w),r.profile.get('blockxsize'),r.crs.to_string(),(x,y)
def one(f):
    try: return f['id'],*win(f['assets']['scl']['href'])
    except Exception as x: return f['id'],None,str(x)[:80],None,None
import time
D={}
for k_ in range(5):
    if k_: time.sleep(30)
    with ThreadPoolExecutor(4) as p: D.update({r[0]:r for r in p.map(one,[f for f in F if f['id'] not in D or D[f['id']][1] is None])})
    if all(r[1] is not None for r in D.values()): break
R=[D[f['id']] for f in F if f['id'] in D]
json.dump([r[0] for r in R if r[1] is None],open(out+'_scl_failed.json','w'))
print(len(R),'failed for good',[r[:3] for r in R if r[1] is None],flush=True)
np.savez_compressed(out+'_scl.npz',**{r[0]:r[1] for r in R if r[1] is not None})
json.dump([{'id':f['id'],'t':f['properties']['datetime'],'cc':f['properties']['eo:cloud_cover'],'se':f['properties'].get('view:sun_elevation'),'sa':f['properties'].get('view:sun_azimuth'),'off':{k:(f['assets'][k].get('raster:bands') or [{}])[0].get('offset',-.1) for k in('blue','green','red','nir','swir16')},'h':{k:f['assets'][k]['href'] for k in('blue','green','red','nir','swir16','scl')}} for f in F],open(out+'_items.json','w'))
