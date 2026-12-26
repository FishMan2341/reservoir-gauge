"""FROZEN CONFIRMATION RUN for Reservoir Gauge. See CANDIDATE.md and CHANGES_BEFORE_UNSEALING.md.
  python -W ignore code/confirm.py --dry      discovery data only (code test; numbers are in-sample)
  python -W ignore code/confirm.py --unseal   opens the holdout ONCE. Writes out/confirm_result.json
"""
import sys,os,json,subprocess;sys.path.insert(0,os.path.dirname(__file__))
import numpy as np,pandas as pd
from gauge import load,flows,eta_of,filt,smoother,stats,clipwalk
from live import live
from partial import table,estimate
from water import automask
from sites import UNITS
def one_per_day(ok,t):
    """images are independent looks only if they are on different days: keep the earliest usable scene of each date"""
    d=pd.DatetimeIndex(t).normalize();seen=set();k=np.zeros(len(ok),bool)
    for i in np.argsort(ns(t)):
        if ok[i] and d[i] not in seen: seen.add(d[i]);k[i]=True
    return k
C_DINO=9000.;S_HIND=.04;S_CAUS=.16;S_LIVE=.24;LAG=7;NVMIN=12;WIN=(24,48,120,168);DET=(7,14,30)
pear=lambda a,b:float(np.corrcoef(a,b)[0,1])
ns=lambda t:pd.DatetimeIndex(t).as_unit('ns').asi8
def at(s,t): return np.interp(ns(t),ns(s.index),s.values)
def elbow(P,G,N,e):
    """capacity: smallest C on a 2.5% grid at which the clipped share of output is <=0.75%"""
    c=(e*P-G).cumsum();top=float((c.rolling(48*14).max()-c.rolling(48*14).min()).quantile(.99));C=.5*top
    while C<3*top:
        _,u,d=clipwalk(P,G,N,e,0,C)
        if 100*(u+d)/G.sum()<=.75: return C
        C*=1.025
    return C
def eta_center(P,G,d=365): w=48*d;return (G.rolling(w,center=True,min_periods=48*120).sum()/P.rolling(w,center=True,min_periods=48*120).sum()).bfill().ffill()
def eta_trail(P,G,d=180): w=48*d;return (G.rolling(w,min_periods=48*60).sum()/P.rolling(w,min_periods=48*60).sum()).bfill()
def hindsight(P,G,N,C):
    e=eta_center(P,G).values;x,A,_,_=filt(P,G,N,e,0,C,s=S_HIND);x,B,_,_=filt(G.values[::-1],(e*P.values)[::-1],0*N.values,1.,0.,C,s=S_HIND);B=B[::-1];F=A.copy();F[:-1]*=B[1:];F/=np.maximum(F.sum(1,keepdims=True),1e-300)
    m,lo,hi=stats(x,F);return [pd.Series(v,index=P.index) for v in(m,lo,hi)]
def area(prefix,masks):
    z=np.load(prefix+'_bands.npz')
    if masks is None:
        ids=[k for k in z.files if 4<=int(k.split('_')[2][4:6])<=9 and np.isin(z[k][5],[8,9,10]).mean()<=.01];masks=automask(z,ids)
        if masks is None: return None
    t=table(z,masks);return t,masks
def shift_p(S,T,y):
    r=pear(at(S,T),y);n=len(S)//48;nl=np.array([pear(at(pd.Series(np.roll(S.values,48*d),index=S.index),T),y) for d in range(4,n-3)]);return r,float((1+(nl>=r).sum())/(1+len(nl))),float(np.percentile(nl,95))
def mboot(T,f,n=5000,seed=0):
    """bootstrap calendar months"""
    m=pd.DatetimeIndex(T).to_period('M').asi8 if hasattr(pd.DatetimeIndex(T).to_period('M'),'asi8') else np.array([x.ordinal for x in pd.DatetimeIndex(T).to_period('M')]);u=np.unique(m);ix=[np.where(m==k)[0] for k in u];r=np.random.default_rng(seed);v=[]
    for _ in range(n):
        i=np.concatenate([ix[k] for k in r.integers(0,len(u),len(u))]);v.append(f(i))
    return np.nanpercentile(v,[2.5,97.5]).tolist()
