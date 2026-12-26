"""Shared set-up: the project's own data loader and optimizer, and the common weeks of the 50-asset pool."""
import sys, io, contextlib, json, warnings
warnings.filterwarnings('ignore')
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np, pandas as pd
from scipy.optimize import minimize
from pipeline_runner import PipelineRunner
from sharpe_optimizer import SharpeRatioOptimizerEnhanced
r=PipelineRunner(weekly_data_dir=ROOT/'data/WEEKLY_OPTIMIZATION_DATA')
rf=r.weekly_risk_free_rate; cap=0.30
def quiet(f,*a,**k):
    with contextlib.redirect_stdout(io.StringIO()): return f(*a,**k)
def maxsharpe(df):
    o=SharpeRatioOptimizerEnhanced(raw_data=df,risk_free_rate=rf,data_type='return',max_asset_weight=cap)
    res=quiet(o.run,returns_method='simple',strategy='smart_start',random_seed=42,verbose=False,track_history=False)
    return o,res
def minvar(df):
    S=np.cov(df.values.T,ddof=1); n=S.shape[0]
    x=minimize(lambda w:w@S@w,np.ones(n)/n,jac=lambda w:2*S@w,bounds=[(0,cap)]*n,constraints=[{'type':'eq','fun':lambda w:w.sum()-1}],method='SLSQP',options={'ftol':1e-14,'maxiter':500}).x
    return x
def stats(x):
    x=np.asarray(x); return dict(mean=x.mean(),vol=x.std(ddof=1),sharpe=(x.mean()-rf)/x.std(ddof=1),cum=np.expm1(x.sum()))

def load():
    assets=quiet(r.load_assets); sel=quiet(r.select_assets,assets); return sel,r.build_returns_matrix(sel)
def common_weeks(sel):
    f=[a.data[['week_start_date','log_return']].drop_duplicates('week_start_date',keep='last').set_index('week_start_date').rename(columns={'log_return':a.ticker}) for a in sel]
    return pd.concat(f,axis=1,join='inner').sort_index().apply(pd.to_numeric,errors='coerce').dropna()
