"""Redraws the efficient frontier over its full range."""
import json,numpy as np
from common import *
import cvxpy as cp,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
sel,m=load();top,_=r.select_top_returns_matrix(m)
mu=top.mean().values;S=np.cov(top.values.T,ddof=1);n=len(mu)
def mv(t=None):
    w=cp.Variable(n);c=[cp.sum(w)==1,w>=0,w<=.3]+([mu@w>=t] if t is not None else []);p=cp.Problem(cp.Minimize(cp.quad_form(w,cp.psd_wrap(S))),c);p.solve(solver=cp.CLARABEL);return w.value
w0=mv();hi=(np.sort(mu)[::-1][:3].sum()*.3+np.sort(mu)[::-1][3]*.1)
P=[(np.sqrt(w@S@w)*100,w@mu*100) for w in [mv(t) for t in np.linspace(w0@mu,hi-1e-9,60)]]
print('start',P[0],'end',P[-1],'max sharpe on grid',max((y/100-rf)/(x/100) for x,y in P))
D=str(ROOT)+'/data/optimization_results/';c=json.load(open(D+'random_samples_cloud.json'))['samples']
plt.rcParams.update({'font.size':9,'font.family':'serif'});fig,ax=plt.subplots(figsize=(5.6,3.1))
sc=ax.scatter([s['risk']*100 for s in c],[s['return']*100 for s in c],c=[s['sharpe'] for s in c],s=1.2,cmap='viridis',alpha=.5,linewidths=0,rasterized=True)
ax.plot(*zip(*P),color='k',lw=1.6,label='Efficient frontier')
ax.scatter([3.6497],[1.3537],marker='s',s=28,color='#1f4e9c',zorder=5,label='Equal weight (0.233)');ax.scatter([2.9573],[1.2314],marker='^',s=34,color='#2e7d32',zorder=5,label='Minimum variance (0.246)');ax.scatter([3.5598],[1.8006],marker='*',s=130,color='#b22222',zorder=6,label='Maximum Sharpe (0.364)')
cb=fig.colorbar(sc,ax=ax,pad=.02);cb.set_label('Weekly Sharpe ratio');cb.solids.set_alpha(1)
ax.set_xlabel('Weekly risk (%)');ax.set_ylabel('Weekly mean return (%)');ax.legend(frameon=False,fontsize=7.5,loc='lower right');ax.spines[['top','right']].set_visible(False)
fig.tight_layout();fig.savefig('efficient_frontier_v3.pdf',dpi=200);fig.savefig('ef.png',dpi=100)
