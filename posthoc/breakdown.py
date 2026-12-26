"""After the fact: results by year, season, satellite; largest errors with a picture. Reads out/confirm_images.csv."""
import sys;sys.path.insert(0,'code')
import numpy as np,pandas as pd
from PIL import Image,ImageDraw
from water import refl
d=pd.read_csv('out/confirm_images.csv',parse_dates=['time_utc']);d0=pd.read_csv('out/dry_images.csv');k=np.polyfit(d0.gauge_hindsight/1e3,d0.area_ha,1);d['pred']=np.polyval(k,d.gauge_hindsight/1e3);d['err_ha']=d.pred-d.area_ha;d['err_MWh']=d.gauge_hindsight-d.satellite_level_MWh;d['sat']=d.id.str[:3]
kc=np.polyfit(d0.clip75/1e3,d0.area_ha,1);kt=np.polyfit(d0.clip75_twoway/1e3,d0.area_ha,1);kn=np.polyfit(d0.net120,d0.area_ha,1)
d['e1']=np.polyval(kc,d.clip75/1e3)-d.area_ha;d['e2']=np.polyval(kt,d.clip75_twoway/1e3)-d.area_ha;d['en']=np.polyval(kn,d.net120)-d.area_ha
rm=lambda e:np.sqrt((e**2).mean())
def row(g): return pd.Series(dict(n=len(g),r=np.corrcoef(g.gauge_hindsight,g.area_ha)[0,1] if len(g)>3 else np.nan,r_oneway=np.corrcoef(g.clip75,g.area_ha)[0,1] if len(g)>3 else np.nan,r_twoway=np.corrcoef(g.clip75_twoway,g.area_ha)[0,1] if len(g)>3 else np.nan,err_ha=rm(g.err_ha),bias_ha=g.err_ha.mean(),oneway_ha=rm(g.e1),twoway_ha=rm(g.e2),net120_ha=rm(g.en),area_min=g.area_ha.min(),area_max=g.area_ha.max()))
m=d.time_utc.dt.month;d['season']=np.select([m.isin([3,4,5]),m.isin([6,7,8]),m.isin([9,10,11])],['Mar-May','Jun-Aug','Sep-Nov'],'Dec-Feb')
for c in(d.time_utc.dt.year.rename('year'),d.season,d.sat): print(pd.DataFrame({a:row(g) for a,g in d.groupby(c)}).T.round(3).to_string(),'\n')
w=d.reindex(d.err_ha.abs().sort_values(ascending=False).index).head(8);print(w[['time_utc','sectors','area_ha','pred','err_ha','gauge_hindsight','gauge_causal','clip75_twoway','satellite_level_MWh']].round(2).to_string())
z=np.load('holdout/dino_bands.npz');M=np.load('data/dino_masks.npz');s=300;im=Image.new('RGB',(4*s,2*2*s));dr=ImageDraw.Draw(im)
for n,(i,x) in enumerate(w.iterrows()):
    a=z[x.id];r=refl(a);rgb=(np.clip(r[[4,3,1]]/.3,0,1)**.6*255).transpose(1,2,0).astype('uint8');wat=(r[3]<np.median(r[3][M['core']])+.08)&M['zone'];o=rgb.copy();o[wat]=[0,160,255];o[M['core']]=[0,60,200]
    X,Y=n%4*s,n//4*2*s;im.paste(Image.fromarray(rgb).resize((s-4,s-4)),(X,Y));im.paste(Image.fromarray(o).resize((s-4,s-4)),(X,Y+s));dr.text((X+5,Y+5),f'{str(x.time_utc)[:10]} err {x.err_ha:+.1f} ha sect {x.sectors}',fill='yellow')
im.save('posthoc/largest_errors.png')