def methods(P,G,N,T,Sx,C):
    """every level estimate, at image times"""
    h,lo,hi=hindsight(P,G,N,C);o={'gauge_hindsight':at(h,T)}
    et=eta_trail(P,G).values;o['gauge_live']=live(T,(P,G,N),Sx,et,C=C,lag=LAG,s_m=S_CAUS,s_s=S_LIVE)[0][:,0] if Sx is not None else None
    w,*_=clipwalk(P,G,N,.75,0,9100. if C==C_DINO else C);o['clip75']=at(pd.Series(w,index=P.index),T);net=.75*P-G
    for k in WIN: o[f'net{k}']=at(net.rolling(2*k).sum().fillna(0),T)
    cap=9100. if C==C_DINO else C;b,*_=clipwalk(G[::-1],P[::-1]*.75,0*N[::-1],1.,0,cap);b=np.r_[b[::-1][1:],cap/2];o['clip75_twoway']=at(pd.Series((w+b)/2,index=P.index),T)
    c=net.cumsum()
    for k in DET: o[f'detrend{k}d']=at(c-c.rolling(48*k,center=True,min_periods=48).mean(),T)          # simple AND sees the future, like the hindsight gauge
    x,A,_,_=filt(P,G,N,et,0,C,s=S_CAUS);o['gauge_causal']=at(pd.Series(stats(x,A)[0],index=P.index),T)      # meter up to now, like the net-flow baselines
    return o,h
def sched(d,idx):
    from schedule import read,minutes,halfhour
    pn,bo=read(d+'/PN.csv.gz'),read(d+'/BOALF.csv.gz');t0,m=minutes(pn,bo,sorted(pn.bmUnit.unique()),idx[0].normalize(),idx[-1].normalize()+pd.Timedelta(days=1));x=pd.DataFrame({u:halfhour(t0,v[1]) for u,v in m.items()}).reindex(idx).fillna(0.)
    return (-x).clip(lower=0).sum(axis=1),x.clip(lower=0).sum(axis=1),(x>1).sum(axis=1).astype(float)
def gaps(path,idx):
    """half hours with some units missing, and with no unit at all (both are treated as zero flow)"""
    n=pd.read_csv(path,parse_dates=['t']).groupby('t').u.nunique().reindex(idx).fillna(0);return idx[(n<n.max()).values],idx[(n==0).values]
