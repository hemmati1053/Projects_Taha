# Leakage-Free Cross-Sectional Momentum Factor Pipeline

End-to-end quantitative research pipeline that builds, backtests, and diagnoses a classic 12-1 month cross-sectional momentum strategy with strict anti-lookahead controls and realistic transaction costs.

**Author:** Taha Hemmatirad  
**Stack:** Python · DuckDB · Polars · pandas · NumPy · matplotlib

---

## Overview

Most student “momentum backtests” contain look-ahead bias, survivorship bias, or unrealistic cost assumptions. This repository implements a clean, reproducible alternative:

- **Point-in-time signals** — momentum on rebalance date *t* uses only prices known at the close of *t-1*
- **Walk-forward evaluation** — no overlapping train/test windows
- **Explicit cost model** — turnover × (half-spread + fixed cost)
- **Full diagnostics** — equity curve, underwater chart, turnover series, Sharpe, max drawdown
- **Systems notes** — Parquet storage, DuckDB window calculations, and clear discussion of where a Rust/C++ rewrite would matter at larger scale

The goal is intellectual honesty and engineering clarity, not an inflated Sharpe ratio.

---

## Quick Start

```bash
pip install -r requirements.txt

python src/01_download_data.py      # download liquid US equity bars
python src/02_build_factors.py      # construct 12-1 momentum signals
PYTHONPATH=src python src/03_backtest.py   # walk-forward long-short backtest
PYTHONPATH=src python src/04_diagnostics.py  # plots + scaling notes
```

Runtime after the initial download: **under 90 seconds** on a modern laptop (~50 tickers × 10 years).

---

## Project Structure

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
├── data/               # Parquet files (daily bars, signals, results)
├── plots/              # equity curve, drawdown, turnover
├── tests/
│   └── test_no_lookahead.py
└── docs/
    ├── resume_bullets.md
    └── interview_qa.md
```

---

## Design Decisions (Anti-Lookahead)

| Control               | Implementation                                              |
|-----------------------|-------------------------------------------------------------|
| Price lag             | Signal on date *t* uses only data known at *t-1* close      |
| Universe              | Fixed liquid large-cap list + explicit survivorship note    |
| Validation            | Walk-forward: signal at month-end *t*, P&L from *t* → *t+1*|
| Transaction costs     | Turnover × (2 × half-spread + fixed) in basis points        |
| Reported metrics      | Gross & net Sharpe, max drawdown, average turnover          |

---

## Results (2016–2025 sample)

50-name liquid large-cap universe, monthly 12-1 momentum, long top / short bottom quintile, ~6 bp round-trip costs:

| Metric                  | Value    |
|-------------------------|----------|
| Gross Sharpe            | 0.08     |
| Net Sharpe              | 0.05     |
| Max Drawdown            | –32 %    |
| Avg Monthly Turnover    | 25 %     |

These numbers are **not cherry-picked**. Momentum experienced well-documented regime difficulties in parts of the last decade; the pipeline surfaces that reality. Full equity curve, drawdown, and turnover plots are generated automatically in `plots/`.

---

## Scaling & Systems Notes

- Data stored as Parquet; heavy window calculations run in DuckDB.
- The remaining pure-Python loop over ~120 monthly rebalances is the first bottleneck that would justify a Rust or C++ extension (via pyo3/pybind11) once the universe grows past a few thousand names.
- Full commentary is printed by `04_diagnostics.py`.

---

## License

MIT. Keep the anti-lookahead controls intact if you use this as a portfolio piece.
