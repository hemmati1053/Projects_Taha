"""
Download adjusted daily prices for a liquid universe of candidate pairs.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import yfinance as yf

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
START = "2018-01-01"
END = "2025-12-01"

# Liquid large-cap names commonly used in pairs research
TICKERS = [
    "XOM", "CVX",           # Energy
    "JPM", "BAC",           # Banks
    "KO", "PEP",            # Consumer staples
    "V", "MA",              # Payments
    "HD", "LOW",            # Home improvement
    "MSFT", "AAPL",         # Tech
    "UNH", "JNJ",           # Healthcare
    "PG", "CL",             # Household
]


def download() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {len(TICKERS)} tickers ({START} → {END}) ...")

    raw = yf.download(
        TICKERS,
        start=START,
        end=END,
        group_by="ticker",
        auto_adjust=True,
        threads=True,
        progress=False,
    )

    frames = []
    if isinstance(raw.columns, pd.MultiIndex):
        for t in TICKERS:
            if t not in raw.columns.get_level_values(0):
                continue
            sub = raw[t][["Close"]].copy().dropna()
            if sub.empty:
                continue
            sub = sub.reset_index()
            sub.columns = ["date", "close"]
            sub["ticker"] = t
            frames.append(sub)

    df = pd.concat(frames, ignore_index=True)
    df["date"] = pd.to_datetime(df["date"]).dt.tz_localize(None)
    df = df.sort_values(["ticker", "date"]).reset_index(drop=True)

    out = DATA_DIR / "prices.parquet"
    df.to_parquet(out, index=False)
    print(f"Saved {len(df):,} rows → {out}")
    print(df.groupby("ticker").size().describe())


if __name__ == "__main__":
    download()
