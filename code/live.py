"""Live gauge: metered flows up to LAG days before the decision, then schedules + accepted instructions."""
import sys;sys.path.insert(0,'code')
from gauge import *
def prep():
    g,_=load('data/dino_meter.csv.gz');M=flows(g);x=pd.read_pickle('data/exp_boa.pkl').reindex(g.index).fillna(0.);S=((-x).clip(lower=0).sum(axis=1),x.clip(lower=0).sum(axis=1),(x>1).sum(axis=1).astype(float));return g,M,S
def causal_eta(P,G,E0=0.748,w=48*180,mn=48*60):
    e=(G.rolling(w,min_periods=mn).sum()/P.rolling(w,min_periods=mn).sum());return e
def live(times,M,S,eta,C=9000.,lag=7,s_m=.04,s_s=.12):
    P,G,N=M;x,A,_,_=filt(P,G,N,eta,0,C,s=s_m);idx=P.index;out=[]
    for t in times:
        i=idx.searchsorted(t,side='right')-1;j=max(i-48*lag,0);sl=slice(j+1,i+1)
        e=eta if np.isscalar(eta) else np.asarray(eta)[j]
        _,B,_,_=filt(S[0].values[sl],S[1].values[sl],S[2].values[sl],e,0,C,s=s_s,p0=A[j].astype(float));m,lo,hi=stats(x,B[-1:]);out.append((m[0],lo[0],hi[0]))
    return np.array(out),stats(x,A)
if __name__=='__main__':
    from compare import at,pear,rk,boot
    g,M,S=prep();P,G,N=M;d=((S[0]-P)*.748-(S[1]-G));mm=d.resample('MS').sum()/d.resample('MS').size()*48;print('water-energy bias MWh/day by month',mm.round(0).astype(int).tolist())
    t=pd.read_pickle('data/dino_partial.pkl');t=t[np.isfinite(t.ha)];y=t.ha.values;e=eta_of(P,G,N)
    sm=np.load('data/smooth9000.npz')['m'];rows={}
    rows['two-sided (hindsight)']=at(pd.Series(sm,index=P.index),t.tt)
    _,(m,lo,hi)=live([],M,S,e);rows['causal, meter to now']=at(pd.Series(m,index=P.index),t.tt)
    for lag in(5,7,10): rows[f'LIVE lag {lag}d + schedules']=live(t.tt,M,S,e,lag=lag)[0][:,0]
    x,B,_,_=filt(S[0],S[1],S[2],eta_of(*S),0,9000,s=.1);rows['schedules only']=at(pd.Series(stats(x,B)[0],index=P.index),t.tt)
    et=causal_eta(P,G).bfill();rows['LIVE lag 7d, trailing eta 180d']=live(t.tt,M,S,et.values,lag=7)[0][:,0]
    w,*_=clipwalk(P,G,N,.75,0,9100);rows['fixed 75% + clip, meter to now']=at(pd.Series(w,index=P.index),t.tt)
    net=.75*P-G
    for h in(24,48,120,168): rows[f'net flow {h}h, meter to now']=at(net.rolling(2*h).sum().fillna(0),t.tt)
    v=t.nv.values>=12
    for n,q in rows.items():
        k=np.polyfit(y,q,2);r=q-np.polyval(k,y);print(f'{n:34s} all28 r {pear(q,y):.3f} {boot(q,y,pear)} rmse {r.std(ddof=3)/1e3:.2f} | nv>=12 ({v.sum()}) r {pear(q[v],y[v]):.3f}')
    pd.DataFrame(rows,index=t.tt).assign(ha=y,nv=t.nv.values).to_pickle('data/compare_all.pkl')
