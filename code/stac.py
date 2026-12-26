import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from net import get
def search(coll,lon,lat,s,e):
    u='https://earth-search.aws.element84.com/v1/search';out=[];b={"collections":[coll],"intersects":{"type":"Point","coordinates":[lon,lat]},"datetime":f"{s}T00:00:00Z/{e}T23:59:59Z","limit":100}
    while True:
        r=get(u,b);out+=r['features'];n=[l for l in r.get('links',[]) if l['rel']=='next']
        if not n or not r['features']: return out
        b=n[0].get('body') or b
