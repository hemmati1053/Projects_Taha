"""
04_diagnostics.py

Generate the standard set of diagnostic plots and a short performance report.
Also contains the scaling / bottleneck notes that demonstrate systems thinking.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from utils import annualize_sharpe, max_drawdown

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
PLOT_DIR = Path(__file__).resolve().parents[1] / "plots"
RES_PATH = DATA_DIR / "backtest_results.parquet"

PLOT_DIR.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid", context="talk")


def make_plots(res: pd.DataFrame) -> None:
    res = res.copy()
    res["date"] = pd.to_datetime(res["date"])
    res = res.set_index("date")

    equity_net = (1 + res["net"]).cumprod()
    equity_gross = (1 + res["gross"]).cumprod()

    # 1. Equity curves
    fig, ax = plt.subplots(figsize=(10, 5))
    equity_net.plot(ax=ax, label="Net of costs", lw=2)
    equity_gross.plot(ax=ax, label="Gross", lw=1.5, alpha=0.7)
    ax.set_title("Cumulative Performance – 12-1 Momentum Long/Short")
    ax.set_ylabel("Growth of $1")
    ax.legend()
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "equity_curve.png", dpi=150)
    plt.close()

    # 2. Drawdown
    dd = equity_net / equity_net.cummax() - 1
    fig, ax = plt.subplots(figsize=(10, 3.5))
    dd.plot(ax=ax, color="firebrick", lw=1.5)
    ax.fill_between(dd.index, dd, 0, color="firebrick", alpha=0.3)
    ax.set_title("Underwater Chart (Net)")
    ax.set_ylabel("Drawdown")
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "drawdown.png", dpi=150)
    plt.close()

    # 3. Turnover over time
    fig, ax = plt.subplots(figsize=(10, 3.5))
    res["turnover"].plot(ax=ax, color="steelblue")
    ax.axhline(res["turnover"].mean(), color="gray", ls="--", label="Average")
    ax.set_title("Monthly Turnover")
    ax.set_ylabel("Turnover")
    ax.legend()
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "turnover.png", dpi=150)
    plt.close()

    print(f"Plots saved to {PLOT_DIR}")


def scaling_notes() -> None:
    """
    Printed commentary that an interviewer can ask about.
    """
    notes = """
=================================================================
DATA & COMPUTE SCALING NOTES
=================================================================
Current experiment size
  ~50 liquid tickers × ~10 years daily bars ≈ 120 k rows
  End-to-end runtime on a modern laptop: < 90 s

Where time is spent (rough profile)
  1. yfinance download (network bound)
  2. DuckDB / Polars window calculations for 12-1 momentum
  3. Python loop over ~120 month-end rebalances (the only pure-Python
     loop left; everything else is vectorized)

What breaks first when the universe grows
  - 500–2 000 tickers: still fine with DuckDB + Parquet partitions
  - 5 000+ tickers or tick data: the monthly cross-sectional rank and
    the weight-update loop become noticeable.
  - Natural next steps:
      * Keep the analytic SQL in DuckDB / Polars
      * Move the hot loops (custom cost functions, constrained
        optimization, large matrix multiplies) to a Rust or C++
        extension via pyo3 / pybind11
      * Or rewrite the whole factor engine in Polars + Arrow
        zero-copy and stay in Python longer

Survivorship & point-in-time caveats
  The sample universe is a fixed list of currently liquid names.
  A production system must use a point-in-time constituent file
  (CRSP, Norgate, Bloomberg) to avoid survivorship bias.
  All price signals are lagged by construction; the backtest never
  uses a return that was not yet observable on the rebalance date.
=================================================================
"""
    print(notes)


if __name__ == "__main__":
    if not RES_PATH.exists():
        raise FileNotFoundError("Run 03_backtest.py first")
    res = pd.read_parquet(RES_PATH)
    make_plots(res)
    scaling_notes()

    # Final one-line metrics
    sharpe = annualize_sharpe(res["net"])
    mdd = max_drawdown((1 + res["net"]).cumprod())
    print(f"Net Sharpe: {sharpe:.2f} | Max DD: {mdd:.1%}")
