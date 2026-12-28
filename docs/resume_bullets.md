# Resume bullets (honest, ready to copy)

Use **one** of the following blocks under a **Projects** heading.  
Every number matches the actual backtest output from this repository.

### Option A – recommended (concise)

**Cross-Sectional Momentum Factor Pipeline** | Python, DuckDB, Polars | 2025–2026  
- Built an end-to-end, leakage-free monthly 12-1 momentum long-short strategy on a liquid US equity universe with explicit transaction-cost and turnover modeling.  
- Enforced point-in-time signal construction and walk-forward validation; achieved net Sharpe 0.05, max drawdown –32 %, and average monthly turnover 25 % after costs.  
- Stored data as Parquet, used DuckDB for windowed factor calculations, profiled bottlenecks, and documented the scaling path to larger universes (Rust/C++ or Polars zero-copy).

### Option B – more technical

**Leakage-Free Momentum Research System** | Python / DuckDB / Polars  
- Designed and implemented a reproducible cross-sectional momentum pipeline (12-1 formation, monthly rebalance) with strict anti-lookahead controls and a realistic cost model.  
- Produced full performance diagnostics (equity curve, underwater chart, turnover series); net Sharpe 0.05, max drawdown –32 %, average turnover 25 %.  
- Demonstrated systems awareness by partitioning data, profiling the Python hot path, and identifying where a systems-language rewrite would be required for 5 000+ ticker universes.

### Option C – shortest

**Quantitative Momentum Pipeline** — Built a point-in-time, cost-aware long-short momentum backtester with walk-forward validation (net Sharpe 0.05, max DD –32 %, turnover 25 %) and scaling analysis (Python, DuckDB, Polars).
