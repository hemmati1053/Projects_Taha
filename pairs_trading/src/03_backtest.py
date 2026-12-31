"""
Aggregate performance of the selected pairs and compute portfolio metrics.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from utils import annualized_sharpe, max_drawdown

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"


def run_backtest(cost_bps: float = 5.0) -> None:
    pnl_path = RESULTS_DIR / "daily_pnl.parquet"
    if not pnl_path.exists():
        raise FileNotFoundError("Run 02_pairs_research.py first")

    pnl = pd.read_parquet(pnl_path)
    # Equal-weight portfolio of active pairs
    port = pnl.mean(axis=1).dropna()

    # Approximate turnover cost: assume 10% daily turnover on average when positions change
    # Simple haircut for illustration
    daily_cost = cost_bps / 10000.0 * 0.1
    net = port - daily_cost

    equity = (1 + net).cumprod()
    sharpe = annualized_sharpe(net)
    mdd = max_drawdown(equity)
    total_return = equity.iloc[-1] - 1

    summary = {
        "periods": len(net),
        "ann_sharpe": round(sharpe, 2),
        "max_drawdown": round(mdd, 3),
        "total_return": round(total_return, 3),
        "avg_daily_pnl": round(net.mean(), 6),
    }

    print("=" * 45)
    print("PAIRS PORTFOLIO SUMMARY")
    print("=" * 45)
    for k, v in summary.items():
        print(f"{k:20s}: {v}")

    pd.Series(summary).to_csv(RESULTS_DIR / "performance_summary.csv")
    equity.to_csv(RESULTS_DIR / "equity_curve.csv")
    print(f"\nResults written to {RESULTS_DIR}")


if __name__ == "__main__":
    run_backtest()
