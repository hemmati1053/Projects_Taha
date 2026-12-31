# Statistical Arbitrage – Cointegration Pairs Trading System

A quantitative research pipeline that identifies cointegrated equity pairs, estimates mean-reversion parameters, and evaluates a simple z-score based trading strategy with realistic cost assumptions.

## Overview

The system follows a classic statistical-arbitrage workflow:

1. Download adjusted daily prices for a universe of liquid, economically related stocks.
2. Test candidate pairs for cointegration using the Engle-Granger procedure.
3. Estimate hedge ratios and mean-reversion half-lives.
4. Generate trading signals from the rolling z-score of the residual spread.
5. Aggregate selected pairs into an equal-weight portfolio and compute performance statistics.

All analysis is conducted on publicly available daily data. The code is designed for clarity and reproducibility rather than high-frequency execution.

## Methodology

**Cointegration screening**  
Engle-Granger two-step test is applied to each pre-defined pair. Pairs with p-value below 5 % and half-life between 5 and 60 trading days are retained.

**Signal generation**  
- Spread = Price_A − β × Price_B  
- Z-score computed on a 60-day rolling window  
- Enter when |z| > 2.0, exit when |z| < 0.5  
- Position is lagged one day to avoid look-ahead

**Portfolio construction**  
Equal weight across the selected pairs. A simple transaction-cost haircut is applied.

## Project Structure

```
pairs_trading/
├── README.md
├── requirements.txt
├── src/
│   ├── 01_download_data.py
│   ├── 02_pairs_research.py
│   ├── 03_backtest.py
│   ├── 04_diagnostics.py
│   └── utils.py
├── data/               # price data (Parquet)
├── results/            # intermediate outputs and performance metrics
└── plots/              # equity curve, drawdown, example spread
```

## Quick Start

```bash
pip install -r requirements.txt

python src/01_download_data.py
PYTHONPATH=src python src/02_pairs_research.py
PYTHONPATH=src python src/03_backtest.py
PYTHONPATH=src python src/04_diagnostics.py
```

## Key Outputs

- `results/pair_screen.csv` — cointegration test statistics and half-lives  
- `results/daily_pnl.parquet` — daily profit-and-loss by pair  
- `results/performance_summary.csv` — portfolio-level Sharpe, drawdown, total return  
- `plots/` — equity curve, drawdown chart, and an example spread/z-score series

## Dependencies

Python 3.10+  
pandas, numpy, statsmodels, yfinance, matplotlib, seaborn, pyarrow

## License

MIT
