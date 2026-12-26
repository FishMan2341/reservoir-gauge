import numpy as np
from PIL import Image
def refl(a): return (a[:5].astype(float)-1000)/10000   # collection-1 offset -0.1, scale 1e-4 ; blue green red nir swir
def shift_est(a,ref,mask):
    """sub-pixel shift of image a against ref by phase correlation on land gradients (mask=True where usable)"""
    def pr(x):
        x=np.where(mask,x,np.nan);x=np.where(np.isfinite(x),x-np.nanmean(x),0.);w=np.outer(np.hanning(x.shape[0]),np.hanning(x.shape[1]));return np.fft.fft2(x*w)
    F=pr(a)*np.conj(pr(ref));c=np.fft.ifft2(F/(np.abs(F)+1e-9)).real;n,m=c.shape
    i,j=np.unravel_index(c.argmax(),c.shape)
    def par(l,c0,r): d=l-2*c0+r;return 0 if d==0 else .5*(l-r)/d
    di=par(c[(i-1)%n,j],c[i,j],c[(i+1)%n,j]);dj=par(c[i,(j-1)%m],c[i,j],c[i,(j+1)%m])
    return ((i+di+n/2)%n-n/2,(j+dj+m/2)%m-m/2,c.max())
def ndwi(r): return (r[1]-r[3])/np.maximum(r[1]+r[3],1e-3)
def mndwi(r): return (r[1]-r[4])/np.maximum(r[1]+r[4],1e-3)
def dil(m,n):
    for _ in range(n):
        p=np.pad(m,1);m=(p[1:-1,1:-1]|p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:])
    return m
def ero(m,n): return ~dil(~m,n)
def component(m,seed):
    o=np.zeros_like(m);o[seed]=True;o&=m
    while True:
        n=dil(o,1)&m
        if (n==o).all(): return o
        o=n
def automask(bands,ids_clear,radius=30):
    """lake masks from the images alone. Seed = darkest 5x5 patch (median NIR over clear summer scenes) within radius px of the centre."""
    R=[refl(bands[k])[3] for k in ids_clear]
    if len(R)<8: return None
    med=np.median(R,axis=0);n=med.shape[0];y,x=np.mgrid[:n,:n];c=np.cumsum(np.cumsum(np.pad(med,((1,0),(1,0))),0),1);b=np.full((n,n),9.);b[2:n-2,2:n-2]=(c[5:,5:]-c[:-5,5:]-c[5:,:-5]+c[:-5,:-5])/25
    b[np.hypot(y-n/2,x-n/2)>radius]=9.;s=np.unravel_index(b.argmin(),b.shape);p=(slice(s[0]-2,s[0]+3),slice(s[1]-2,s[1]+3))
    W=np.array([component(r<np.median(r[p])+.07,s) for r in R]);occ=W.mean(0);wet=ero(occ>=.999,1);core=ero(occ>=.999,2);ever=occ>.03
    if core.sum()<100: return None
    zone=dil(ever&~wet,1);ring=dil(ever,5)&~dil(ever,2);cy,cx=y[ever].mean(),x[ever].mean();sec=((np.arctan2(y-cy,x-cx)+np.pi)/(2*np.pi)*16).astype(int)%16
    return dict(core=core,ever=ever,zone=zone,ring=ring,sec=sec,occ=occ)
