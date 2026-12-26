import sys;sys.path.insert(0,'code')
from useful0 import *
from live import prep,live
def rd(n):
    d=pd.read_csv(f'data/{n}.csv.gz')
    for c in d.columns:
        if 'ime' in c: d[c]=pd.to_datetime(d[c]).dt.tz_localize(None)
    return d
def latest(d,D,h,a,b,val,agg,back=30):
    """last forecast published before day+h for hours a..b, aggregated"""
    d=d.sort_values('publishTime');pt=d.publishTime.values;st=d.startTime.values;v=d[val].values;o=np.full(len(D),np.nan)
    for i,x in enumerate(D):
        t=np.datetime64(x+pd.Timedelta(hours=h));j=np.searchsorted(pt,t,side='right');k=np.searchsorted(pt,t-np.timedelta64(back,'h'));s=st[k:j];m=(s>=np.datetime64(x+pd.Timedelta(hours=a)))&(s<np.datetime64(x+pd.Timedelta(hours=b)))
        if m.any(): o[i]=agg(pd.Series(v[k:j][m],index=s[m]).groupby(level=0).last())
    return pd.Series(o).ffill().bfill().values
def qr(X,y,tau,lam=1.):
    b=np.linalg.solve(X.T@X+lam*np.eye(X.shape[1]),X.T@y);b[0]+=np.quantile(y-X@b,tau);sc=y.std()
    for _ in range(80):
        r=y-X@b;w=np.where(r>0,tau,1-tau)/np.maximum(np.abs(r),.01*sc);W=X*w[:,None];R=lam*np.eye(X.shape[1])/sc;R[0,0]=0;b=np.linalg.solve(W.T@X+R,W.T@y)
    return b
def cvq(X,y,tau,k=6,gap=7,lam=3.):
    n=len(y);f=np.arange(n)*k//n;p=np.empty(n)
    for i in range(k):
        te=f==i;idx=np.where(te)[0];tr=(np.arange(n)<idx[0]-gap)|(np.arange(n)>idx[-1]+gap);mu,sd=X[tr].mean(0),X[tr].std(0)+1e-9;Z=np.c_[np.ones(n),(X-mu)/sd];p[te]=Z[te]@qr(Z[tr],y[tr],tau,lam)
    return p
