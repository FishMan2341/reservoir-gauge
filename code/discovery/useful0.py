# first look, meter only: does the causal level predict overnight pumping / evening generation beyond recent flows and calendar?
import sys;sys.path.insert(0,'code')
from gauge import *
g,_=load('data/dino_meter.csv.gz');P,G,N=flows(g);e=eta_of(P,G,N);x,B,_,_=filt(P,G,N,e,0,9000);m,lo,hi=stats(x,B);L=pd.Series(m,index=P.index)
net=e*P-G
def W(s,a,b,days): # sum of s over (day+a h, day+b h]
    c=s.cumsum();f=lambda h:c.reindex(days+pd.Timedelta(hours=h)).values;return f(b)-f(a)
def cv(X,y,k=6,lam=1.,gap=7,ret=False):
    n=len(y);f=np.arange(n)*k//n;p=np.empty(n)
    for i in range(k):
        te=f==i;idx=np.where(te)[0];tr=(np.arange(n)<idx[0]-gap)|(np.arange(n)>idx[-1]+gap);mu,sd=X[tr].mean(0),X[tr].std(0)+1e-9;Z=np.c_[np.ones(n),(X-mu)/sd]
        R=lam*np.eye(Z.shape[1]);R[0,0]=0;p[te]=Z[te]@np.linalg.solve(Z[tr].T@Z[tr]+R,Z[tr].T@y[tr])
    return p
def gain(y,p0,p1,nb=2000,bl=14,seed=0):
    d=np.abs(y-p0)-np.abs(y-p1);n=len(y);r=np.random.default_rng(seed);nblk=n//bl
    s=[d[(r.integers(0,n-bl,nblk)[:,None]+np.arange(bl)).ravel()].mean() for _ in range(nb)];base=np.abs(y-p0).mean();return base,np.abs(y-p1).mean(),100*d.mean()/base,100*np.percentile(s,[2.5,97.5])/base
if __name__=='__main__':
    D=pd.date_range('2019-03-05','2020-12-29',freq='D');dow=np.eye(7)[D.dayofweek][:,1:];s=np.c_[np.sin(2*np.pi*D.dayofyear/365),np.cos(2*np.pi*D.dayofyear/365)]
    T={'evening gen 16-20 | at 15h':(15,W(G,16,20,D)),'overnight pump 22-07 | at 21h':(21,W(P,22,31,D)),'max 2h gen next 24h | at 15h':(15,None),'gen next 24h | at 15h':(15,W(G,15,39,D)),'pump next 24h | at 21h':(21,W(P,21,45,D)),'gen 7-21 next day | at 21h':(21,W(G,31,45,D))}
    for n,(h,y) in T.items():
        if y is None: y=np.array([G.rolling(4).sum()[d+pd.Timedelta(hours=17):d+pd.Timedelta(hours=39)].max() for d in D])
        F=[dow,s]+[W(net,h-w,h,D)[:,None]/1e3 for w in(6,12,24,48,72,120,168)]
        F+=[W(q,h-24*k-12,h-24*k,D)[:,None]/1e3 for q in(P,G) for k in(0,.5,1,1.5,6.5)]
        X0=np.column_stack(F);l=L.reindex(D+pd.Timedelta(hours=h)).values/1e3;X1=np.c_[X0,l,l**2];lx=np.c_[X0*0+0,l][:,-1]
        b,a,gn,ci=gain(y,cv(X0,y),cv(X1,y));sd=np.abs(y-np.median(y)).mean();r=lambda u:u-np.c_[np.ones(len(y)),X0]@np.linalg.lstsq(np.c_[np.ones(len(y)),X0],u,rcond=None)[0]
        print(f'{n:32s} raw corr(level) {np.corrcoef(l,y)[0,1]:+.2f} partial {np.corrcoef(r(l),r(y))[0,1]:+.2f} | MAE none {sd:.0f} base {b:.0f} +level {a:.0f}  gain {gn:+.1f}% CI [{ci[0]:.1f},{ci[1]:.1f}]')
