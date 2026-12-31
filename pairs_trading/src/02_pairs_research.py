"""
Identify cointegrated pairs, estimate hedge ratios and half-lives,
and generate trading signals based on rolling z-scores of the spread.
"""

from __future__ import annotations

from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from utils import engle_granger_test, half_life, zscore

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Candidate pairs (economically related)
CANDIDATE_PAIRS = [
    ("XOM", "CVX"),
    ("JPM", "BAC"),
    ("KO", "PEP"),
    ("V", "MA"),
    ("HD", "LOW"),
    ("MSFT", "AAPL"),
    ("UNH", "JNJ"),
    ("PG", "CL"),
]


def load_prices() -> pd.DataFrame:
    path = DATA_DIR / "prices.parquet"
    if not path.exists():
        raise FileNotFoundError("Run 01_download_data.py first")
    df = pd.read_parquet(path)
    wide = df.pivot(index="date", columns="ticker", values="close")
    return wide.sort_index()


def screen_pairs(prices: pd.DataFrame, pvalue_threshold: float = 0.05) -> pd.DataFrame:
    """Run Engle-Granger test on each candidate pair."""
    rows = []
    for a, b in CANDIDATE_PAIRS:
        if a not in prices.columns or b not in prices.columns:
            continue
        res = engle_granger_test(prices[a], prices[b])
        hl = half_life(res["spread"]) if res["spread"] is not None else np.nan
        rows.append({
            "pair": f"{a}/{b}",
            "ticker_a": a,
            "ticker_b": b,
            "hedge_ratio": res["hedge_ratio"],
            "adf_stat": res["stat"],
            "pvalue": res["pvalue"],
            "half_life_days": hl,
            "cointegrated": res["pvalue"] < pvalue_threshold,
        })
    return pd.DataFrame(rows).sort_values("pvalue")


def build_signals(
    prices: pd.DataFrame,
    pair_info: pd.Series,
    entry_z: float = 2.0,
    exit_z: float = 0.5,
    window: int = 60,
) -> pd.DataFrame:
    """
    Generate long/short signals for a single pair.
    Position: +1 = long spread (long A, short B), -1 = short spread.
    """
    a = pair_info["ticker_a"]
    b = pair_info["ticker_b"]
    hedge = pair_info["hedge_ratio"]

    spread = prices[a] - hedge * prices[b]
    z = zscore(spread, window=window)

    position = pd.Series(0.0, index=prices.index)
    current = 0.0

    for t in z.dropna().index:
        val = z.loc[t]
        if current == 0:
            if val > entry_z:
                current = -1.0          # short the spread
            elif val < -entry_z:
                current = 1.0           # long the spread
        else:
            if abs(val) < exit_z:
                current = 0.0
        position.loc[t] = current

    # Lag position by 1 day (trade on next open / close)
    position = position.shift(1).fillna(0.0)

    # Daily P&L of the spread
    spread_ret = spread.diff()
    pnl = position * spread_ret

    out = pd.DataFrame({
        "spread": spread,
        "zscore": z,
        "position": position,
        "pnl": pnl,
    })
    return out


def run_research() -> None:
    prices = load_prices()
    print(f"Price matrix: {prices.shape}")

    screen = screen_pairs(prices)
    screen.to_csv(RESULTS_DIR / "pair_screen.csv", index=False)
    print("\nPair screening results:")
    print(screen.to_string(index=False))

    # Keep cointegrated pairs with reasonable half-life
    selected = screen[
        (screen["cointegrated"]) &
        (screen["half_life_days"].between(5, 60))
    ].copy()

    if selected.empty:
        print("No pairs met the selection criteria. Relaxing filters...")
        selected = screen.nsmallest(3, "pvalue")

    print(f"\nSelected {len(selected)} pairs for backtest.")

    all_pnl = []
    for _, row in selected.iterrows():
        signals = build_signals(prices, row)
        signals["pair"] = row["pair"]
        signals.to_parquet(RESULTS_DIR / f"signals_{row['pair'].replace('/', '_')}.parquet")
        all_pnl.append(signals[["pnl"]].rename(columns={"pnl": row["pair"]}))

    if all_pnl:
        pnl_df = pd.concat(all_pnl, axis=1)
        pnl_df.to_parquet(RESULTS_DIR / "daily_pnl.parquet")
        print(f"Saved daily P&L for {len(all_pnl)} pairs.")


if __name__ == "__main__":
    run_research()
