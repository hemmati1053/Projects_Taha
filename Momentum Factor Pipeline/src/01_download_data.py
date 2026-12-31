"""
01_download_data.py

Downloads a liquid US equity universe and stores daily OHLCV as Parquet.
Documents the survivorship limitation explicitly.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd
import yfinance as yf

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
START = "2015-01-01"
END = "2025-12-01"

TICKERS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "BRK-B", "JPM", "V", "UNH",
    "XOM", "JNJ", "WMT", "MA", "PG", "HD", "CVX", "MRK", "ABBV", "KO",
    "PEP", "COST", "AVGO", "TMO", "MCD", "CSCO", "ACN", "ABT", "DHR", "NEE",
    "LIN", "TXN", "PM", "NKE", "UPS", "MS", "RTX", "LOW", "QCOM", "AMGN",
    "HON", "IBM", "CAT", "GS", "SBUX", "BA", "GE", "INTU", "AMD", "ISRG",
]


def download_and_store() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {len(TICKERS)} tickers from {START} to {END} ...")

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
    # yfinance multi-ticker returns columns as MultiIndex (Ticker, Price)
    if isinstance(raw.columns, pd.MultiIndex):
        for t in TICKERS:
            try:
                if t not in raw.columns.get_level_values(0):
                    continue
                sub = raw[t].copy()
                sub = sub.dropna(how="all")
                if sub.empty:
                    continue
                sub = sub.reset_index()
                sub["ticker"] = t
                sub = sub.rename(columns={
                    "Date": "date",
                    "Open": "open",
                    "High": "high",
                    "Low": "low",
                    "Close": "close",
                    "Volume": "volume",
                })
                cols = [c for c in ["date", "ticker", "open", "high", "low", "close", "volume"] if c in sub.columns]
                frames.append(sub[cols])
            except Exception as e:
                print(f"  skipped {t}: {e}")
    else:
        sub = raw.reset_index()
        sub["ticker"] = TICKERS[0]
        frames.append(sub)

    if not frames:
        raise RuntimeError("No data downloaded")

    df = pd.concat(frames, ignore_index=True)
    df["date"] = pd.to_datetime(df["date"]).dt.tz_localize(None)
    df = df.sort_values(["ticker", "date"]).reset_index(drop=True)

    out_path = DATA_DIR / "daily_bars.parquet"
    df.to_parquet(out_path, index=False, engine="pyarrow")
    print(f"Wrote {len(df):,} rows → {out_path}")

    con = duckdb.connect()
    n = con.execute(f"SELECT COUNT(*) FROM read_parquet('{out_path}')").fetchone()[0]
    print(f"DuckDB row count: {n:,}")
    print(df.head(3))


if __name__ == "__main__":
    download_and_store()
