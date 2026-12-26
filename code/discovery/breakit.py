import sys;sys.path.insert(0,'code')
from compare import *
from partial import *
t=pd.read_pickle('data/dino_partial.pkl');t=t[np.isfinite(t.ha)&(t.nv>=12)].reset_index(drop=True);T=t.tt;y=t.ha.values;e=eta_of(P,G,N);print('images',len(t))
sm=np.load('data/smooth9000.npz');S=pd.Series(sm['m'],index=P.index);x,A_,_,_=filt(P,G,N,e,0,9000);ca=stats(x,A_)
v=at(S,T);print('hindsight r',pear(v,y).round(3))
# 1 season/trend
Z=np.c_[np.ones(len(T)),np.sin(2*np.pi*T.dt.dayofyear/365),np.cos(2*np.pi*T.dt.dayofyear/365),(T-T[0]).dt.days/365];rr=lambda u:u-Z@np.linalg.lstsq(Z,u,rcond=None)[0];print('partial r after season+trend',pear(rr(v),rr(y)).round(3))
# 2 changes between consecutive images
for g_ in(6,20,400): q=np.diff(T).astype('timedelta64[D]').astype(int)<=g_;print(f'consecutive changes, gap<={g_}d n={q.sum()} r',pear(np.diff(v)[q],np.diff(y)[q]).round(3))
# 3 circular shift null keeping clock time (all whole-day shifts beyond 3 days)
n=len(S);nl=np.array([pear(at(pd.Series(np.roll(S.values,48*d),index=S.index),T),y) for d in range(4,n//48-4)]);print('shift null: 95/99/max',np.percentile(nl,[95,99]).round(2),nl.max().round(3),'p',(1+(nl>=pear(v,y)).sum())/(1+len(nl)))
wk=nl[[i for i in range(len(nl)) if (i+4)%7==0]];print('  same weekday shifts max',wk.max().round(2))
# 4 hindsight versions of the simple baselines
for et in(.75,e):
    f,*_=clipwalk(P,G,N,et,0,9100);b,*_=clipwalk(G[::-1],P[::-1]*et,0*N[::-1],1.,0,9100);b=np.r_[b[::-1][1:],4500];w=(f+b)/2;q=at(pd.Series(w,index=P.index),T);k=np.polyfit(y,q,2);print(f'two-way clip eta {et:.3f} r',pear(q,y).round(3),'rmse',((q-np.polyval(k,y)).std(ddof=3)/1e3).round(2))
c=(e*P-G).cumsum()
for w in(7,14,30): q=at(c-c.rolling(48*w,center=True,min_periods=48).mean(),T);print(f'detrended cumulative {w}d r',pear(q,y).round(3))
# 5 water rule and threshold
z=np.load('data/dino_bands.npz');M=np.load('data/dino_masks.npz')
for th in(.04,.06,.10,.12): tt=table(z,M,th);Y,_,nv,_=estimate(tt,M['core'].sum());g_=np.isfinite(Y)&(nv>=12);print('water threshold',th,'n',g_.sum(),'r',pear(at(S,tt.tt[g_]),Y[g_]).round(3))
o2=o[o.id.isin(t.id)].set_index('id').loc[t.id]
print('other rules same images',{c:pear(v,o2[c].values).round(3) for c in('W1_nir<.08','W3_ndwi>0','W4_mndwi>0','W5_scl6','W6_swir<core+0.05','W7_nirmix')})
# 6 meter processing: spinning cutoff
import gauge
for a in(3.,30.,60.): gauge.AUX=a;p2,g2,n2=gauge.flows(g);xx,F=smoother(p2,g2,n2,eta_of(p2,g2,n2),0,9000);print('spin cutoff',a,'r',pear(at(pd.Series(stats(xx,F)[0],index=P.index),T),y).round(3))
gauge.AUX=10.
# 7 band honesty: satellite-implied level inside the band
k=np.polyfit(y,v,2);im=np.polyval(k,y)
for nme,(m,lo,hi) in(('hindsight',(sm['m'],sm['lo'],sm['hi'])),('causal',ca)):
    L_,U_=at(pd.Series(lo,index=P.index),T),at(pd.Series(hi,index=P.index),T);print(nme,'80% band covers',((im>=L_-50)&(im<=U_+50)).mean().round(2),'median width',np.median(U_-L_))
# 8 leave-one-out error
er=[v[i]-np.polyval(np.polyfit(np.delete(y,i),np.delete(v,i),2),y[i]) for i in range(len(y))];print('LOO rmse GWh',np.sqrt(np.mean(np.square(er))).round(0),'without knowledge',v.std(ddof=1).round(0));print('r by year',{yy:(pear(v[T.dt.year==yy],y[T.dt.year==yy]).round(3),(T.dt.year==yy).sum()) for yy in(2019,2020)})
