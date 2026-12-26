"""python -W ignore code/test_all.py   unit tests on synthetic lakes, then a full rehearsal of the sealed branch on date-shifted DISCOVERY data."""
import sys,os,subprocess,shutil,tempfile,json,gzip;sys.path.insert(0,os.path.dirname(__file__))
import numpy as np,pandas as pd
from gauge import *
from water import *
def lake(seed=0,days=200,C=9000.,eta=.76):
    r=np.random.default_rng(seed);idx=pd.date_range('2019-01-01 00:30',periods=48*days,freq='30min');E=C/2;P=np.zeros(len(idx));G=P.copy();L=P.copy()
    for i,t in enumerate(idx):
        h=t.hour
        if h<6 and r.random()<.8: P[i]=min(r.choice([288,576,864.]),(C-E)/eta)
        elif 16<=h<20 or(8<=h<11 and r.random()<.4): G[i]=min(r.uniform(100,750),E)
        E+=eta*P[i]-G[i];L[i]=E
    s=lambda v:pd.Series(v,index=idx);return s(P),s(G),s((G>1)*2.),L
P,G,N,L=lake();e=eta_of(P,G,N);assert abs(e-.76)<.02,e
x,A,ll,_=filt(P,G,N,e,0,9000);assert np.allclose(A.sum(1),1,atol=1e-3);m,lo,hi=stats(x,A);x,F=smoother(P,G,N,e,0,9000);ms,_,_=stats(x,F);b=slice(48*30,-48*30)
assert np.corrcoef(m[b],L[b])[0,1]>.95 and np.sqrt(np.mean((ms[b]-L[b])**2))<=1.1*np.sqrt(np.mean((m[b]-L[b])**2));print('ok synthetic lake: causal rmse',np.sqrt(np.mean((m[b]-L[b])**2)).round(),'two-sided',np.sqrt(np.mean((ms[b]-L[b])**2)).round())
P2=P.copy();P2.iloc[5000:]=0;x,A2,_,_=filt(P2,G,N,e,0,9000);assert np.allclose(A[:5000],A2[:5000]);print('ok causal filter does not see the future')
im=np.random.default_rng(1).normal(.2,.05,(80,80));mk=np.ones((80,80),bool);d=shift_est(np.roll(im,(2,-1),(0,1)),im,mk);assert abs(d[0]-2)<.3 and abs(d[1]+1)<.3;print('ok registration')
py=sys.executable
for c in(['code/fetch_scl.py','dino','2021-01-01','2021-02-01','x'],['code/fetch_scl.py','crua','2019-03-01','2019-04-01','x'],['code/fetch_meter.py','x','2021-01-01','2021-02-01','T_DINO-1'],['code/fetch_meter.py','x','2020-01-01','2020-02-01','T_FFES-1'],['code/fetch_sched.py','x','2021-01-01','2021-02-01','T_DINO-1']):
    r=subprocess.run([py,*c],capture_output=True,text=True);assert r.returncode and 'SEALED' in r.stderr,(c,r.stderr[-200:])
print('ok seal guards refuse holdout');assert not os.path.exists('holdout')
if '--rehearse' in sys.argv:
    w=tempfile.mkdtemp(prefix='reh_',dir='.');sh=pd.Timedelta(days=700)
    try:
        for q in('data','holdout','out'): os.makedirs(f'{w}/{q}')
        shutil.copytree('code',f'{w}/code')
        for f in('dino_meter.csv.gz','PN.csv.gz','BOALF.csv.gz','dino_bands.npz','dino_masks.npz'): shutil.copy(f'data/{f}',f'{w}/data/{f}')
        d=pd.read_csv('data/dino_meter.csv.gz',parse_dates=['t']);d['t']+=sh;d.to_csv(f'{w}/holdout/dino_meter.csv.gz',index=False)
        for s in('ffes','crua'): shutil.copy('data/dino_meter.csv.gz',f'{w}/holdout/{s}_meter.csv.gz');shutil.copy('data/dino_bands.npz',f'{w}/holdout/{s}_bands.npz')
        for f in('PN','BOALF'):
            d=pd.read_csv(f'data/{f}.csv.gz')
            for c in('timeFrom','timeTo','acceptanceTime'):
                if c in d: d[c]=(pd.to_datetime(d[c])+sh)
            d.to_csv(f'{w}/holdout/{f}.csv.gz',index=False)
        z=np.load('data/dino_bands.npz');n={}
        for k in z.files: a=k.split('_');a[2]=(pd.to_datetime(a[2],format='%Y%m%dT%H%M%S')+sh).strftime('%Y%m%dT%H%M%S');n['_'.join(a)]=z[k];b=list(a);b[0]='S2C';b[2]=(pd.to_datetime(a[2],format='%Y%m%dT%H%M%S')+pd.Timedelta('10min')).strftime('%Y%m%dT%H%M%S');n['_'.join(b)]=z[k]   # every scene planted twice, 10 minutes apart: the image count must not change
        np.savez_compressed(f'{w}/holdout/dino_bands.npz',**n)
        for s in('dino','ffes','crua'): open(f'{w}/holdout/{s}_scl.npz','w').close()
        r=subprocess.run([py,'-W','ignore','code/confirm.py','--unseal'],cwd=w,capture_output=True,text=True);print(r.stderr[-1500:]);j=json.load(open(f'{w}/out/confirm_result.json'));print({k:j['dino'][k] for k in('n','r','shift_p','A2b','A4','best_simple','error_cut_gauge_hindsight','error_cut_gauge_live','A1','A2','A3')},j['dino']['r_all']);print({k:j['ffes_auto'].get(k) for k in('n','C','r','B')});print(r.stdout.splitlines()[-1]);assert j['dino']['n']==23,'same-day duplicates were counted';print('ok same-day duplicates removed')
    finally: shutil.rmtree(w)
