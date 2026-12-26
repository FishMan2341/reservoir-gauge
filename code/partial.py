"""Area from whichever shoreline sectors are visible. Calibrated only on fully clear images of the same lake."""
import sys;sys.path.insert(0,'code')
import numpy as np,pandas as pd
from water import refl
from water import dil
def table(bands,M,thr=.08):
    core,ever,zone,ring,sec=[M[k] for k in('core','ever','zone','ring','sec')];buf=dil(ever,3);out=[]
    for k in bands.files:
        a=bands[k];r=refl(a);c=np.median(r[3][core]);cs=[r[3][core].std()]+[np.percentile(r[b][core],98)-np.median(r[b][core]) for b in(3,4)]
        w=(r[3]<c+thr)&zone;cl=np.isin(a[5],[0,1,8,9,10,11])
        row=dict(id=k,tt=pd.to_datetime(k.split('_')[2],format='%Y%m%dT%H%M%S'),core=c,sd=cs[0],n98=cs[1],s98=cs[2])
        for s in range(16):
            q=sec==s;row[f'n{s}']=w[q].sum();row[f'l{s}']=np.percentile(r[3][ring&q],25)-c;row[f'c{s}']=cl[buf&q].mean();row[f'b{s}']=np.percentile(r[0][ring&q],90)
        out.append(row)
    return pd.DataFrame(out).sort_values('tt').reset_index(drop=True)
def estimate(t,ncore,lmin=.08,bmax=.16,cmax=.03,need=6,cal=None):
    X=t[[f'n{s}' for s in range(16)]].values.astype(float)
    ok=(t[[f'l{s}' for s in range(16)]].values>=lmin)&(t[[f'c{s}' for s in range(16)]].values<=cmax)&(t[[f'b{s}' for s in range(16)]].values<bmax)
    lake=np.asarray((t.core<.05)&(t.sd<.02)&(t.n98<.04)&(t.s98<.04));full=lake&ok.all(1);src=full if cal is None else full&cal
    tot=X.sum(1);Y=np.full(len(t),np.nan);E=Y.copy()
    for i in np.where(lake)[0]:
        v=ok[i]
        if full[i]: Y[i]=tot[i];E[i]=0;continue
        if v.sum()<need or src.sum()<8: continue
        f=X[src][:,v].sum(1);k=np.polyfit(f,tot[src],1);Y[i]=np.polyval(k,X[i,v].sum());E[i]=(tot[src]-np.polyval(k,f)).std(ddof=2)
    return (Y+ncore)/100,E/100,ok.sum(1),full
