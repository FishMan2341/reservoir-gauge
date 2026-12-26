"""Reservoir Gauge: stored energy from a pumped-storage meter alone.
Water balance  E' = E + eta*P - G - b*N   (P pumping MWh, G output MWh, N units generating), 0<=E<=C.
A histogram (grid) filter carries the whole probability distribution of E. The physical limits do the correcting:
probability mass that would lie below empty or above full is removed, which is what resets the drift.
"""
import numpy as np,pandas as pd
AUX=10.   # MWh per half hour per unit: smaller draws are motors spinning in air and station load, not pumping
def load(path):
    d=pd.read_csv(path,parse_dates=['t']);g=d.pivot_table(index='t',columns='u',values='q')
    full=pd.date_range(g.index[0],g.index[-1],freq='30min');g=g.reindex(full);miss=g.isna().any(axis=1);return g.fillna(0.),miss
def flows(g):
    P=(-g).where(g<-AUX,0.).sum(axis=1);G=g.where(g>1.,0.).sum(axis=1);N=(g>1.).sum(axis=1).astype(float);return P,G,N
def eta_of(P,G,N,b=0.): return (G.sum()+b*N.sum())/P.sum()
def shift(p,k):
    """move density by k cells (fractional), returns density and mass lost past each end"""
    n=len(p);i=int(np.floor(k));f=k-i;q=np.zeros(n);lo=hi=0.
    for j,w in((i,1-f),(i+1,f)):
        if w==0: continue
        if j>=0: q[j:]+=w*p[:n-j];hi+=w*p[n-j:].sum() if j else 0.
        else: q[:j]+=w*p[-j:];lo+=w*p[:-j].sum()
    return q,lo,hi
def filt(P,G,N,eta,b,C,s=.04,cell=50.,smooth=False,soft=0.02,p0=None):
    """s: relative flow error per half hour. soft: share of out-of-range mass kept at the wall (never all-zero)."""
    n=int(round(C/cell))+1;x=np.arange(n)*cell;p=np.full(n,1/n) if p0 is None else p0
    P,G,N=map(np.asarray,(P,G,N));eta=np.broadcast_to(eta,len(P));T=len(P);A=np.empty((T,n),'f4');ll=0.;clip=0.
    for t in range(T):
        d=(eta[t]*P[t]-G[t]-b*N[t])/cell
        if P[t]+G[t]>0:
            sd=s*(eta[t]*P[t]+G[t])/cell;v=sd*sd
            # discrete diffusion with the right variance, done as repeated 3-point steps
            m=max(1,int(np.ceil(v/.5)));w=v/m/2;w0=0.
            q=np.pad(p,m+1)
            for _ in range(m): q=(1-2*w)*q+w*(np.roll(q,1)+np.roll(q,-1))
            # move; pad covers everything the walls could remove
            big=np.zeros(n+2*(m+1)+0);big[:]=q;off=m+1;pos=np.arange(len(big))-off+d
            lo=np.floor(pos).astype(int);f=pos-lo;r=np.zeros(n);a=b_=0.
            for j,ww in((lo,1-f),(lo+1,f)):
                k=big*ww;a+=k[j<0].sum();b_+=k[j>=n].sum();ok=(j>=0)&(j<n);np.add.at(r,j[ok],k[ok])
            r[0]+=soft*a;r[-1]+=soft*b_;z=r.sum();ll+=np.log(z);p=r/z;clip+=a+b_
        A[t]=p
    return x,A,ll,clip
def stats(x,A):
    c=A.cumsum(axis=1);q=lambda a:x[(c>=a).argmax(axis=1)];return A@x,q(.1),q(.9)
def clipwalk(P,G,N,eta,b,C,l0=None):
    d=np.asarray(eta*P-G-b*N);l=C/2 if l0 is None else l0;L=np.empty(len(d));cu=cd=0.
    for i,v in enumerate(d):
        l+=v
        if l>C: cu+=l-C;l=C
        elif l<0: cd-=l;l=0.
        L[i]=l
    return L,cu,cd
def smoother(P,G,N,eta,b,C,**k):
    """two-sided estimate: forward filter times the filter run backwards in time (uniform prior)"""
    P,G,N=map(np.asarray,(P,G,N));x,A,ll,_=filt(P,G,N,eta,b,C,**k)
    # reversed: E_{t} = E_{t+1} - d_{t+1}; swap roles of pumping and generation
    x,B,_,_=filt(G[::-1],eta*P[::-1],0*N,1.,0.,C,**k);B=B[::-1]          # B[t] = p(E before step t | steps t..T)
    F=A.copy();F[:-1]*=B[1:];F/=F.sum(axis=1,keepdims=True);return x,F
