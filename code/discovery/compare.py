import sys;sys.path.insert(0,'code')
from gauge import *
g,miss=load('data/dino_meter.csv.gz');P,G,N=flows(g)
o=pd.read_pickle('data/dino_water.pkl');o['tt']=pd.to_datetime(o.id.str.extract(r'_(\d{8}T\d{6})_')[0],format='%Y%m%dT%H%M%S')
Q=(o.cl<=.01)&(o.lit>=.10)&(o.sd<.02)&(o.c<.05);A='W2_nir<core+0.08'
def at(s,t): # linear interpolation in time
    return np.interp(pd.DatetimeIndex(t).as_unit('ns').asi8,pd.DatetimeIndex(s.index).as_unit('ns').asi8,s.values)
def boot(x,y,f,n=2000,seed=0):
    r=np.random.default_rng(seed);v=[f(x[i],y[i]) for i in(r.integers(0,len(x),len(x)) for _ in range(n))];return np.percentile(v,[2.5,97.5]).round(2)
pear=lambda a,b:np.corrcoef(a,b)[0,1]
rk=lambda a:pd.Series(a).rank().values
if __name__=='__main__':
    c=o[Q].copy();y=c[A].values/100  # hectares
    e=eta_of(P,G,N);x,B,ll,_=filt(P,G,N,e,0,9000);m,lo,hi=stats(x,B);L=pd.Series(m,index=P.index);c['L']=at(L,c.tt)
    print('n',len(c),'gauge r',pear(c.L.values,y).round(3),'CI',boot(c.L.values,y,pear),'spearman',pear(rk(c.L),rk(y)).round(3))
    r=np.random.default_rng(1);print('perm p',np.mean([abs(pear(r.permutation(y),c.L.values))>=abs(pear(c.L.values,y)) for _ in range(20000)]))
    k=np.polyfit(y,c.L,2);res=c.L-np.polyval(k,y);print('rmse GWh of gauge about quadratic area curve',(res.std(ddof=3)/1e3).round(3),'sd level',(c.L.std()/1e3).round(2))
    net=(.75*P-G)
    for h in(6,12,24,48,72,120,168,336): v=at(net.rolling(2*h).sum().fillna(0),c.tt);print(' net flow',h,'h r',pear(v,y).round(3))
    w,*_=clipwalk(P,G,N,.75,0,9100);v=at(pd.Series(w,index=P.index),c.tt);print(' fixed 75% clipped r',pear(v,y).round(3));cs=net.cumsum();print(' fixed 75% no clip r',pear(at(cs,c.tt),y).round(3))
    print(' day of year r',pear(c.tt.dt.dayofyear.values,y).round(3),'weekday means',pd.Series(y).groupby(c.tt.dt.day_of_week.values).agg(['mean','size']).round(1).T.to_string())
    print(' placebo shifts (days)',{d:pear(at(L,c.tt+pd.Timedelta(days=d)),y).round(2) for d in(-28,-21,-14,-7,-3,-2,-1,1,2,3,7,14,21,28)})
    print(' hours shift',{d:pear(at(L,c.tt+pd.Timedelta(hours=d)),y).round(3) for d in(-6,-4,-2,-1,0,1,2,4,6)})
    c['y']=y;c['res']=res;c['lo']=at(pd.Series(lo,index=P.index),c.tt);c['hi']=at(pd.Series(hi,index=P.index),c.tt);print(c[['tt','y','L','lo','hi','res']].round(1).to_string())
