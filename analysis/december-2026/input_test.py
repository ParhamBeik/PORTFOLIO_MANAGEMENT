"""Which estimated input is the weak point: shrinkage and true-value tests."""
# Which input causes the loss? Same 12 blocks, ten assets and 30% cap as the main walk-forward test.
from common import *
import cvxpy as cp
from sklearn.covariance import ledoit_wolf
full=common_weeks(load()[0]);T=len(full);F=52;H=13
def solve(mu,S,cap=.3):
    n=len(mu);e=mu-rf;S=(S+S.T)/2+1e-10*np.eye(n)
    y=cp.Variable(n);k=cp.Variable()
    if np.sort(e)[::-1][:3].sum()*.3+np.sort(e)[::-1][3]*.1>1e-6:
        cp.Problem(cp.Minimize(cp.quad_form(y,cp.psd_wrap(S))*1e-4),[e@y==1,cp.sum(y)==k,y>=0,y<=cap*k,k>=0]).solve(solver=cp.CLARABEL)
        if y.value is not None: return y.value/k.value,0
    cp.Problem(cp.Minimize(cp.quad_form(y,cp.psd_wrap(S))),[cp.sum(y)==1,y>=0,y<=cap]).solve(solver=cp.CLARABEL);return y.value,1
def js(mu,S,T):   # Jorion 1986 shrinkage toward the minimum-variance portfolio mean
    n=len(mu);Si=np.linalg.inv(S*(T-1)/(T-n-2));g=Si.sum(1)/Si.sum();m0=g@mu;d=mu-m0
    a=(n+2)/((n+2)+T*d@Si@d);return (1-a)*mu+a*m0,a
R={k:[] for k in['sample','lw','js','js+lw','minvar_lw','oracle_mean','oracle_cov','eq']};W={k:[] for k in R};fb={k:0 for k in R};A=[]
for t in range(F,T-H+1,H):
    fm=full.iloc[t-F:t];zr=fm.eq(0).mean();fm=fm.loc[:,zr[zr<=.35].index];tp,_=r.select_top_returns_matrix(fm)
    X=tp.values;Y=full.iloc[t:t+H][tp.columns].values;mu=X.mean(0);S=np.cov(X.T,ddof=1);L=ledoit_wolf(X)[0];ms,a=js(mu,S,F);A.append(a)
    V={'sample':(mu,S),'lw':(mu,L),'js':(ms,S),'js+lw':(ms,L),'minvar_lw':(mu*0,L),'oracle_mean':(Y.mean(0),S),'oracle_cov':(mu,np.cov(Y.T,ddof=1))}
    for k,(m_,s_) in V.items():
        w,f=solve(m_,s_);fb[k]+=f;R[k]+=list(Y@w);W[k].append(pd.Series(w,tp.columns))
    R['eq']+=list(Y.mean(1));W['eq'].append(pd.Series(.1,tp.columns))
eq=np.array(R['eq']);print('js intensity',np.round(A,2))
for k,v in R.items():
    d=np.array(v)-eq;s=stats(v);to=[W[k][0].sum()]+[W[k][i].sub(W[k][i-1],fill_value=0).abs().sum() for i in range(1,12)]
    t=d.mean()/(d.std(ddof=1)/156**.5) if k!='eq' else 0
    c=np.array(v);c[::13]-=.01*np.array(to)
    print('%-12s mean %.3f%% risk %.3f%% sharpe %+.3f t %+.2f fallback %d turnover/rebal %.2f sharpe@1%%cost %+.3f'%(k,s['mean']*100,s['vol']*100,s['sharpe'],t,fb[k],np.mean(to),stats(c)['sharpe']))
