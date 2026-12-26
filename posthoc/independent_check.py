"""Second implementation, written from CANDIDATE.md without importing anything from code/. Run from the repository root after the test."""
import csv,gzip,json,datetime as dt,collections
import numpy as np
from scipy.ndimage import gaussian_filter1d,binary_dilation
T0=dt.datetime(2019,2,1);HH=1800
def meter(path,store):
    with gzip.open(path,'rt') as f:
        for r in csv.DictReader(f):
            i=int((dt.datetime.fromisoformat(r['t'])-T0).total_seconds()//HH);store[(i,r['u'])]=float(r['q'])
cut=int((dt.datetime(2021,1,1,0,30)-T0).total_seconds()//HH);d0={};meter('data/dino_meter.csv.gz',d0);d1={};meter('holdout/dino_meter.csv.gz',d1);q=dict(d0);q.update({k:v for k,v in d1.items() if k[0]>cut})
n=max(k[0] for k in q)+1;pump=np.zeros(n);gen=np.zeros(n)
for (i,u),v in q.items():
    if v<-10: pump[i]-=v
    if v>1: gen[i]+=v
first=min(k[0] for k in q)
# efficiency: output / pumping over +-6 months
cp,cg=np.r_[0,np.cumsum(pump)],np.r_[0,np.cumsum(gen)];h=48*365//2;idx=np.arange(n);a,b=np.maximum(idx-h,first),np.minimum(idx+h,n);eta=(cg[b]-cg[a])/(cp[b]-cp[a])
# forward-backward on a 25 MWh grid with true backward likelihoods
X=np.arange(0,9001,25.);m=len(X);flow=eta*pump-gen;sd=.04*(eta*pump+gen)
def step(p,f,s):
    pad=int(max(abs(f),1)//25)+int(6*s//25)+3;w=np.zeros(m+2*pad);w[pad:pad+m]=p;w=gaussian_filter1d(w,s/25,mode='constant') if s>1 else w
    pos=np.arange(len(w))-f/25;w=np.interp(pos,np.arange(len(w)),w,left=0,right=0);r=w[pad:pad+m].copy();r[0]+=.02*w[:pad].sum();r[-1]+=.02*w[pad+m:].sum();return r
def back(l,f,s):
    v=np.interp(X+f,X,l,left=np.nan,right=np.nan);v=np.where(X+f<0,.02*l[0],np.where(X+f>9000,.02*l[-1],v));return gaussian_filter1d(v,s/25,mode='nearest') if s>1 else v
F=np.empty((n,m),'f4');p=np.full(m,1/m)
for t in range(n):
    if pump[t]+gen[t]>0: p=step(p,flow[t],sd[t]);p/=p.sum()
    F[t]=p
L=np.empty(n);l=np.ones(m)
for t in range(n-1,-1,-1):
    g=F[t]*l;L[t]=(g@X)/g.sum()
    if pump[t]+gen[t]>0: l=back(l,flow[t],sd[t]);l/=l.max()
sec0=T0
def when(k): return dt.datetime.strptime(k.split('_')[2],'%Y%m%dT%H%M%S')
def level(x,k): return np.interp((when(k)-T0).total_seconds()/HH,np.arange(n),x)
# lake area
M=np.load('data/dino_masks.npz');core,ever,zone,ring,sec=[M[k] for k in('core','ever','zone','ring','sec')];buf=binary_dilation(ever,iterations=3)
def look(im):
    r=(im[:5].astype(float)-1000)/1e4;nir=r[3];c=np.median(nir[core]);good=c<.05 and nir[core].std()<.02 and all(np.percentile(r[b][core],98)-np.median(r[b][core])<.04 for b in(3,4));w=zone&(nir<c+.08);px=[];ok=[]
    for s in range(16):
        z=sec==s;px.append(w[z].sum());ok.append(np.isin(im[5][buf&z],[0,1,8,9,10,11]).mean()<=.03 and np.percentile(nir[ring&z],25)-c>=.08 and np.percentile(r[0][ring&z],90)<.16)
    return good,np.array(px,float),np.array(ok)
A,B=np.load('data/dino_bands.npz'),np.load('holdout/dino_bands.npz');S0={k:look(A[k]) for k in A.files};S1={k:look(B[k]) for k in B.files};ref=np.array([v[1] for v in S0.values() if v[0] and v[2].all()])
def area(v):
    if not v[0] or v[2].sum()<12: return None
    if v[2].all(): return (v[1].sum()+core.sum())/100
    x=ref[:,v[2]].sum(1);G=np.c_[x,np.ones(len(x))];k=np.linalg.lstsq(G,ref.sum(1),rcond=None)[0];return (k[0]*v[1][v[2]].sum()+k[1]+core.sum())/100
def pick(S):
    o={};
    for k in sorted(S,key=when):
        a=area(S[k])
        if a is not None: o.setdefault(when(k).date(),(k,a))
    return list(o.values())
D,H=pick(S0),pick(S1);yd,y=np.array([a for _,a in D]),np.array([a for _,a in H]);net=.75*pump-gen;cn=np.cumsum(net)
E={'gauge':L}
for w in(24,48,120,168): E[f'net{w}']=cn-np.r_[np.zeros(2*w),cn[:-2*w]]
def clip(f):
    e=4550.;o=[]
    for v in f: e=min(max(e+v,0),9100);o.append(e)
    return np.array(o)
fw=clip(net);bw=clip(-net[::-1])[::-1];E['clip one-way']=fw;E['clip two-way']=(fw+np.r_[bw[1:],4550])/2
for w in(7,14,30):
    k=48*w;c=np.r_[0,np.cumsum(cn)];lo,hi=np.maximum(idx-k//2,0),np.minimum(idx+k//2,n);E[f'centred {w}d']=cn-(c[hi]-c[lo])/(hi-lo)
mon=np.array([when(k).year*12+when(k).month for k,_ in H]);U=np.unique(mon);rng=np.random.default_rng(7);boots=[np.concatenate([np.where(mon==u)[0] for u in rng.choice(U,len(U))]) for _ in range(5000)]
r=lambda a,b:np.corrcoef(a,b)[0,1];rm=lambda e:np.sqrt(np.mean(e**2));V={};err={}
for k,x in E.items():
    v=np.array([level(x,i) for i,_ in H]);vd=np.array([level(x,i) for i,_ in D]);V[k]=v;err[k]=np.polyval(np.polyfit(vd,yd,1),v)-y
err['constant']=yd.mean()-y;print('discovery images',len(D),'r',round(r(np.array([level(L,i) for i,_ in D]),yd),4));print('holdout images',len(H),'months',len(U))
for k in err: print(f"{k:14s} error {rm(err[k]):.3f} ha"+('' if k=='constant' else f"  r {r(V[k],y):.4f}  95% {np.percentile([r(V[k][b],y[b]) for b in boots],[2.5,97.5]).round(3)}"))
for name,ks in(('best simple',['constant','net24','net48','net120','net168']),('best centred',['centred 7d','centred 14d','centred 30d']),('one-way clip',['clip one-way']),('two-way clip',['clip two-way'])):
    b=min(ks,key=lambda k:rm(err[k]));c=[1-rm(err['gauge'][i])/rm(err[b][i]) for i in boots];print(f"gauge error below {name} ({b}): {1-rm(err['gauge'])/rm(err[b]):.3f}  95% {np.percentile(c,[2.5,97.5]).round(3)}")
