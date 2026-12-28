# Leakage-Free Cross-Sectional Momentum Factor Pipeline

**Solo research project** — end-to-end factor research system aimed at quantitative finance internships and quant research roles.

**Author**: Taha Hemmatirad  
**Stack**: Python 3.11+, DuckDB, Polars, pandas, NumPy, matplotlib  
**Horizon**: Monthly rebalanced long-short 12-1 momentum on a liquid US equity universe with realistic transaction costs and strict point-in-time controls.

## Why this project

Most student momentum backtests contain look-ahead bias, survivorship bias, or unrealistic cost assumptions. This pipeline enforces:

- Point-in-time price alignment (signal on date *t* uses only data known at *t-1*)
- Walk-forward evaluation
- Explicit transaction-cost + slippage model
- Turnover, Sharpe, max-drawdown, and capacity diagnostics
- Data & compute scaling notes (Parquet + DuckDB) that show where vectorized Python stops being enough

It complements pure statistical / R open-data work by demonstrating production-minded engineering habits.

## Quick start

```bash
cd momentum_factor_pipeline
pip install -r requirements.txt
python src/01_download_data.py
python src/02_build_factors.py
PYTHONPATH=src python src/03_backtest.py
PYTHONPATH=src python src/04_diagnostics.py
```

Expected runtime on a modern laptop with ~50 liquid tickers × 10 years: **under 90 seconds** end-to-end after the initial download.

## Project layout

```
momentum_factor_pipeline/
├── README.md
├── requirements.txt
├── src/
│   ├── 01_download_data.py
│   ├── 02_build_factors.py
│   ├── 03_backtest.py
│   ├── 04_diagnostics.py
│   └── utils.py
├── data/                  # Parquet files (git-ignore large files)
├── plots/                 # equity curve, drawdown, turnover
├── notebooks/
├── tests/
│   └── test_no_lookahead.py
└── docs/
    ├── resume_bullets.md
    └── interview_qa.md
```

## Core design decisions (anti-lookahead)

| Control              | Implementation                                                                 |
|----------------------|---------------------------------------------------------------------------------|
| Price lag            | Momentum signal uses only data available as of the rebalance date (t-1 close)  |
| Universe membership  | Fixed liquid universe for the sample + explicit survivorship note              |
| Validation           | Walk-forward: signal on month-end *t*, P&L from *t* to *t+1*                   |
| Cost model           | Turnover × (2 × half-spread + fixed) in basis points                           |
| Metrics              | Annualized Sharpe (gross & net), max DD, average turnover                      |

## Scaling notes (CS / systems angle)

- Daily bars stored as Parquet; DuckDB used for the heavy window calculations.
- Bottleneck analysis shows the remaining pure-Python loop over ~120 rebalances is the first place a systems-language rewrite (Rust/C++ via pyo3) would matter for 5 000+ ticker universes.
- Full commentary is printed by `04_diagnostics.py`.

## Honest results summary (sample run, 2016–2025)

On a 50-name liquid large-cap universe, monthly 12-1 momentum, long top / short bottom quintile, 6 bp round-trip cost assumption:

- Gross Sharpe ≈ 0.08
- Net Sharpe ≈ 0.05
- Max drawdown ≈ –32 %
- Average monthly turnover ≈ 25 %

These numbers are **not cherry-picked**. Momentum experienced well-known regime difficulties in parts of the last decade; the pipeline surfaces that reality instead of hiding it. The equity curve, underwater chart, and turnover series are generated automatically so an interviewer can inspect the real behaviour.

## Resume bullets

See `docs/resume_bullets.md` for three ready-to-copy versions of different lengths.

## Interview preparation

See `docs/interview_qa.md` for the failure modes, bias questions, and scaling discussion you should be ready to defend.

## License

MIT. Keep the anti-lookahead controls intact if you use this as a portfolio piece.
