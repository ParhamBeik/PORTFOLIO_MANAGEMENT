"""Optimum, KKT gradient, baselines and the main walk-forward test."""
from common import *
sel,m=load(); print('window',m.index.min(),m.index.max(),m.shape)
top,rank=r.select_top_returns_matrix(m)
o,res=maxsharpe(top)
print('res keys',list(res.keys()) if isinstance(res,dict) else type(res))
w=np.array(res['weights']) if isinstance(res,dict) and 'weights' in res else None
print('w',np.round(w,5) if w is not None else res)
mu=top.mean().values; S=np.cov(top.values.T,ddof=1)
def ins(w): return (w@mu-rf)/np.sqrt(w@S@w), w@mu, np.sqrt(w@S@w)
print('IN-SAMPLE 10 assets')
print(' optimal',ins(w))
print(' equal  ',ins(np.ones(10)/10))
wm=minvar(top); print(' minvar ',ins(wm),np.round(wm,4))
print(' best single',max((mu-rf)/np.sqrt(np.diag(S))))
print(' uncapped: ', end='')
o2=SharpeRatioOptimizerEnhanced(raw_data=top,risk_free_rate=rf,data_type='return',max_asset_weight=1.0)
r2=quiet(o2.run,returns_method='simple',strategy='smart_start',random_seed=42,verbose=False,track_history=False)
print(ins(np.array(r2['weights'])),np.round(r2['weights'],4))
# cond number
print(' cond(S)',np.linalg.cond(S),'min eig',np.linalg.eigvalsh(S).min())
# KKT multipliers check: gradient of S at w
sig=np.sqrt(w@S@w); g=(mu-(w@mu-rf)/sig**2*(S@w))/sig
print(' gradS',np.round(g,5))
# equal weight on all 49
print(' equal 49 pool',stats(m.mean(axis=1)))
# cloud
c=json.load(open(str(ROOT)+'/data/optimization_results/random_samples_cloud.json'))['samples']
sh=np.array([s['sharpe'] for s in c]); print(' cloud n',len(sh),sh.min(),np.median(sh),sh.max(), 'keys',list(c[0].keys())[:6])
# WALK-FORWARD on 213 common weeks of the 50-pool
full=common_weeks(sel); T=len(full); F=52; H=13
rows=[];series={k:[] for k in ['opt','eq10','mv10','eqpool']}
for t in range(F,T-H+1,H):
    form=full.iloc[t-F:t]; test=full.iloc[t:t+H]
    zr=form.eq(0).mean(); form=form.loc[:,zr[zr<=0.35].index]
    tp,_=r.select_top_returns_matrix(form)
    _,rs=maxsharpe(tp); wo=np.array(rs['weights']); wmv=minvar(tp)
    tt=test[tp.columns].values
    series['opt']+=list(tt@wo); series['eq10']+=list(tt.mean(axis=1)); series['mv10']+=list(tt@wmv); series['eqpool']+=list(test.values.mean(axis=1))
    muf=tp.mean().values; Sf=np.cov(tp.values.T,ddof=1)
    rows.append((str(form.index[-1]),(wo@muf-rf)/np.sqrt(wo@Sf@wo),stats(tt@wo)['sharpe'],stats(tt.mean(axis=1))['sharpe']))
print('WALK-FORWARD folds',len(rows),'test weeks',len(series['opt']),'test span',full.index[F],full.index[F+len(series['opt'])-1])
for k,v in series.items(): print(' ',k,{a:round(b,4) for a,b in stats(v).items()})
for x in rows: print('  ',x[0],'IS %.3f OOS %.3f eq10 %.3f'%x[1:])
print(' mean in-sample sharpe',np.mean([x[1] for x in rows]))
eq=np.array(series['eq10']);op=np.array(series['opt']);d=op-eq
print('paired t',d.mean()/(d.std(ddof=1)/len(d)**.5))
g=np.random.default_rng(1);sr=lambda x:(x.mean()-rf)/x.std(ddof=1)   # block bootstrap, blocks of 4 weeks
ix=[np.concatenate([np.arange(s,s+4) for s in g.integers(0,len(d)-3,len(d)//4)]) for _ in range(5000)]
print('Sharpe difference',sr(op)-sr(eq),'95% interval',np.percentile([sr(op[i])-sr(eq[i]) for i in ix],[2.5,97.5]).round(3))