def main(dry):
    R={};M=dict(np.load('data/dino_masks.npz'));out='data' if dry else 'holdout'
    # ---- discovery calibration (always recomputed from discovery files; never sees holdout)
    g,_=load('data/dino_meter.csv.gz');P,G,N=flows(g);t0,_=area('data/dino',M);Y0,_,n0,f0=estimate(t0,M['core'].sum());ok=np.isfinite(Y0)&(n0>=NVMIN);c0=t0[ok];y0=Y0[ok];m0,_=methods(P,G,N,c0.tt,sched('data',P.index),C_DINO)
    curve={k:np.polyfit(y0,v,2) for k,v in m0.items()};base0={k:float(v.mean()) for k,v in m0.items()}
    # ---- Dinorwig test period
    if dry: g1,t1=g,t0
    else:
        g1,_=load('holdout/dino_meter.csv.gz');g1=pd.concat([g,g1[g1.index>g.index[-1]]]);P,G,N=flows(g1);t1,_=area('holdout/dino',M)
    # sector completion is calibrated on discovery scenes only, by stacking them in front
    if dry: T,y=c0.tt,y0;s,Y,nv=t0,Y0,n0;k=ok.values if hasattr(ok,'values') else ok;k6=np.isfinite(Y0);new=np.ones(len(s),bool)
    else:
        s=pd.concat([t0,t1],ignore_index=True);Y,_,nv,_=estimate(s,M['core'].sum(),cal=np.arange(len(s))<len(t0));new=np.arange(len(s))>=len(t0);k=one_per_day(np.isfinite(Y)&(nv>=NVMIN)&new,s.tt);k6=one_per_day(np.isfinite(Y)&new,s.tt);T,y=s.tt[k],Y[k]
    Sx=sched(out,P.index) if dry else tuple(pd.concat([a[a.index<=g.index[-1]],b[b.index>g.index[-1]]]) for a,b in zip(sched('data',g.index),sched('holdout',P.index)))
    lv,h=methods(P,G,N,T,Sx,C_DINO);h1=h if dry else h[h.index>g.index[-1]];r,p,q95=shift_p(h1,T,y);D={'n':len(y),'months':int(pd.DatetimeIndex(T).to_period('M').nunique())}
    D['r']=r;D['r_ci']=mboot(T,lambda i:pear(lv['gauge_hindsight'][i],y[i]));D['shift_p']=p;D['shift_null95']=q95;E={k:v-np.polyval(curve[k],y) for k,v in lv.items()}
    truth=np.polyval(curve['gauge_hindsight'],y)                      # satellite level in GWh through the curve frozen on discovery
    def lvl_err(k): return np.polyval(np.polyfit(m0[k],np.polyval(curve['gauge_hindsight'],y0),1),lv[k])-truth   # each method mapped to level on discovery only
    err={k:lvl_err(k) for k in lv};err['constant']=np.polyval(curve['gauge_hindsight'],y0).mean()-truth
    rm=lambda e:float(np.sqrt(np.mean(np.square(e))));D['rmse_MWh']={k:rm(v) for k,v in err.items()};D['r_all']={k:pear(v,y) for k,v in lv.items()}
    simple=['constant']+[f'net{k}' for k in WIN];b=min(simple,key=lambda k:D['rmse_MWh'][k]);D['best_simple']=b
    for j_ in('gauge_hindsight','gauge_live'): D[f'error_cut_{j_}']=1-rm(err[j_])/rm(err[b]);D[f'error_cut_{j_}_ci']=mboot(T,lambda i:1-rm(err[j_][i])/rm(err[b][i]))
    D['error_cut_vs_clip75']=1-rm(err['gauge_hindsight'])/rm(err['clip75']);D['error_cut_vs_clip75_ci']=mboot(T,lambda i:1-rm(err['gauge_hindsight'][i])/rm(err['clip75'][i]))
    # ---- gauge-free error: every method predicts lake AREA (hectares) through a straight line fitted on discovery
    eh={q:np.polyval(np.polyfit(m0[q]/1e3,y0,1),lv[q]/1e3)-y for q in lv};eh['constant']=y0.mean()-y;D['rmse_ha']={q:rm(v) for q,v in eh.items()}
    def cut(e,a,b_): return dict(cut=1-rm(e[a])/rm(e[b_]),ci=mboot(T,lambda i:1-rm(e[a][i])/rm(e[b_][i])),against=b_)
    bh=min(simple,key=lambda q:D['rmse_ha'][q]);dt=min([f'detrend{q}d' for q in DET],key=lambda q:D['rmse_ha'][q])
    D['ha_vs_best_simple']=cut(eh,'gauge_hindsight',bh);D['ha_vs_best_detrended']=cut(eh,'gauge_hindsight',dt)
    D['ha_vs_clip75']=cut(eh,'gauge_hindsight','clip75');D['ha_vs_clip75_twoway']=cut(eh,'gauge_hindsight','clip75_twoway');D['ha_causal_vs_best_simple']=cut(eh,'gauge_causal',bh);D['ha_causal_vs_clip75']=cut(eh,'gauge_causal','clip75')
    D['r_ci_all']={q:mboot(T,lambda i:pear(v[i],y[i])) for q,v in lv.items()}
    # ---- secondary sensitivities, never part of the pass rule
    hh=lambda t:at(h,t);D['loose_rule_6_sectors']=dict(n=int(k6.sum()),r=pear(hh(s.tt[k6]),Y[k6]),r_ci=mboot(s.tt[k6],lambda i:pear(hh(s.tt[k6])[i],Y[k6][i])))
    tt=pd.DatetimeIndex(T);o_=np.argsort(ns(T));wk=[];last=None
    for i in o_:
        if last is None or tt[i]-last>=pd.Timedelta(days=7): wk.append(i);last=tt[i]
    D['one_image_per_7_days']=dict(n=len(wk),r=pear(lv['gauge_hindsight'][wk],y[wk]))
    some,mt=gaps('data/dino_meter.csv.gz' if dry else 'holdout/dino_meter.csv.gz',P.index if dry else P.index[P.index>g.index[-1]])
    near=np.array([((mt<=x)&(mt>x-pd.Timedelta(days=3))).sum()>4 for x in tt]);D['meter_half_hours_some_unit_missing']=len(some);D['meter_half_hours_whole_station_missing']=len(mt);D['meter_missing_days']=sorted({str(x-pd.Timedelta('1min'))[:10] for x in mt});D['without_images_within_3d_after_gap']=dict(n=int((~near).sum()),r=pear(lv['gauge_hindsight'][~near],y[~near]))
    lake=np.asarray((s.core<.05)&(s.sd<.02)&(s.n98<.04)&(s.s98<.04));sc=s[[f'c{q}' for q in range(16)]].max(axis=1).values;dr=new&~lake&(sc<=.01);D['scenes']=dict(downloaded=int(new.sum()),lake_rule_ok=int((lake&new).sum()),kept=int(k.sum()),cloud_flag_clear_but_dropped_by_lake_rule=int(dr.sum()),gauge_level_of_those=np.round(hh(s.tt[dr])).tolist(),gauge_level_kept_quantiles=np.percentile(lv['gauge_hindsight'],[0,10,50,90,100]).round().tolist(),gauge_level_all_time_quantiles=np.percentile(h1,[0,10,50,90,100]).round().tolist())
    pd.DataFrame({'id':s.id.values[k],'time_utc':tt.strftime('%Y-%m-%d %H:%M:%S'),'area_ha':y,'sectors':np.asarray(nv)[k],**{q:v.round(1) for q,v in lv.items()},'satellite_level_MWh':truth.round(1)}).to_csv('out/dry_images.csv' if dry else 'out/confirm_images.csv',index=False,float_format='%.4f')
    A1=D['r']>=.85 and D['r_ci'][0]>=.75 and D['shift_p']<.01;A2=D['error_cut_gauge_hindsight']>=.40 and D['error_cut_gauge_hindsight_ci'][0]>.20;A2b=D['ha_vs_best_simple']['cut']>=.40 and D['ha_vs_best_simple']['ci'][0]>.20;A4=D['ha_vs_best_detrended']['ci'][0]>0;A3=D['r_all']['gauge_live']>=.75 and D['error_cut_gauge_live']>=.25 and D['error_cut_gauge_live_ci'][0]>0
    D.update(A1=A1,A2=A2,A2b=A2b,A4=A4,A3=A3,enough=len(y)>=40);R['dino']=D
    # ---- other lakes: no tuning, automatic mask, capacity from the clip elbow
    for site in(['dino'] if dry else ['ffes','crua']):
      try:
        g2,_=load(f'{out}/{site}_meter.csv.gz');P2,G2,N2=flows(g2);a=area(f'{out}/{site}',None)
        if a is None: R[site+'_auto']={'status':'NOT EVALUABLE: too few clear summer scenes for a mask'};continue
        t2,m2=a;Y2,_,nv2,_=estimate(t2,m2['core'].sum());k=one_per_day(np.isfinite(Y2)&(nv2>=NVMIN),t2.tt);T2,y2=t2.tt[k],Y2[k]
        if k.sum()<20: R[site+'_auto']={'status':'NOT EVALUABLE','n':int(k.sum())};continue
        C2=elbow(P2,G2,N2,eta_of(P2,G2,N2));h2,_,_=hindsight(P2,G2,N2,C2);r,p,q95=shift_p(h2,T2,y2);net=eta_of(P2,G2,N2)*P2-G2;m2_,_=methods(P2,G2,N2,T2,None,C2);m2_.pop('gauge_live')
        R[site+'_auto']=dict(n=int(k.sum()),C=float(C2),eta=float(eta_of(P2,G2,N2)),r=r,r_ci=mboot(T2,lambda i:pear(at(h2,T2)[i],y2[i])),shift_p=p,shift_null95=q95,area_ha=[float(y2.min()),float(y2.max())],net={w:pear(at(net.rolling(2*w).sum().fillna(0),T2),y2) for w in WIN},r_all={q:pear(v,y2) for q,v in m2_.items()},missing_half_hours=[len(q) for q in gaps(f'{out}/{site}_meter.csv.gz',P2.index)],scenes=len(t2),B=bool(r>=.70 and p<.01))
      except Exception as e: R[site+'_auto']={'status':'CRASHED','error':repr(e)}   # never lose the primary result
    f='out/dry_result.json' if dry else 'out/confirm_result.json';json.dump(R,open(f,'w'),indent=1,default=lambda o:o.item() if hasattr(o,'item') else str(o));print(open(f).read())
    print('PRIMARY',('PASS' if A1 and A2 and A2b and A4 and D['enough'] else 'INCONCLUSIVE (too few images)' if not D['enough'] else 'FAIL'),'(dry run: in-sample, means nothing)' if dry else '')
