"""
03_backtest.py

Walk-forward long-short momentum portfolio with transaction costs.
Rebalance monthly. Long the top quintile, short the bottom quintile.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from utils import annualize_sharpe, max_drawdown, simple_transaction_cost

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
SIGNAL_PATH = DATA_DIR / "momentum_signals.parquet"
BARS_PATH = DATA_DIR / "daily_bars.parquet"
OUT_PATH = DATA_DIR / "backtest_results.parquet"


def run_backtest(
    top_pct: float = 0.20,
    bottom_pct: float = 0.20,
    half_spread_bps: float = 5.0,
    fixed_bps: float = 1.0,
) -> pd.DataFrame:
    signals = pd.read_parquet(SIGNAL_PATH)
    bars = pd.read_parquet(BARS_PATH)

    # Month-end dates
    rebalance_dates = sorted(signals["date"].unique())

    # Daily returns for P&L
    bars = bars.sort_values(["ticker", "date"])
    bars["ret"] = bars.groupby("ticker")["close"].pct_change()

    portfolio_returns = []
    turnovers = []
    prev_weights = {}

    for i, d in enumerate(rebalance_dates[:-1]):
        # Signal available on d (already lagged in construction)
        snap = signals[signals["date"] == d].copy()
        if len(snap) < 20:
            continue

        # Long top, short bottom
        n = len(snap)
        long_cut = snap["mom_rank_pct"].quantile(1 - top_pct)
        short_cut = snap["mom_rank_pct"].quantile(bottom_pct)

        longs = snap[snap["mom_rank_pct"] >= long_cut]["ticker"].tolist()
        shorts = snap[snap["mom_rank_pct"] <= short_cut]["ticker"].tolist()

        if not longs or not shorts:
            continue

        w_long = 0.5 / len(longs)
        w_short = -0.5 / len(shorts)
        new_weights = {t: w_long for t in longs}
        new_weights.update({t: w_short for t in shorts})

        # Turnover = 0.5 * sum |w_new - w_old|
        all_tickers = set(prev_weights) | set(new_weights)
        turnover = 0.5 * sum(
            abs(new_weights.get(t, 0.0) - prev_weights.get(t, 0.0))
            for t in all_tickers
        )
        cost = simple_transaction_cost(turnover, half_spread_bps, fixed_bps)

        # Next period return (from d to next rebalance)
        next_d = rebalance_dates[i + 1]
        period_bars = bars[(bars["date"] > d) & (bars["date"] <= next_d)]
        period_ret = period_bars.groupby("ticker")["ret"].apply(
            lambda x: (1 + x).prod() - 1
        )

        gross = 0.0
        for t, w in new_weights.items():
            if t in period_ret.index:
                gross += w * period_ret[t]

        net = gross - cost
        portfolio_returns.append({"date": next_d, "gross": gross, "net": net, "turnover": turnover})
        turnovers.append(turnover)
        prev_weights = new_weights

    res = pd.DataFrame(portfolio_returns)
    res.to_parquet(OUT_PATH, index=False)

    # Summary metrics
    sharpe_net = annualize_sharpe(res["net"])
    sharpe_gross = annualize_sharpe(res["gross"])
    equity = (1 + res["net"]).cumprod()
    mdd = max_drawdown(equity)
    avg_to = np.mean(turnovers) if turnovers else 0.0

    print("=" * 50)
    print("BACKTEST SUMMARY (monthly 12-1 momentum, long-short)")
    print("=" * 50)
    print(f"Periods            : {len(res)}")
    print(f"Gross Sharpe       : {sharpe_gross:.2f}")
    print(f"Net Sharpe         : {sharpe_net:.2f}")
    print(f"Max Drawdown       : {mdd:.1%}")
    print(f"Avg Monthly Turnover: {avg_to:.1%}")
    print(f"Results written to : {OUT_PATH}")
    return res


if __name__ == "__main__":
    run_backtest()
