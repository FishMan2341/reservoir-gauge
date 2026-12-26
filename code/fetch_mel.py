"""usage: fetch_mel.py out.csv.gz start end [--unseal] unit...   declared maximum export limits (MELS), last submission per half hour is used later"""
import sys,os,time,datetime as dt,gzip,csv
sys.path.insert(0,os.path.dirname(__file__))
from net import get
a=[x for x in sys.argv[1:] if x!='--unseal'];out,S,E=a[:3];U=a[3:]
if not(all('DINO' in u for u in U) and E<='2021-01-01') and '--unseal' not in sys.argv: sys.exit('SEALED range')
S,E=dt.date.fromisoformat(S),dt.date.fromisoformat(E);F=['timeFrom','timeTo','levelFrom','levelTo','notificationTime']
with gzip.open(out,'wt',newline='') as f:
    w=csv.writer(f);w.writerow(['bmUnit']+F)
    for u in U:
        seen=set();d=S
        while d<E:
            b=min(d+dt.timedelta(days=7),E)
            for r in get(f'https://data.elexon.co.uk/bmrs/api/v1/datasets/MELS/stream?bmUnit={u}&from={d}T00:00Z&to={b}T00:00Z'):
                k=(u,*[r.get(c) for c in F])
                if k not in seen: seen.add(k);w.writerow(k)
            d=b;time.sleep(.15)
        print(u,len(seen),flush=True)
