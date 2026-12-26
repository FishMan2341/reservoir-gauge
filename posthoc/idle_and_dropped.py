"""After the fact. (1) images taken while the station stood still are one look, not many. (2) which clear scenes did the lake rule drop, and what do they show?"""
import sys;sys.path.insert(0,'code');sys.argv=['x']
from confirm import *
from PIL import Image,ImageDraw
from water import refl
d=pd.read_csv('out/confirm_images.csv',parse_dates=['time_utc']);d0=pd.read_csv('out/dry_images.csv')
g,_=load('data/dino_meter.csv.gz');g1,_=load('holdout/dino_meter.csv.gz');q=pd.concat([g,g1[g1.index>g.index[-1]]]);P,G,N=flows(q);f=(P+G).cumsum()
idle=(P+G)==0;run=(~idle).cumsum();L=idle.groupby(run).sum();L=L[L>48*3];print('standstills over 3 days (start, days):',[(str(P.index[(run==k).values.argmax()])[:10],round(v/48,1)) for k,v in L.items()])
grp=[0]
for i in range(1,len(d)): grp.append(grp[-1]+int(at(f,[d.time_utc[i]])[0]-at(f,[d.time_utc[i-1]])[0]>50))
d['state']=grp;print('images',len(d),'distinct lake states',d.state.nunique());M=['gauge_hindsight','clip75','clip75_twoway','net48','net120','detrend30d','gauge_causal','gauge_live'];rm=lambda e:float(np.sqrt(np.mean(np.square(e))))
def gates(x,T,name):
    y=x.area_ha.values;e={k:np.polyval(np.polyfit(d0[k],d0.area_ha,1),x[k].values)-y for k in d0.columns if k in x and k not in('id','time_utc','area_ha','sectors','satellite_level_MWh')};e['constant']=d0.area_ha.mean()-y
    s=min(['constant']+[f'net{k}' for k in WIN],key=lambda k:rm(e[k]));c=min([f'detrend{k}d' for k in DET],key=lambda k:rm(e[k]));v=x.gauge_hindsight.values;ci=mboot(T,lambda i:pear(v[i],y[i]));cut=lambda b:(round(1-rm(e['gauge_hindsight'])/rm(e[b]),3),[round(z,3) for z in mboot(T,lambda i:1-rm(e['gauge_hindsight'][i])/rm(e[b][i]))])
    print(f'\n{name}: n {len(x)}  r {pear(v,y):.3f} {np.round(ci,3)}  error {rm(e["gauge_hindsight"]):.2f} ha | below {s}',cut(s),'| below',c,cut(c),'| below one-way clip',cut('clip75'),'| below two-way clip',cut('clip75_twoway'));print('   r of others',{k:round(pear(x[k],y),3) for k in M})
gates(d,d.time_utc,'as frozen')
first=d.groupby('state').first().reset_index();gates(first,first.time_utc,'one image per lake state')
num=d.drop(columns=['id','time_utc']).groupby('state').mean().reset_index();num['time_utc']=first.time_utc;gates(num,num.time_utc,'average per lake state')
gates(d[d.time_utc.dt.year!=2023].reset_index(drop=True),d[d.time_utc.dt.year!=2023].time_utc,'without 2023')
o=d.drop(index=d.index[(d.time_utc.dt.date.astype(str)=='2024-10-05')]).reset_index(drop=True);gates(o,o.time_utc,'without 2024-10-05 (worst miss, for information only)')
# dropped scenes
z=np.load('holdout/dino_bands.npz');MK=dict(np.load('data/dino_masks.npz'));t=table(z,MK);lake=np.asarray((t.core<.05)&(t.sd<.02)&(t.n98<.04)&(t.s98<.04));sc=t[[f'c{k}' for k in range(16)]].max(axis=1).values;dr=t[~lake&(sc<=.01)].copy()
h=hindsight(P,G,N,9000.)[0];dr['gauge']=at(h,dr.tt);print('\n',dr[['tt','core','sd','n98','s98','gauge']].round(3).to_string())
def show(ids,lab,out):
    s=260;c=6;im=Image.new('RGB',(c*s,(len(ids)+c-1)//c*s));w=ImageDraw.Draw(im)
    for n,(i,l) in enumerate(zip(ids,lab)): r=refl(z[i]);im.paste(Image.fromarray((np.clip(r[[4,3,1]]/.3,0,1)**.6*255).transpose(1,2,0).astype('uint8')).resize((s-4,s-4)),(n%c*s,n//c*s));w.text((n%c*s+5,n//c*s+5),l,fill='yellow')
    im.save(out)
show(list(dr.id),[f'{str(a)[:10]} gauge {b:.0f}' for a,b in zip(dr.tt,dr.gauge)],'posthoc/dropped_clear_scenes.png')
print('\nlevel around the worst miss');x=pd.DataFrame({'pump':P,'gen':G,'h':h})['2024-09-18':'2024-10-12'];print(x.resample('D').agg({'pump':'sum','gen':'sum','h':['min','max']}).round(0).to_string())
