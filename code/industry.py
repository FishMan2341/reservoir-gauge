"""Descriptive measures named before unsealing in INDUSTRY_USE.md. No forecast, no test.   --dry: discovery years only"""
import sys,os,json;sys.path.insert(0,os.path.dirname(__file__))
from confirm import *
dry='--dry' in sys.argv;CAP=1728.;FULL={'dino':9100.}
def limit(files,idx):
    d=pd.concat([pd.read_csv(f) for f in files])
    for c in('timeFrom','timeTo','notificationTime'): d[c]=pd.to_datetime(d[c]).dt.tz_localize(None)
    d=d.sort_values('notificationTime',kind='stable');o={}
    for u,x in d.groupby('bmUnit'):                                 # limit in force at each stamp: later submissions overwrite earlier ones
        v=np.full(len(idx),np.nan);i=idx.searchsorted(x.timeFrom.values);j=idx.searchsorted(x.timeTo.values)
        for a,b,l in zip(i,j,x.levelFrom.values): v[a:b]=l
        o[u]=v
    return pd.DataFrame(o,index=idx).ffill()
R={}
g,_=load('data/dino_meter.csv.gz');sites={'dino':g}
if not dry:
    g1,_=load('holdout/dino_meter.csv.gz');sites['dino']=pd.concat([g,g1[g1.index>g.index[-1]]])
    for s in('ffes','crua'): sites[s]=load(f'holdout/{s}_meter.csv.gz')[0]
for s,q in sites.items():
    q=q[q.index<=('2021-01-01' if dry else '2026-12-01')];P,G,N=flows(q);C=C_DINO if s=='dino' else elbow(P,G,N,eta_of(P,G,N));h=hindsight(P,G,N,C)[0];yr=(q.index-pd.Timedelta('1min')).year;draw=(-q).clip(lower=0).sum(axis=1)
    t=pd.DataFrame({'days':P.groupby(yr).size()/48,'output_GWh':G.groupby(yr).sum()/1e3,'pumping_GWh':P.groupby(yr).sum()/1e3})
    t['round_trip_eff']=t.output_GWh/t.pumping_GWh;t['eff_all_draw']=t.output_GWh/(draw.groupby(yr).sum()/1e3);t['full_cycles_per_year']=t.output_GWh*1e3/FULL.get(s,C)/t.days*365.25
    t['share_time_under_20pct']=(h<.2*C).groupby(yr).mean();t['share_time_over_80pct']=(h>.8*C).groupby(yr).mean();sw=h.groupby((h.index-pd.Timedelta('1min')).normalize()).agg(lambda v:v.max()-v.min());t['median_daily_swing_MWh']=sw.groupby(sw.index.year).median()
    if s=='dino':
        m=limit(['data/MELS.csv.gz']+([] if dry else ['holdout/MELS.csv.gz']),q.index);k=(m.index.hour==16)&(m.index.minute==0);M=m[k].sum(axis=1);L=h[k];H=(L/M.where(M>0));y=M.index.year
        t['declared_MW_mean_16h']=M.groupby(y).mean();t['declared_share_of_1728MW']=M.groupby(y).mean()/CAP;t['days_with_a_unit_at_zero']=(m[k]<=0).any(axis=1).groupby(y).mean()
        t['median_hours_at_declared_power']=H.groupby(y).median();t['share_days_under_4h']=(H<4).groupby(y).mean();t['share_days_under_2h']=(H<2).groupby(y).mean()
        ok=M>0;R['dino_level_vs_declared_r']=float(np.corrcoef(L[ok],M[ok])[0,1]);R['dino_all_years_16h']=dict(days=int(ok.sum()),median_hours=float(H.median()),under_4h=float((H[ok]<4).mean()),under_2h=float((H[ok]<2).mean()),declared_MW_mean=float(M.mean()))
    R[s]={'capacity_used_MWh':float(C),'by_year':t.round(3).T.to_dict()}
    print(s,round(C));print(t.round(3).T.to_string())
json.dump(R,open('out/dry_industry.json' if dry else 'out/industry.json','w'),indent=1,default=float);print({k:v for k,v in R.items() if k not in sites})
