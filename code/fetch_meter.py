# usage: fetch_meter.py out.csv.gz start end unit...   half-hour END times, UTC, MWh, + = generating
import sys,time,datetime as dt,gzip,os
sys.path.insert(0,os.path.dirname(__file__))
from net import get
out,s,e,*U=sys.argv[1:]
U=[u for u in U if u!='--unseal']
if not(all('DINO' in u for u in U) and e<='2021-01-01') and '--unseal' not in sys.argv: sys.exit('SEALED range')
s=dt.date.fromisoformat(s);e=dt.date.fromisoformat(e)
rows={}
for u in U:
    a=s
    while a<e:
        b=min(a+dt.timedelta(days=7),e)
        for r in get(f"https://data.elexon.co.uk/bmrs/api/v1/datasets/B1610/stream?bmUnit={u}&settlementDateFrom={a}&settlementDateTo={b}"):
            rows[(u,r['halfHourEndTime'])]=(r['quantity'],r['settlementRunType'])
        a=b;time.sleep(.15)
    print(u,sum(k[0]==u for k in rows),flush=True)
with gzip.open(out,'wt') as f:
    f.write('u,t,q,run\n')
    for (u,t),(q,r) in sorted(rows.items()): f.write(f'{u},{t},{q},{r}\n')