if __name__=='__main__':
    if '--dry' in sys.argv: main(True)
    elif '--unseal' in sys.argv:
        if os.path.exists('out/confirm_result.json'): sys.exit('Already run once.')
        os.makedirs('holdout',exist_ok=True);py=sys.executable;END='2026-12-01'
        for s in('dino','ffes','crua'):
            a='2021-01-01' if s=='dino' else '2019-02-01';run=lambda *c:subprocess.run([py,'-W','ignore',*c],check=True)
            if not os.path.exists(f'holdout/{s}_meter.csv.gz'): run('code/fetch_meter.py',f'holdout/{s}_meter.csv.gz',a,END,'--unseal',*UNITS[s])
            if not os.path.exists(f'holdout/{s}_scl.npz'): run('code/fetch_scl.py',s,a,'2026-11-30',f'holdout/{s}','--unseal')
            if not os.path.exists(f'holdout/{s}_bands.npz'): run('code/fetch_bands.py',s,f'holdout/{s}',f'holdout/{s}')
        if not os.path.exists('holdout/BOALF.csv.gz'): subprocess.run([py,'code/fetch_sched.py','holdout','2021-01-01',END,'--unseal',*UNITS['dino']],check=True)
        main(False)
    else: sys.exit('use --dry or --unseal')
