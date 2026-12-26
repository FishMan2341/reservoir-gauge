"""After the fact: second lakes, how the images and gauge differ; areas of the dropped low-lake scenes at Dinorwig."""
import sys;sys.path.insert(0,'code');sys.argv=['x']
from confirm import *
from water import refl
from PIL import Image
for s in('ffes','crua'):
    g,_=load(f'holdout/{s}_meter.csv.gz');P,G,N=flows(g);t,m=area('holdout/'+s,None);Y,_,nv,_=estimate(t,m['core'].sum());k=one_per_day(np.isfinite(Y)&(nv>=12),t.tt);T,y=t.tt[k],Y[k];yr=T.dt.year
    e=eta_of(P,G,N);C=elbow(P,G,N,e);h=at(hindsight(P,G,N,C)[0],T);f=(P+G).cumsum();a=at(f,T);st=1+(np.diff(a)>50).sum()
    print(s,'images',len(y),'distinct states',st,'C',round(C),'r by year',{int(v):(int((yr==v).sum()),round(pear(h[yr==v],y[yr==v]),2)) for v in sorted(set(yr)) if (yr==v).sum()>4})
    print('   eta by year',(G.groupby(G.index.year).sum()/P.groupby(P.index.year).sum()).round(3).to_dict(),' other capacities (not a rerun, for reading only)',{c:round(pear(at(hindsight(P,G,N,c)[0],T),y),2) for c in((1500.,3000.) if s=='ffes' else (7000.,10000.))})
z=np.load('holdout/dino_bands.npz');M=np.load('data/dino_masks.npz')
from water import component
for k in sorted(z.files,key=lambda k:k.split('_')[2]):
    if k.split('_')[2][:6] in('202504','202505','202507'):
        r=refl(z[k])[3];c=np.median(r[M['core']]);w=component(r<c+.08,(80,83));cl=np.isin(z[k][5][M['ever']],[8,9,10]).mean()
        if cl<.02 and c<.05: print(k[:35],'whole-lake area ha',w.sum()/100,'core still wet',round(float(w[M['core']].mean()),3))
