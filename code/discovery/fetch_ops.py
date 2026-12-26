# Operational data for Dinorwig discovery window. Only fields we need are kept.
import sys,os,time,datetime as dt,gzip,csv
sys.path.insert(0,os.path.dirname(__file__))
from net import get
from concurrent.futures import ThreadPoolExecutor
B='https://data.elexon.co.uk/bmrs/api/v1/';S,E=dt.date(2019,2,1),dt.date(2021,1,1)
U=[f'T_DINO-{i}' for i in range(1,7)]
def days(n):
    a=S
    while a<E: b=min(a+dt.timedelta(days=n),E);yield a,b;a=b
def unit(ds,F,n):
    seen=set()
    with gzip.open(f'data/{ds}.csv.gz','wt',newline='') as f:
        w=csv.writer(f);w.writerow(['bmUnit']+F)
        for u in U:
            for a,b in days(n):
                for r in get(f'{B}datasets/{ds}/stream?bmUnit={u}&from={a}T00:00Z&to={b}T00:00Z'):
                    k=(u,*[r.get(c) for c in F])
                    if k not in seen: seen.add(k);w.writerow(k)
                time.sleep(.15)
    print(ds,len(seen),flush=True)
def glob(name,url,F,n,filt=lambda r:True):
    seen=set()
    with gzip.open(f'data/{name}.csv.gz','wt',newline='') as f:
        w=csv.writer(f);w.writerow(F)
        for a,b in days(n):
            r=get(B+url.format(a=a,b=b));r=r['data'] if isinstance(r,dict) else r
            for x in r:
                k=tuple(x.get(c) for c in F)
                if filt(x) and k not in seen: seen.add(k);w.writerow(k)
            time.sleep(.15)
    print(name,len(seen),flush=True)
J=[lambda:unit('PN',['timeFrom','timeTo','levelFrom','levelTo'],7),
lambda:unit('BOALF',['timeFrom','timeTo','levelFrom','levelTo','acceptanceNumber','acceptanceTime','soFlag'],7),
lambda:unit('MELS',['timeFrom','timeTo','levelFrom','levelTo','notificationTime'],7),
lambda:unit('MILS',['timeFrom','timeTo','levelFrom','levelTo','notificationTime'],7),
lambda:unit('MDV',['time','maximumDeliveryVolume','notificationTime'],30),
lambda:glob('PS','datasets/FUELINST/stream?publishDateTimeFrom={a}T00:00Z&publishDateTimeTo={b}T00:00Z&fuelType=PS',['startTime','publishTime','generation'],7),
lambda:glob('MID','balancing/pricing/market-index?from={a}T00:00Z&to={b}T00:00Z&dataProviders=APXMIDP',['startTime','price','volume'],7),
lambda:glob('NDF','datasets/NDF/stream?publishDateTimeFrom={a}T00:00Z&publishDateTimeTo={b}T00:00Z',['publishTime','startTime','demand','boundary'],1),
lambda:glob('WINDFOR','datasets/WINDFOR/stream?publishDateTimeFrom={a}T00:00Z&publishDateTimeTo={b}T00:00Z',['publishTime','startTime','generation'],2),
lambda:glob('LOLP','datasets/LOLPDRM/stream?publishDateTimeFrom={a}T00:00Z&publishDateTimeTo={b}T00:00Z',['publishTime','startTime','lossOfLoadProbability','deratedMargin'],1),
lambda:glob('SYSP','balancing/settlement/system-prices/{a}?format=json',['startTime','systemSellPrice','netImbalanceVolume'],1)]
def safe(j):
    try: j()
    except Exception as e: print('FAILED',e,flush=True)
with ThreadPoolExecutor(3) as p: list(p.map(safe,J))
