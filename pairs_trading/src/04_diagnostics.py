"""
Generate diagnostic plots for the pairs trading system.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
PLOT_DIR = Path(__file__).resolve().parents[1] / "plots"
PLOT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="talk")


def make_plots() -> None:
    equity_path = RESULTS_DIR / "equity_curve.csv"
    if not equity_path.exists():
        raise FileNotFoundError("Run 03_backtest.py first")

    equity = pd.read_csv(equity_path, index_col=0, parse_dates=True).iloc[:, 0]
    equity.name = "equity"

    # Equity curve
    fig, ax = plt.subplots(figsize=(10, 4.5))
    equity.plot(ax=ax, lw=1.8, color="steelblue")
    ax.set_title("Pairs Portfolio – Cumulative Equity")
    ax.set_ylabel("Growth of $1")
    ax.set_xlabel("")
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "equity_curve.png", dpi=150)
    plt.close()

    # Drawdown
    dd = equity / equity.cummax() - 1
    fig, ax = plt.subplots(figsize=(10, 3.5))
    dd.plot(ax=ax, color="firebrick", lw=1.2)
    ax.fill_between(dd.index, dd, 0, color="firebrick", alpha=0.25)
    ax.set_title("Drawdown")
    ax.set_ylabel("Drawdown")
    fig.tight_layout()
    fig.savefig(PLOT_DIR / "drawdown.png", dpi=150)
    plt.close()

    # Example spread & z-score for the first available pair
    signal_files = list(RESULTS_DIR.glob("signals_*.parquet"))
    if signal_files:
        sig = pd.read_parquet(signal_files[0])
        fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
        sig["spread"].plot(ax=axes[0], color="black", lw=1)
        axes[0].set_title(f"Spread – {signal_files[0].stem.replace('signals_', '')}")
        axes[0].set_ylabel("Spread")

        sig["zscore"].plot(ax=axes[1], color="steelblue", lw=1)
        axes[1].axhline(2, color="gray", ls="--", lw=0.8)
        axes[1].axhline(-2, color="gray", ls="--", lw=0.8)
        axes[1].axhline(0, color="black", lw=0.5)
        axes[1].set_ylabel("Z-score")
        axes[1].set_xlabel("")
        fig.tight_layout()
        fig.savefig(PLOT_DIR / "example_spread_zscore.png", dpi=150)
        plt.close()

    print(f"Plots saved to {PLOT_DIR}")


if __name__ == "__main__":
    make_plots()
