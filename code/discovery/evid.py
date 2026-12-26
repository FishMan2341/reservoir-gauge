import sys;sys.path.insert(0,'code')
from gauge import *
g,_=load('data/dino_meter.csv.gz');P,G,N=flows(g)
R=[]
def run(b,de,C,s):
    e=eta_of(P,G,N,b)+de;x,A,ll,cl=filt(P,G,N,e,b,C,s=s,cell=100.);R.append((b,de,C,s,round(ll,1),round(cl,3)));print(*R[-1],flush=True)
for C in(7500,8000,8500,9000,9500,10000,11000): run(0,0,C,.04)
for s in(.02,.03,.06,.09): run(0,0,9000,s)
for b in(-3,3,6): run(b,0,9000,.04)
for de in(-.01,-.005,.005,.01): run(0,de,9000,.04)
