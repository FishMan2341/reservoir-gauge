# holdout power for A1 and A2. Dates drawn from discovery days at 11:30, clustered in 40 months; image error = k x discovery residual plus a month-level shared part
import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from gauge import *
g,_=load('data/dino_meter.csv.gz');P,G,N=flows(g);sm=pd.Series(np.load('data/smooth9000.npz')['m'],index=P.index);net=(.75*P-G);b=net.rolling(240).sum()
i=np.where((P.index.hour==11)&(P.index.minute==30))[0][10:];L=sm.values[i];B=b.values[i];k=np.polyfit(B,L,1);B=np.polyval(k,B);mon=pd.DatetimeIndex(P.index[i]).to_period('M').astype(str).values;um=np.unique(mon)
pear=lambda a,b:np.corrcoef(a,b)[0,1];r=np.random.default_rng(0)
def one(n,s,sh):
    q=n//40+1;I=[];M=[]
    for m in range(40): c=np.where(mon==r.choice(um))[0];j=r.choice(c,q,False);I+=list(j);M+=[m]*q
    sel=r.permutation(len(I))[:n];I=np.array(I)[sel];M=np.array(M)[sel];t=L[I]+s*np.sqrt(1-sh)*r.standard_normal(n)+s*np.sqrt(sh)*r.standard_normal(40)[M]
    e1,e2=L[I]-t,B[I]-t;f=lambda x:np.sqrt(np.mean(x*x));cut=1-f(e1)/f(e2);R=[];K=[];ix=[np.where(M==m)[0] for m in np.unique(M)]
    for _ in range(300): j=np.concatenate([ix[u] for u in r.integers(0,len(ix),len(ix))]);R.append(pear(L[I][j],t[j]));K.append(1-f(e1[j])/f(e2[j]))
    rr=pear(L[I],t);return rr,rr>=.85 and np.percentile(R,2.5)>=.75,cut>=.4 and np.percentile(K,2.5)>.2
for n in(45,75):
    for s in(370,570,750,900,1100): v=np.array([one(n,s,.3) for _ in range(300)],float);print(f'n {n} error {s} MWh: median r {np.median(v[:,0]):.2f}  A1 {v[:,1].mean():.2f}  A2 {v[:,2].mean():.2f}  both {(v[:,1]*v[:,2]).mean():.2f}',flush=True)
