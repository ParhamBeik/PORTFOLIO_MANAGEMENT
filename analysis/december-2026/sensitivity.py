"""Second (convex) solver and the nine cap and window settings."""
# December checks: cap/formation sensitivity, exact convex cross-check, frontier endpoints
import re,sys
from common import *
import cvxpy as cp
sel,m=load();top,_=r.select_top_returns_matrix(m)
def convex(df,cap):
    mu=df.mean().values-rf;S=np.cov(df.values.T,ddof=1);n=len(mu);y=cp.Variable(n);k=cp.Variable()
    p=cp.Problem(cp.Minimize(cp.quad_form(y,cp.psd_wrap(S))),[mu@y==1,cp.sum(y)==k,y>=0,y<=cap*k,k>=0])
    if mu.max()<=0: return None
    p.solve(solver=cp.CLARABEL);return y.value/k.value if y.value is not None else None
wc=convex(top,.3);_,res=maxsharpe(top);wo=np.array(res['weights']);mu=top.mean().values;S=np.cov(top.values.T,ddof=1)
f=lambda w:(w@mu-rf)/np.sqrt(w@S@w)
print('convex',f(wc),'slsqp',f(wo),'max weight diff',abs(wc-wo).max())
srt=np.sort(mu)[::-1];print('max feasible return',(.3*srt[:3].sum()+.1*srt[3])*100,'minvar',minvar(top)@mu*100,'opt',wo@mu*100)
full=common_weeks(sel);T=len(full);H=13
start=104
print('common test weeks from',full.index[start])
for F in(26,52,104):
  for c in(.2,.3,.5):
    o=[];e=[]
    for t in range(start,T-H+1,H):
        fm=full.iloc[t-F:t];zr=fm.eq(0).mean();fm=fm.loc[:,zr[zr<=.35].index];tp,_=r.select_top_returns_matrix(fm);w=convex(tp,c)
        if w is None: w=minvar(tp)
        x=full.iloc[t:t+H][tp.columns].values;o+=list(x@w);e+=list(x.mean(1))
    d=np.array(o)-np.array(e);print(F,c,'n',len(o),'opt %.3f eq %.3f diff t %.2f'%(stats(o)['sharpe'],stats(e)['sharpe'],d.mean()/(d.std(ddof=1)/len(d)**.5)),flush=True)
