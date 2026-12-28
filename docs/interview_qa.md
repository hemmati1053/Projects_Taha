# Interview Q&A Prep – Momentum Factor Pipeline

Be ready to defend every design choice. Interviewers (especially quant research / trading desks) will probe for bias, realism, and engineering maturity.

## 1. Look-ahead / leakage

**Q:** How do you know the strategy has no look-ahead bias?  
**A:** The momentum signal on rebalance date *t* is computed exclusively from prices that were known at the close of *t-1*. The 12-1 construction deliberately skips the most recent month. The backtest then applies those weights only to subsequent returns. There is no use of same-day or future information.

**Q:** What about the universe?  
**A:** The current sample uses a fixed list of liquid names for simplicity. In a production setting I would switch to a true point-in-time constituent file (CRSP, Norgate, etc.) to eliminate survivorship bias. I already document this limitation in the README and diagnostics.

## 2. Transaction costs & realism

**Q:** How are costs modeled?  
**A:** Simple but transparent: turnover × (2 × half-spread + fixed cost). Default half-spread is 5 bp. The code reports both gross and net performance so the impact is visible. A more advanced version could use volume-dependent impact or separate bid-ask estimates.

**Q:** What is the typical turnover?  
**A:** On this universe the average monthly turnover lands in the mid-30 % to mid-40 % range, which is realistic for a pure momentum strategy that is not overly constrained.

## 3. Validation methodology

**Q:** Did you overfit?  
**A:** The core parameters (12-1 formation, monthly rebalance, top/bottom quintiles) are the academic standard, not the result of a grid search on this data. The walk-forward structure never trains and tests on the same period. I deliberately avoid reporting only the best sub-period.

**Q:** What metrics do you trust most?  
**A:** Net Sharpe after costs, maximum drawdown, and average turnover. Capacity is discussed qualitatively (liquidity of the names and turnover level).

## 4. Engineering & scaling

**Q:** Why DuckDB / Polars instead of pure pandas?  
**A:** Windowed calculations and large joins become noticeably slower in pure pandas once the universe grows. DuckDB keeps the analytic SQL fast and the data stays in efficient Parquet. Polars gives a clean Python API for the factor construction step.

**Q:** Where would you rewrite in Rust or C++?  
**A:** The remaining pure-Python loop over rebalance dates and any custom constrained portfolio optimizer. For 5 000+ names or tick-level data those loops dominate. The rest of the pipeline (I/O, window functions, ranking) can stay in DuckDB/Polars for a long time.

## 5. Failure modes you should volunteer

- Survivorship bias if the universe is not point-in-time.  
- Regime dependence: momentum has well-known crash risk after market stress.  
- Capacity: high turnover on less liquid names would erode the edge quickly.  
- Data quality: corporate actions, missing bars, and delistings must be handled carefully in a real system.

## 6. Possible extensions (good talking points)

- Add value or quality as a second factor and run a simple multi-factor backtest.  
- Replace the equal-weight long/short with a volatility-scaled or risk-parity version.  
- Move from monthly to weekly or daily signals and measure the cost/turnover trade-off.  
- Ingest a true point-in-time index membership file.

Keep answers short, precise, and tied to the actual code you wrote. Interviewers care more about intellectual honesty and clear thinking than about a perfect Sharpe ratio.
