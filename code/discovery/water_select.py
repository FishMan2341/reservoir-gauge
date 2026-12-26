import sys;sys.path.insert(0,'code')
import numpy as np;from water import *
z=np.load('data/dino_bands.npz');K=sorted(z.files,key=lambda k:k.split('_')[2])
N=160;y,x=np.mgrid[:N,:N];cy,cx=80,83;ang=np.arctan2(y-cy,x-cx);sec=((ang+np.pi)/(2*np.pi)*16).astype(int)%16
R={k:refl(z[k]) for k in K};S={k:z[k][5] for k in K}
def dil(m,n):
    for _ in range(n): m=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)
    return m
def ero(m,n): return ~dil(~m,n)
def comp(m,seed=(80,83)):
    o=np.zeros_like(m);o[seed[0]-3:seed[0]+4,seed[1]-3:seed[1]+4]=True;o&=m
    while True:
        n=dil(o,1)&m
        if (n==o).all(): return o
        o=n
core0=np.zeros((N,N),bool);core0[66:92,72:92]=True
# first pass: clear scenes by SCL only, simple NIR rule -> always-wet core, ever-wet extent
clear0=[k for k in K if np.isin(S[k][40:122,50:120],[8,9,10]).mean()==0 and np.median(R[k][3][core0])<.03 and 4<=int(k.split('_')[2][4:6])<=9]
W=np.array([comp(R[k][3]<np.median(R[k][3][core0])+.07) for k in clear0]);occ=W.mean(0)
core=ero(occ>=.999,2);ever=occ>.03;zone=ever&~ero(occ>=.999,1);zone=dil(zone,1);ring=dil(dil(ever,1),4)&~dil(ever,2)
print('clear0',len(clear0),'core',core.sum(),'ever',ever.sum(),'zone',zone.sum(),'ring',ring.sum())
print(np.array2string(occ[44:120:3,52:118:2],formatter={'float':lambda v:'#' if v>.99 else '.' if v<.01 else str(int(v*10))},separator='',max_line_width=200))
def lit(k):
    c=np.median(R[k][3][core]);return np.array([np.percentile(R[k][3][ring&(sec==s)],25)-c for s in range(16)])
rows=[]
for k in K:
    b=dil(ever,3);cl=np.isin(S[k][b],[0,1,8,9,10,11]).mean();l=lit(k);cs=R[k][3][core]
    rows.append((k,cl,np.sort(l)[:3].round(3),cs.std().round(4),np.median(cs).round(3)))
for r in rows: print(r[0].split('_')[2][:8],round(r[1],3),r[2],r[3],r[4])
np.savez('data/dino_masks.npz',core=core,ever=ever,zone=zone,ring=ring,sec=sec,occ=occ)
