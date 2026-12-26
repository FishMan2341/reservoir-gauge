import sys;sys.path.insert(0,'code')
from useful import *
import pickle
from sklearn.ensemble import HistGradientBoostingRegressor as H, ExtraTreesRegressor as XT
d=pickle.load(open('data/useful.pkl','rb'));D=d['D'];n=len(D)
for h in(15,21): d['B'][h]=tuple(pd.DataFrame(X).ffill().values for X in d['B'][h])
mar=d['B'][15][0][:,15];sc=(d['pk']>=np.quantile(d['pk'],.85))|(mar<=np.quantile(mar,.15))
def folds(k=6,gap=7):
    f=np.arange(n)*k//n
    for i in range(k): te=np.where(f==i)[0];yield (np.arange(n)<te[0]-gap)|(np.arange(n)>te[-1]+gap),te
def gb(Z,y,q=None):
    p=np.zeros(n)
    for tr,te in folds():
        for s in range(5): p[te]+=H(loss='quantile' if q else 'absolute_error',quantile=q,max_iter=120,learning_rate=.04,max_leaf_nodes=6,min_samples_leaf=15,l2_regularization=5,max_features=.5,random_state=s).fit(Z[tr],y[tr]).predict(Z[te])/5
    return p
def xt(Z,y):
    p=np.zeros(n)
    for tr,te in folds(): p[te]=XT(400,min_samples_leaf=4,max_features=.5,random_state=0,n_jobs=2).fit(Z[tr],y[tr]).predict(Z[te])
    return p
ae=lambda y,p:np.abs(y-p);pq=lambda y,p:pin(y,p,.9)
T={'ridge30':(lambda Z,y:cv(Z,y,lam=30.),ae),'boost':(gb,ae),'xtrees':(xt,ae),'q90 linear':(lambda Z,y:cvq(Z,y,.9,lam=30.),pq),'q90 boost':(lambda Z,y:gb(Z,y,.9),pq)}
def go(nm,y,Bs,lv,head):
    for bn,X in Bs:
        for tn,(f,loss) in T.items():
            l0=loss(y,f(X,y))
            for ln,l in lv:
                l1=loss(y,f(np.c_[X,(9-l if head else l)],y));a=cmp(l0,l1);b=cmp(l0,l1,mask=sc);print(f'{nm:20s} {bn} {tn:10s} +{ln:6s} base {a[0]:7.1f} gain {a[1]:+5.1f}% [{a[2][0]:+.1f},{a[2][1]:+.1f}] | scarce {b[1]:+5.1f}% [{b[2][0]:+.1f},{b[2][1]:+.1f}]',flush=True)
if __name__=='__main__':
    for h,nm in((15,'evening output'),(21,'overnight pumping')):
        go(nm,d['Y'][h],[('CAL ',d['B'][h][0][:,:16]),('LITE',d['B'][h][0]),('FULL',d['B'][h][1])],[('causal',d['lv'][h]),('live',d['li'][h])],h==21)
    go('evening peak price',d['pk'],[('LITE',d['B'][15][0]),('FULL',d['B'][15][1])],[('causal',d['lv'][15])],False)
