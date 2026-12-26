"""Half-hour energy per unit expected from public real-time data: final schedule (PN) overridden by accepted instructions (BOALF)."""
import sys;sys.path.insert(0,'code')
import numpy as np,pandas as pd
def minutes(pn,bo,units,start,end):
    t0=pd.Timestamp(start);n=int((pd.Timestamp(end)-t0)/pd.Timedelta('1min'))+1;out={}
    def paint(a,d):
        i=((d.timeFrom-t0)/pd.Timedelta('1min')).values;j=((d.timeTo-t0)/pd.Timedelta('1min')).values
        for f,t,x,y in zip(i,j,d.levelFrom.values,d.levelTo.values):
            f=int(f);t=int(t)
            if t<0 or f>=n or t<f: continue
            v=np.linspace(x,y,t-f+1) if t>f else np.array([y]);lo=max(f,0);hi=min(t+1,n);a[lo:hi]=v[lo-f:hi-f]
    for u in units:
        a=np.zeros(n,'f4');paint(a,pn[pn.bmUnit==u].sort_values('timeFrom'));p=a.copy()
        if bo is not None:
            b=bo[bo.bmUnit==u].sort_values(['acceptanceTime','acceptanceNumber','timeFrom']);paint(a,b)
        out[u]=(p,a)
    return t0,out
def halfhour(t0,a):
    n=(len(a)-1)//30;c=(a[:-1]+a[1:])/2/60;return pd.Series(c[:n*30].reshape(n,30).sum(1),index=t0+pd.Timedelta('30min')*np.arange(1,n+1))
def read(path):
    d=pd.read_csv(path)
    for c in('timeFrom','timeTo','acceptanceTime'):
        if c in d: d[c]=pd.to_datetime(d[c]).dt.tz_localize(None)
    return d
if __name__=='__main__':
    pn,bo=read('data/PN.csv.gz'),read('data/BOALF.csv.gz');U=[f'T_DINO-{i}' for i in range(1,7)]
    t0,m=minutes(pn,bo,U,'2019-02-01','2021-01-01');a=pd.DataFrame({u:halfhour(t0,m[u][1]) for u in U});p=pd.DataFrame({u:halfhour(t0,m[u][0]) for u in U})
    a.to_pickle('data/exp_boa.pkl');p.to_pickle('data/exp_pn.pkl')
    from gauge import load
    g,_=load('data/dino_meter.csv.gz');I=g.index.intersection(a.index)
    for n,x in(('PN only',p),('PN+BOA',a)):
        X=x.loc[I];Y=g.loc[I];print(n,'corr',np.corrcoef(X.values.ravel(),Y.values.ravel())[0,1].round(4),'gen GWh',X.clip(lower=0).values.sum()/1e3,'pump',X.clip(upper=0).values.sum()/1e3,'| meter',Y.clip(lower=0).values.sum()/1e3,Y.where(Y<-10,0).values.sum()/1e3)
        d=(X.sum(axis=1)-Y.where(Y.abs()>10,0).sum(axis=1));dd=d.resample('D').sum();print('  daily net diff MWh mean',dd.mean().round(0),'sd',dd.std().round(0));print(dd.resample('QS').mean().round(0).to_dict())
