"""
Utility functions for the pairs trading system.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller, coint


def annualized_sharpe(returns: pd.Series, periods: int = 252) -> float:
    if returns.std() == 0 or len(returns) < 2:
        return 0.0
    return float(np.sqrt(periods) * returns.mean() / returns.std())


def max_drawdown(equity: pd.Series) -> float:
    running_max = equity.cummax()
    dd = (equity - running_max) / running_max
    return float(dd.min())


def half_life(spread: pd.Series) -> float:
    """Estimate mean-reversion half-life via AR(1)."""
    spread = spread.dropna()
    if len(spread) < 20:
        return np.nan
    lag = spread.shift(1).dropna()
    delta = spread.diff().dropna()
    lag = lag.loc[delta.index]
    beta = np.polyfit(lag, delta, 1)[0]
    if beta >= 0:
        return np.nan
    return float(-np.log(2) / beta)


def engle_granger_test(y: pd.Series, x: pd.Series) -> dict:
    """
    Engle-Granger cointegration test.
    Returns test statistic, p-value, and hedge ratio.
    """
    # Align
    df = pd.concat([y, x], axis=1).dropna()
    if len(df) < 50:
        return {"stat": np.nan, "pvalue": np.nan, "hedge_ratio": np.nan}

    y_ = df.iloc[:, 0]
    x_ = df.iloc[:, 1]

    # Hedge ratio via OLS
    hedge_ratio = np.polyfit(x_, y_, 1)[0]
    spread = y_ - hedge_ratio * x_

    # ADF on residual
    adf_result = adfuller(spread, maxlag=1, regression="c", autolag=None)
    return {
        "stat": adf_result[0],
        "pvalue": adf_result[1],
        "hedge_ratio": hedge_ratio,
        "spread": spread,
    }


def zscore(series: pd.Series, window: int = 60) -> pd.Series:
    mean = series.rolling(window).mean()
    std = series.rolling(window).std()
    return (series - mean) / std
