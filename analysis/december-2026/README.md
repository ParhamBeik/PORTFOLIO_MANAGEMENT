# December 2026 analysis

These scripts produce the December 2026 results of the report "Maximum-Sharpe Portfolios under a Weight Cap: Solver Check and Out-of-Sample Test". An AI coding assistant wrote and ran them at my direction. They use the course code in `scripts/` and the weekly files in `data/` without changing them.

| Script | Result in the report |
| --- | --- |
| `walk_forward.py` | Optimum, KKT check, baselines, walk-forward test over 156 weeks, interval for the Sharpe difference |
| `sensitivity.py` | Second solver; nine combinations of cap and formation window |
| `input_test.py` | Shrinkage, true means and true covariance |
| `frontier.py` | Figure of the efficient frontier |

Run from this folder:

    pip install -r ../../requirements.txt scipy cvxpy scikit-learn
    python walk_forward.py
