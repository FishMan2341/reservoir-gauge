import sys;sys.path.insert(0,'code')
import numpy as np,pandas as pd,json;from water import *
z=np.load('data/dino_bands.npz');M=np.load('data/dino_masks.npz');core,ever,zone,ring,sec=[M[k] for k in('core','ever','zone','ring','sec')]
def dil(m,n):
    for _ in range(n): m=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)
    return m
buf=dil(ever,3)
def qual(a,r):
    cl=np.isin(a[5][buf],[0,1,8,9,10,11]).mean();c=np.median(r[3][core]);l=min(np.percentile(r[3][ring&(sec==s)],25)-c for s in range(16));return cl,l,r[3][core].std(),c
def rules(a,r):
    c3=np.median(r[3][core]);c4=np.median(r[4][core]);yield 'W1_nir<.08',r[3]<.08
    for t in(.04,.06,.08,.10): yield f'W2_nir<core+{t}',r[3]<c3+t
    yield 'W3_ndwi>0',ndwi(r)>0
    yield 'W4_mndwi>0',mndwi(r)>0
    yield 'W5_scl6',a[5]==6
    for t in(.05,.08): yield f'W6_swir<core+{t}',r[4]<c4+t
    land=np.median(r[3][ring]);yield 'W7_nirmix',np.clip(1-(r[3]-c3)/(.5*(land-c3)),0,1)
if __name__=='__main__':
    H=(sec%2==0);O=[]
    for k in sorted(z.files,key=lambda k:k.split('_')[2]):
        a=z[k];r=refl(a);q=qual(a,r);row=dict(id=k,t=k.split('_')[2][1:] if 0 else k.split('_')[2],cl=q[0],lit=q[1],sd=q[2],c=q[3])
        for n,w in rules(a,r): w=np.where(zone,w,0.);row[n]=w.sum()+core.sum();row[n+'|A']=w[H].sum();row[n+'|B']=w[~H].sum()
        O.append(row)
    o=pd.DataFrame(O);o.to_pickle('data/dino_water.pkl')
    g=o[(o.cl<=.01)&(o.lit>=.10)&(o.sd<.02)&(o.c<.05)];print('clear scenes',len(g))
    N=[c for c in o.columns if c.startswith('W') and '|' not in c]
    for n in N:
        rh=g[n+'|A'].corr(g[n+'|B']);rs=g[n+'|A'].corr(g[n+'|B'],method='pearson');print(f'{n:18s} split-half r {rh:.3f} -> reliability {2*rh/(1+rh):.3f}  range {g[n].min():.0f}-{g[n].max():.0f} sd {g[n].std():.0f}')
    print(g[N].corr(method='pearson').round(2).to_string())
