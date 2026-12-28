"""
Shared utilities for the momentum factor pipeline.
All date handling is timezone-naive UTC-equivalent for simplicity.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from typing import Tuple


def annualize_sharpe(returns: pd.Series, periods_per_year: int = 12) -> float:
    """Annualized Sharpe ratio (risk-free rate assumed 0)."""
    if returns.std() == 0 or len(returns) < 2:
        return 0.0
    return float(np.sqrt(periods_per_year) * returns.mean() / returns.std())


def max_drawdown(equity: pd.Series) -> float:
    """Maximum peak-to-trough drawdown (negative number)."""
    running_max = equity.cummax()
    dd = (equity - running_max) / running_max
    return float(dd.min())


def simple_transaction_cost(
    turnover: float,
    half_spread_bps: float = 5.0,
    fixed_bps: float = 1.0,
) -> float:
    """
    Very simple cost model:
    cost = turnover * (2 * half_spread + fixed) in decimal.
    Returns the cost as a fraction of notional (positive number).
    """
    return turnover * (2 * half_spread_bps + fixed_bps) / 10_000.0


def purge_and_embargo(
    dates: pd.DatetimeIndex,
    train_end: pd.Timestamp,
    embargo_days: int = 5,
) -> Tuple[pd.DatetimeIndex, pd.DatetimeIndex]:
    """
    Classic Lopez de Prado style purge + embargo for walk-forward.
    Returns (train_dates, test_dates) with a gap.
    """
    train = dates[dates <= train_end]
    test_start = train_end + pd.Timedelta(days=embargo_days)
    test = dates[dates >= test_start]
    return train, test


def point_in_time_lag(df: pd.DataFrame, lag: int = 1) -> pd.DataFrame:
    """
    Shift every column by `lag` periods so that the value on date t
    is the value that was known at the close of t-lag.
    """
    return df.shift(lag)