def pin(y,p,tau): r=y-p;return np.where(r>0,tau*r,(tau-1)*r)
def cmp(l0,l1,nb=2000,bl=14,mask=None):
    d=l0-l1;m=np.ones(len(d),bool) if mask is None else mask;n=len(d);r=np.random.default_rng(0);S=[]
    for _ in range(nb):
        i=(r.integers(0,n-bl,n//bl)[:,None]+np.arange(bl)).ravel();i=i[m[i]];S.append(d[i].mean() if len(i) else np.nan)
    b=l0[m].mean();return b,100*d[m].mean()/b,100*np.nanpercentile(S,[2.5,97.5])/b
def hinge(l): return np.c_[l,np.minimum(l,2),np.minimum(l,4)]
def build():
    g,M,S=prep();P,G,N=M;e=eta_of(P,G,N);D=pd.date_range('2019-03-05','2020-12-29',freq='D');dow=np.eye(7)[D.dayofweek][:,1:];sea=np.c_[np.sin(2*np.pi*D.dayofyear/365),np.cos(2*np.pi*D.dayofyear/365)]
    wf,lo=rd('WINDFOR'),rd('LOLP');dem=rd('INDO').drop_duplicates('startTime').set_index('startTime').demand;dm=lambda a,b,f:np.array([f(dem[x+pd.Timedelta(hours=a):x+pd.Timedelta(hours=b-.5)]) for x in D]);mid=rd('MID').drop_duplicates('startTime').set_index('startTime').price.reindex(pd.date_range('2019-02-01','2021-01-01',freq='30min')).interpolate()
    def px(h): return np.array([[mid[x+pd.Timedelta(hours=h-6):x+pd.Timedelta(hours=h-.5)].mean(),mid[x+pd.Timedelta(hours=h-1.5):x+pd.Timedelta(hours=h-.5)].mean(),mid[x-pd.Timedelta(hours=8):x-pd.Timedelta(hours=4)].max(),mid[x:x+pd.Timedelta(hours=5)].min()] for x in D])
    ml=rd('MELS').sort_values('notificationTime')
    def mel(h):
        o=np.zeros(len(D))
        for u,d in ml.groupby('bmUnit'):
            for i,x in enumerate(D):
                t=x+pd.Timedelta(hours=h);j=d.notificationTime.searchsorted(t);q=d.iloc[max(0,j-400):j];q=q[(q.timeFrom<=x+pd.Timedelta(hours=18))&(q.timeTo>x+pd.Timedelta(hours=18))];o[i]+=q.levelFrom.iloc[-1] if len(q) else 0
        return o
    B={}
    for h,a,b in((15,16,20),(21,22,31)):
        net=e*P-G;mk=[dm(a,b,np.max)/1e4,dm(a,b,np.min)/1e4,latest(wf,D,h,a,b,'generation',np.mean)/1e3,latest(lo,D,h,a,b,'deratedMargin',np.min)/1e3]
        com=np.column_stack([dow,sea,px(h)]+mk+[mel(h)/1e3]);fl=lambda ws:np.column_stack([W(net,h-w,h,D)/1e3 for w in ws]);hd=lambda ks:np.column_stack([W(q,h-24*k-12,h-24*k,D)/1e3 for q in(P,G) for k in ks])
        B[h]=(np.c_[com,fl((12,24)),hd((0,.5))],np.c_[com,fl((6,12,24,48,72,120,168)),hd((0,.5,1,1.5,6.5))])
    x,A,_,_=filt(P,G,N,e,0,9000);L=pd.Series(stats(x,A)[0],index=P.index)
    lv={h:np.array([L[x+pd.Timedelta(hours=h)] for x in D])/1e3 for h in(15,21)}
    li={h:live(D+pd.Timedelta(hours=h),M,S,e)[0][:,0]/1e3 for h in(15,21)}
    Y={15:W(G,16,20,D),21:W(P,22,31,D)};pk=np.array([mid[x+pd.Timedelta(hours=16):x+pd.Timedelta(hours=19.5)].max() for x in D])
    return dict(D=D,B=B,lv=lv,li=li,Y=Y,pk=pk)
if __name__=='__main__':
    import pickle,os
    if not os.path.exists('data/useful.pkl'): pickle.dump(build(),open('data/useful.pkl','wb'))
    d=pickle.load(open('data/useful.pkl','rb'));D=d['D'];mar=d['B'][15][0][:,15];sc=(d['pk']>=np.quantile(d['pk'],.85))|(mar<=np.quantile(mar,.15));print('days',len(D),'scarce',sc.sum())
    for h,nm in((15,'evening output 16-20'),(21,'overnight pumping 22-07')):
        y=d['Y'][h]
        for bn,X in zip(('LITE','FULL'),d['B'][h]):
            for ln,l in(('causal',d['lv'][h]),('live',d['li'][h])):
                r=l if h==15 else 9-l;X1=np.c_[X,hinge(r)]
                for tn,f,loss in(('mean',lambda Z:cv(Z,y,lam=5.),lambda p:np.abs(y-p)),('q90',lambda Z:cvq(Z,y,.9),lambda p:pin(y,p,.9))):
                    l0,l1=loss(f(X)),loss(f(X1));a=cmp(l0,l1);b=cmp(l0,l1,mask=sc);print(f'{nm} {tn:4s} {bn} +{ln:6s} base {a[0]:.0f} gain {a[1]:+.1f}% [{a[2][0]:.1f},{a[2][1]:.1f}] | scarce {b[1]:+.1f}% [{b[2][0]:.1f},{b[2][1]:.1f}]')
    y=d['pk'];
    for bn,X in zip(('LITE','FULL'),d['B'][15]):
        a=cmp(np.abs(y-cv(X,y,lam=5.)),np.abs(y-cv(np.c_[X,hinge(d['lv'][15])],y,lam=5.)));print('evening peak price',bn,'+causal base',a[0].round(2),'gain',a[1].round(1),a[2].round(1))
